const {initializeApp,applicationDefault}=require('firebase-admin/app');
const {getFirestore}=require('firebase-admin/firestore');
const {bot,BOT_COUNT}=require('./bots');
async function seed(){
  const projectId=process.argv[2];
  if(!projectId) throw Error('node functions/seed.js PROJECT_ID');
  initializeApp({projectId,credential:applicationDefault()});
  const db=getFirestore('duck-war'); let created=0;
  for(let offset=0;offset<BOT_COUNT;offset+=25){
    await Promise.all(Array.from({length:Math.min(25,BOT_COUNT-offset)},async (_,n)=>{
      const i=offset+n,ref=db.doc('players/bot-'+String(i+1).padStart(3,'0'));
      const base=bot(i,Date.now());
      try{await ref.create(base);created++;}
      catch(e){
        if(e.code!==6) throw e;
        await db.runTransaction(async tx=>{
          const existing=(await tx.get(ref)).data();
          if(existing?.isBot && existing.medals==null) tx.update(ref,{medals:base.medals});
        });
      }
    }));
  }
  console.log('Created',created,'bases in',projectId,'of',BOT_COUNT,'total');
}
seed().catch(e=>{console.error(e.message);process.exitCode=1;});
