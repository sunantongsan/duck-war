'use strict';
const http=require('node:http');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {Worker}=require('node:worker_threads');
const {RaidStore,zero}=require('./store.cjs');

const ops=new Set(['uploadBase','findOpponent','startAttack','finishAttack','claimDefenseReports','getLeaderboard']);
const prefix='/duck-war/v1/';
function serve({file, origins, port, host='127.0.0.1'}) {
  const revisionFile=path.join(__dirname,'../revision');
  const fs=require('node:fs');
  const revision=fs.existsSync(revisionFile)?fs.readFileSync(revisionFile,'utf8').trim():null;
  const store=new RaidStore(file);
  store.seed();
  const worker=new Worker(path.join(__dirname,'verify.cjs'));
  let busy=false;
  function drain() {
    if(busy) return;
    const job=store.nextJob();
    if(job){busy=true;worker.postMessage(job);}
  }
  worker.on('message',({id,verdict})=>{store.apply(id,verdict||zero(),Date.now());busy=false;setImmediate(drain);});
  // A supervisor restarts the process on fatal worker errors; queued jobs survive in SQLite.
  worker.on('error',e=>{throw e;});
  worker.on('exit',code=>{if(code && !closing) process.exit(1);});
  let closing=false;
  const reap=setInterval(()=>{store.expire(Date.now());drain();},15000);
  const server=http.createServer({requestTimeout:15000,headersTimeout:10000}, async(req,res)=>{
    function reply(code,value) {
      res.writeHead(code,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});
      res.end(JSON.stringify(value));
    }
    try{
      const origin=req.headers.origin;
      if(origin && !origins.includes(origin)) return reply(403,{error:'ไม่อนุญาตให้เชื่อมต่อ'});
      if(origin){
        res.setHeader('Access-Control-Allow-Origin',origin);res.setHeader('Vary','Origin');
        res.setHeader('Access-Control-Allow-Headers','Authorization,Content-Type');
        res.setHeader('Access-Control-Allow-Methods','POST,OPTIONS');
      }
      if(req.url===prefix+'health' && req.method==='GET') return reply(200,{service:'duck-war',version:1,revision});
      const op=req.url.startsWith(prefix)?req.url.slice(prefix.length):'';
      if(!ops.has(op)) return reply(404,{error:'ไม่พบรายการนี้'});
      if(req.method==='OPTIONS'){res.writeHead(204);return res.end();}
      if(req.method!=='POST') return reply(405,{error:'คำขอไม่ถูกต้อง'});
      const token=/^Bearer ([a-f0-9]{64})$/.exec(req.headers.authorization||'');
      if(!token) return reply(401,{error:'ไม่พบรหัสประจำเครื่อง'});
      const uid=createHash('sha256').update('duck-war-v1:'+token[1]).digest('hex');
      const chunks=[];let received=0;
      for await(const chunk of req){received+=chunk.length;if(received>(op==='finishAttack'?1048576:98304))return reply(413,{error:'ข้อมูลเกินขนาด'});chunks.push(chunk);}
      let d;try{d=JSON.parse(Buffer.concat(chunks).toString());}catch{return reply(400,{error:'ข้อมูลไม่ถูกต้อง'});}
      if(!d || typeof d!=='object'||Array.isArray(d)) return reply(400,{error:'ข้อมูลไม่ถูกต้อง'});
      const result=store[op](uid,d,Date.now());
      reply(200,result);
      if(op==='finishAttack') setImmediate(drain);
    }catch(e){if(!e.status) console.error('Duck War request failed',e.name);if(!res.headersSent) reply(e.status||500,{error:e.status?e.message:'เชื่อมต่อฐานเป็ดไม่ได้'});}
  });
  server.listen(port,host,drain);
  return {server,store,async close(){closing=true;clearInterval(reap);await new Promise(r=>server.close(r));await worker.terminate();store.db.close();}};
}
if(require.main===module){
  const app=serve({file:process.env.DUCK_DB||'/var/lib/duck-war/raids.sqlite',
    origins:['https://appassets.androidplatform.net','https://sunantongsan.github.io'],port:Number(process.env.DUCK_PORT||17843)});
  process.on('SIGTERM',()=>app.close().then(()=>process.exit(0)));
}
module.exports={serve};
