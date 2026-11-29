const {parentPort}=require('node:worker_threads');
const {replay}=require('../functions/game');
parentPort.on('message', job=>{
  let verdict=null;
  if(job.submitted<job.expires) {
    const battle=JSON.parse(job.battle), input=JSON.parse(job.input);
    try { verdict=replay(battle,input.events,input.ticks,job.submitted-battle.startedAt); }
    catch { /* A rejected input log earns nothing. */ }
  }
  parentPort.postMessage({id:job.id,verdict});
});
