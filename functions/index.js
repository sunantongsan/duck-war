const {initializeApp}=require('firebase-admin/app');
const {getFirestore}=require('firebase-admin/firestore');
const {onCall,HttpsError}=require('firebase-functions/v2/https');
const crypto=require('node:crypto');
const {game,amounts,validLayout,LOCK,available,stock,loot,settlement,roster,replay}=require('./game');
initializeApp();
const db=getFirestore('duck-war'), players=db.collection('players'), attacks=db.collection('attacks');
const fail=(code,message)=>{throw new HttpsError(code,message);};
function checked(fn){try{return fn();}catch{fail('invalid-argument','ข้อมูลการบุกไม่ถูกต้อง');}}
function callable(fn){
  return onCall({region:'asia-southeast1',maxInstances:10,concurrency:8,timeoutSeconds:120}, req=>{
    if(!req.auth) fail('unauthenticated','กรุณาเชื่อมต่อบัญชีเป็ด');
    return fn(req.auth.uid,req.data||{});
  });
}
function id(value){
  if(typeof value!=='string'||!/^[-\w]{1,128}$/.test(value)) fail('invalid-argument','รหัสฐานไม่ถูกต้อง');
  return value;
}
function view(doc,t){
  const p=doc.data();
  return {id:doc.id,name:p.name,hq:p.hq,medals:p.medals||0,loot:loot(stock(p,t))};
}
function unlocked(p,t){if(!available(p,t)) fail('failed-precondition','ฐานนี้ไม่ว่างแล้ว ลองค้นหาฐานถัดไป');}
exports.uploadBase=callable(async(uid,d)=>{
  const ref=players.doc(uid), full=!!d.layout;
  const layout=full?checked(()=>validLayout(d.layout)):null;
  return db.runTransaction(async tx=>{
    const snap=await tx.get(ref), old=snap.data(), t=Date.now();
    if(!old && !full) return {needBase:true};
    if(old?.lockedUntil>t) return {locked:true,medals:old?.medals||0};
    if(old?.active) return {recover:old.active};
    if((old?.seq||0)!==(d.seq||0)) return {needReports:true,medals:old?.medals||0};
    const data={onlineUntil:t+95000};
    if(old?.medals == null) data.medals=0;
    if(full){
      const {caps,hq}=game.limits(layout);
      data.layout=layout;data.hq=hq;data.name=String(d.name||'ฐานเป็ด').slice(0,40);
      data.res=checked(()=>amounts(k=>{
        if(!Number.isSafeInteger(d.res[k])||d.res[k]<0) throw Error('res');
        return Math.min(caps[k],d.res[k]);
      }));
    }
    tx.set(ref,old?data:{...data,isBot:false,shieldUntil:0,lockedUntil:0,seq:0},{merge:true});
    return {medals:old?.medals||0};
  });
});
exports.claimDefenseReports=callable(async(uid,d)=>{
  const ref=players.doc(uid), after=d.after||0;
  if(!Number.isSafeInteger(after)||after<0) fail('invalid-argument','ลำดับรายงานไม่ถูกต้อง');
  const list=await ref.collection('pendingLoss').where('seq','>',after).orderBy('seq').limit(40).get();
  return {reports:list.docs.map(doc=>doc.data())};
});
exports.getLeaderboard=callable(async(uid)=>{
  const humans=players.where('isBot','==',false);
  return db.runTransaction(async tx=>{
    const [top,self]=await Promise.all([
      tx.get(humans.where('medals','>',0).orderBy('medals','desc').select('name','medals').limit(20)),
      tx.get(players.doc(uid))
    ]);
    let previous,rank;
    const rows=top.docs.map((doc,index)=>{
      const {name,medals}=doc.data();
      if(medals!==previous) rank=index+1;
      previous=medals;
      return {rank,name,medals,self:doc.id===uid};
    });
    const medals=self.data()?.medals||0;
    let ownRank=null;
    if(medals>0){
      const inTop=rows.find(row=>row.medals===medals);
      ownRank=inTop ? inTop.rank :
        1+(await tx.get(humans.where('medals','>',medals).count())).data().count;
    }
    return {rows,medals,ownRank};
  },{readOnly:true});
});
exports.findOpponent=callable(async(uid,d)=>{
  const me=(await players.doc(uid).get()).data();
  if(!me) fail('failed-precondition','กรุณาซิงก์ฐานก่อน');
  const skip=new Set([uid,...(Array.isArray(d.skip)?d.skip.slice(-12):[])]), t=Date.now();
  // Search both sides of the medal standings. Page past protected bases.
  async function side(bots,up){
    const base=players.where('isBot','==',bots).where('medals',up?'>=':'<',me.medals)
      .orderBy('medals',up?'asc':'desc');
    let cursor;
    for(;;){
      const batch=await (cursor?base.startAfter(cursor):base).limit(16).get();
      for(const doc of batch.docs){
        if(!bots && Math.abs(doc.data().medals-me.medals)>300) return null;
        if(!skip.has(doc.id)&&available(doc.data(),t)) return doc;
      }
      if(batch.size<16) return null;
      cursor=batch.docs[batch.docs.length-1];
    }
  }
  for(const bots of [false,true]){
    const candidates=(await Promise.all([side(bots,true),side(bots,false)])).filter(Boolean);
    candidates.sort((a,b)=>Math.abs(a.data().medals-me.medals)-Math.abs(b.data().medals-me.medals));
    if(candidates.length) return view(candidates[0],t);
  }
  fail('not-found','ยังไม่มีฐานว่าง ลองค้นหาใหม่');
});
exports.startAttack=callable(async(uid,d)=>{
  const target=id(d.target), nonce=id(d.nonce);
  if(uid===target) fail('invalid-argument','เลือกฐานผู้เล่นอื่น');
  const ref=attacks.doc(crypto.createHash('sha256').update(uid+'|'+nonce).digest('hex'));
  const ar=players.doc(uid),dr=players.doc(target);
  return db.runTransaction(async tx=>{
    const [a,b,prior]=await tx.getAll(ar,dr,ref),t=Date.now(),me=a.data(),def=b.data();
    if(prior.exists){
      const p=prior.data();
      if(p.attacker===uid && p.target===target && !p.result && p.expires>t) return {id:ref.id,battle:p.battle,remaining:p.expires-t};
      fail('failed-precondition','การบุกครั้งนี้สิ้นสุดแล้ว');
    }
    unlocked(def,t);
    if(!me || me.lockedUntil>t || me.active) fail('failed-precondition','ฐานเป็ดกำลังอยู่ในการบุก');
    const army=checked(()=>roster(me.layout,d.army,d.resting));
    const battle={...army,buildings:def.layout,cats:[],loot:loot(stock(def,t)),name:def.name,
      startedAt:t,seed:crypto.randomInt(1,2147483647)};
    const expires=t+LOCK;
    tx.create(ref,{attacker:uid,attackerName:me.name,target,startedAt:t,expires,battle});
    tx.update(dr,{lockedUntil:expires,lock:ref.id});
    tx.update(ar,{activeUntil:expires,active:ref.id,onlineUntil:expires});
    return {id:ref.id,battle,remaining:LOCK};
  });
});
exports.finishAttack=callable(async(uid,d)=>{
  const ref=attacks.doc(id(d.id));
  const initial=(await ref.get()).data();
  if(!initial || initial.attacker!==uid) fail('permission-denied','ไม่พบการบุกของฐานนี้');
  if(initial.result) return initial.result;
  const submitted=Date.now(), expired=initial.expires<=submitted;
  // An expired result only records a defeat. Never touch a newer defender lock.
  const sim=expired?{stars:0,pct:0,taken:amounts(()=>0)}:
    checked(()=>replay(initial.battle,d.events,d.ticks,submitted-initial.startedAt));
  const ar=players.doc(uid), dr=players.doc(initial.target);
  return db.runTransaction(async tx=>{
    const [record,a,b]=await tx.getAll(ref,ar,dr);
    const attack=record.data(),me=a.data(),def=b.data(),t=Date.now();
    if(attack.result) return attack.result;
    const held=!expired && def.lock===ref.id;
    const verified=held?sim:{stars:0,pct:0,taken:amounts(()=>0)};
    const award=settlement(verified,attack.battle,def,t);
    const medals=(me.medals||0)+award.medalsEarned, result={...award,medals,expired:!held};
    const {caps}=game.limits(me.layout);
    const attackerChange={medals,res:amounts(k=>Math.min(caps[k],me.res[k]+award.got[k]))};
    if(me.active===ref.id) Object.assign(attackerChange,{active:'',activeUntil:0,onlineUntil:t+95000});
    tx.update(ar,attackerChange);
    if(def.lock===ref.id){
      const balance=stock(def,t);
      const changes={res:amounts(k=>balance[k]-award.got[k]),lockedUntil:0,lock:'',shieldUntil:award.shieldUntil};
      if(def.isBot) changes.stockAt=t;
      else if(held){
        changes.seq=def.seq+1;
        tx.create(dr.collection('pendingLoss').doc(ref.id),{seq:changes.seq,attacker:attack.attackerName,
          stars:award.stars,pct:award.pct,lost:award.got,time:t});
      }
      tx.update(dr,changes);
    }
    tx.update(ref,{result,finishedAt:t});
    return result;
  });
});
