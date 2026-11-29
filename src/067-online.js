// Firebase is initialized after the local game boots. Serialize settlement, report
// delivery and uploads so an older snapshot cannot overwrite a settled loss.
var raidConnection, raidWork = Promise.resolve(), raidScheduled = false, raidTimer;
var raidLastBase = '', raidSeen = [];
function raidCall(name, data) {
  if (screen === 'raid' && R && !R.over) return Promise.reject(Error('battle'));
  if (!raidConnection) raidConnection = new Promise(function (resolve, reject) {
    if (!DUCK_FIREBASE.projectId || !DUCK_FIREBASE.apiKey || DUCK_FIREBASE.backendReady === false) return reject(Error('config'));
    if (window.duckConnect) return resolve(window.duckConnect(DUCK_FIREBASE));
    var s = document.createElement('script'); s.src = 'firebase-sdk.js';
    s.onload = function () { if (window.duckConnect) resolve(window.duckConnect(DUCK_FIREBASE)); else reject(Error('sdk')); };
    s.onerror = function () { reject(Error('offline')); }; document.head.appendChild(s);
  }).catch(function (e) { raidConnection = null; throw e; });
  return raidConnection.then(function (call) {
    if (screen === 'raid' && R && !R.over) throw Error('battle');
    return call(name, data);
  });
}
function raidQueue(fn) {
  var task = raidWork.then(fn);
  raidWork = task.catch(function () {});
  return task;
}
function snapshotBase() {
  return { name: D.name, layout: D.buildings.filter(function (b) { return b.lv > 0; }).map(function (b) {
    return { id: b.id, k: b.k, x: b.x, y: b.y, lv: b.lv };
  }), res: { honey: Math.floor(D.res.honey), veggie: Math.floor(D.res.veggie), syrup: Math.floor(D.res.syrup) }, seq: D.defenseSeq || 0 };
}
function adjustResources(values, sign) {
  ['honey','veggie','syrup'].forEach(function (k) { D.res[k] = clamp(D.res[k] + sign * values[k], 0, capacity(k)); });
}
function receiveReports() {
  return raidCall('claimDefenseReports', { after: D.defenseSeq || 0 }).then(function (v) {
    v.reports.forEach(function (r) {
      if (r.seq <= (D.defenseSeq || 0)) return;
      if (r.seq !== (D.defenseSeq || 0) + 1) throw Error('report sequence');
      adjustResources(r.lost, -1); D.defenseSeq = r.seq;
      D.defenseInbox = [r].concat(D.defenseInbox || []).slice(0,30); D.defenseUnread = true;
    });
    writeSave();
    if (v.reports.length === 40) return receiveReports();
  });
}
function settlePending() {
  var pending = D.playerAttack;
  if (!pending) return Promise.resolve();
  return raidCall('finishAttack', pending).then(function (award) {
    if (!D.playerAttack || D.playerAttack.id !== pending.id) return;
    adjustResources(award.got, 1); D.res.coin += award.coins; if (typeof award.medals === 'number') D.medals = award.medals;
    D.lastPlayerResult = award; delete D.playerAttack; writeSave(); hud();
    if (screen === 'home') toast('ยืนยันผลบุกแล้ว · '+award.stars+' ดาว · เหรียญกล้าหาญผ่านศึก +'+(award.medalsEarned || 0)+' · เหรียญเป็ด +'+award.coins);
    return award;
  });
}
function syncBase() {
  if (!D.name || screen !== 'home' || document.hidden) return Promise.resolve();
  return settlePending().then(function () {
    var base = snapshotBase(), signature = JSON.stringify(base);
    return raidCall('uploadBase', signature === raidLastBase ? {seq:base.seq} : base).then(function (v) {
      if (v.recover) {
        D.playerAttack = {id:v.recover,events:[],ticks:0}; writeSave();
        return syncBase();
      }
      if (v.needReports) return receiveReports().then(syncBase);
      if (v.needBase) { raidLastBase = ''; return syncBase(); }
      if (v.locked) throw Error('locked');
      raidLastBase = signature; D.medals = v.medals || 0; writeSave();
      if (D.defenseUnread && !$('sheet').classList.contains('open') && screen === 'home') defenseMenu();
    });
  });
}
function scheduleBase() {
  if (raidScheduled || screen !== 'home' || document.hidden) return;
  raidScheduled = true;
  raidQueue(syncBase).then(function () { raidScheduled = false; }, function () { raidScheduled = false; });
}
function baseChanged() {
  if (!window.duckReady || DUCK_FIREBASE.backendReady === false) return;
  clearTimeout(raidTimer); raidTimer = setTimeout(scheduleBase, 900);
}
function bootRaids() {
  if (typeof navigator === 'undefined' || !DUCK_FIREBASE.projectId || DUCK_FIREBASE.backendReady === false) return;
  scheduleBase(); setInterval(scheduleBase, 60000);
  window.addEventListener('online', scheduleBase);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) scheduleBase(); });
}
function raidButton(body, label, fn, style) {
  var button = h('button', 'btn ' + (style || 'blue'), label); button.onclick = fn; body.appendChild(button); return button;
}
function raidLine(body,text) { var line=h('p','note'); line.textContent=text; body.appendChild(line); }
function lootText(r) { return 'น้ำผึ้ง '+fmt(r.honey)+' · น้ำผัก '+fmt(r.veggie)+' · ไซรัป '+fmt(r.syrup); }
function medalLeaderboard() {
  openSheet('อันดับเหรียญกล้าหาญผ่านศึก',function (body) {
    var personal=h('p','note'), status=h('p','note');
    personal.textContent='เหรียญของคุณ '+(D.medals || 0).toLocaleString()+' เหรียญ';
    body.appendChild(personal);
    raidLine(body,'บุกฐานผู้เล่นได้ 1 ดาว รับ 1 เหรียญ · แพ้ไม่เสียเหรียญ');
    body.appendChild(status);
    if (DUCK_FIREBASE.backendReady === false) {
      status.textContent='อันดับออนไลน์จะเปิดพร้อมระบบบุกผู้เล่น'; return;
    }
    status.textContent='กำลังโหลดอันดับ…';
    raidCall('getLeaderboard',{}).then(function (board) {
      if (!body.isConnected) return;
      personal.textContent='คุณ'+(board.ownRank ? 'อยู่อันดับ '+board.ownRank : 'ยังไม่มีอันดับ')+' · '+board.medals.toLocaleString()+' เหรียญ';
      status.textContent=board.rows.length ? 'ผู้เล่นเหรียญสูงสุด '+board.rows.length+' คน' : 'ยังไม่มีผู้เล่นสะสมเหรียญ';
      board.rows.forEach(function (row) {
        raidLine(body,'อันดับ '+row.rank+' · '+row.name+(row.self?' (คุณ)':'')+' · '+row.medals.toLocaleString()+' เหรียญ');
      });
    }).catch(function () {
      if (!body.isConnected) return;
      status.textContent='เชื่อมต่ออันดับผู้เล่นไม่ได้';
      raidButton(body,'ลองอีกครั้ง',medalLeaderboard);
    });
  });
}
function defenseMenu() {
  D.defenseUnread = false; writeSave();
  openSheet('รายงานถูกบุก',function (body) {
    if (!(D.defenseInbox || []).length) raidLine(body,'ยังไม่มีรายงานถูกบุก');
    (D.defenseInbox || []).forEach(function (r) {
      raidLine(body,r.attacker+' บุกได้ '+r.stars+' ดาว · ทำลาย '+Math.floor(r.pct*100)+'% · เสีย '+lootText(r.lost));
    });
  });
}
function attackMenu() {
  preloadRaidArmy(D.army, []);
  openSheet('เลือกโหมดบุก',function (body) {
    raidButton(body,'🐱 บุกฐานแมว',catMenu).id='cat-mode';
    raidButton(body,'⚔ บุกผู้เล่น',function () { raidSeen=[]; findBase(); },'green');
    raidButton(body,'🛡 รายงานถูกบุก',defenseMenu);
    raidButton(body,'🎖️ อันดับผู้เล่น',medalLeaderboard);
  });
}
function onlineError(e) {
  if (e.message === 'config') return 'เชื่อมต่อฐานผู้เล่นไม่ได้ ขณะนี้เซิร์ฟเวอร์บุกผู้เล่นยังไม่เปิดให้บริการ';
  if (e.message === 'locked') return 'ฐานเป็ดกำลังถูกบุก กรุณาลองอีกครั้งใน 4 นาที';
  if (e.code === 'functions/failed-precondition' || e.code === 'functions/not-found') return e.message;
  return 'เชื่อมต่อฐานผู้เล่นไม่ได้ กรุณาลองใหม่ หรือเล่นบุกฐานแมว';
}
function opponentTask(task,done,starting) {
  var marker;
  openSheet('บุกผู้เล่น',function (body) { marker=body; raidLine(body,starting?'กำลังเตรียมสนามรบ…':'กำลังค้นหาฐานเป็ด…'); });
  function visible(){return screen==='home' && marker.isConnected && $('sheet').classList.contains('open');}
  raidQueue(function () { if (visible()) return task(visible); }).then(function (v) {
    if (v && visible()) done(v);
  }).catch(function (e) { if (visible()) openSheet('บุกผู้เล่น',function (body) {
    raidLine(body,onlineError(e)); raidButton(body,'ค้นหาอีกครั้ง',findBase); raidButton(body,'บุกฐานแมว',catMenu);
  }); });
}
function findBase() {
  opponentTask(function (visible) {
    return syncBase().then(function () { if (visible()) return raidCall('findOpponent',{skip:raidSeen.slice(-12)}); });
  },function (base) {
    raidSeen.push(base.id); openSheet('บุกผู้เล่น',function (body) {
      raidLine(body,base.name+' · บ้านเป็ดเลเวล '+base.hq+' · 🎖️ เหรียญกล้าหาญผ่านศึก '+fmt(base.medals || 0));
      raidLine(body,'ปล้นได้สูงสุด · '+lootText(base.loot));
      raidButton(body,'⚔ เริ่มบุก',function () { beginPlayerRaid(base); },'green');
      raidButton(body,'ค้นหาฐานถัดไป',findBase);
    });
  });
}
function beginPlayerRaid(base) {
  if (!armyUsed() && !HERO_KEYS.some(function(k){return heroOpen(k)&&!heroRest(k);})) { toast('ฝึกทหารเป็ดก่อนเริ่มบุก'); return armyMenu(); }
  var nonce=Array.from(crypto.getRandomValues(new Uint32Array(4))).join('-');
  opponentTask(function () {
    return raidCall('startAttack',{target:base.id,nonce:nonce,army:D.army,resting:HERO_KEYS.filter(function(k){return heroRest(k)>0;})}).then(function (v) {
      D.playerAttack={id:v.id,events:[],ticks:0}; writeSave(); return v;
    });
  },function (v) {
    v.battle.localDeadline=Date.now()+v.remaining-3500;
    closeSheet(); enterRaid(0,v.battle);
  },true);
}
function saveRaidProgress() {
  D.army=Object.assign({},R.army);
  D.playerAttack={id:D.playerAttack.id,events:R.events.slice(),ticks:R.tick};
  writeSave();
}
function finishPlayerRaid() {
  D.army=Object.assign({},R.army);
  var id=D.playerAttack.id;
  D.playerAttack={id:id,events:R.events,ticks:R.tick}; writeSave();
  var current=R, projectedStars=R.stars || 0, pct=Math.floor((R.pct || 0)*100);
  openSheet('ผลการบุก · รอยืนยัน',function (body) {
    raidLine(body,'ทำลาย '+pct+'% · '+projectedStars+' ดาว');
    raidLine(body,'ปล้นได้ตามผลในเครื่อง · '+lootText(R.taken));
    raidLine(body,'กลับบ้านได้เลย เหรียญกล้าหาญผ่านศึกและเหรียญเป็ดจะเข้าหลังตรวจผล');
    raidButton(body,'กลับบ้าน',goHome,'green');
  });
  raidQueue(settlePending).then(function (r) {
    if(!r || R!==current) return;
    R.result=r; showResult();
  }).catch(function () {
    if(R===current) toast('บันทึกผลไว้ในเครื่องแล้ว จะส่งอีกครั้งเมื่อเชื่อมต่อได้');
  });
}
