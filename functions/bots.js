const {game,amounts,validLayout}=require('./game');
const first=['พี่เป็ด','ก๊าบ','เจ้าไข่','เป็ดน้อย','ลุงเป็ด','แม่เป็ด','หมวกฟาง','เป็ดแสบ','Captain','Ducky','Quack','Duck','Waddle','Sunny','Puddle'];
const last=['สายซิ่ง','ริมน้ำ','นักชิม','ไข่ดาว','ปากคลอง','ขนฟู','ติดปีก','สายลม','เท้าไฟ','ตื่นสาย','ส้มจี๊ด','จอมจุ้น','Splash','Pancake','Toast','Rocket','Pepper','Mango','Noodle','Moon','เมฆทอง','เรือบิน','ทุ่งข้าว','เกาะลอย','ฟ้าคราม','แสงดาว','สายหมอก'];
const BOT_COUNT=400;
const names=last.flatMap(suffix=>first.map(prefix=>prefix+suffix));
const shuffleNames=game.rng(719304);
for(let i=names.length-1;i>0;i--){
  const j=Math.floor(shuffleNames()*(i+1));
  [names[i],names[j]]=[names[j],names[i]];
}
function botName(i){return names[i];}
function bot(i, time) {
  const random=game.rng(15791*(i+1)), hq=i<300 ? i%10+1 : 11+(i-300)%5, layout=[];
  const cx=16+Math.floor(random()*7), cy=16+Math.floor(random()*7);
  function put(k,x,y,lv){layout.push({id:layout.length+1,k,x,y,lv});}
  put('hq',cx-1,cy-1,hq);
  const r=Math.min(5,Math.floor(game.maxCount('wall',hq)/8));
  if(r) for(let d=-r;d<r;d++){
    put('wall',cx+d,cy-r,hq); put('wall',cx+r,cy+d,hq);
    put('wall',cx-d,cy+r,hq); put('wall',cx-r,cy-d,hq);
  }
  // Spaced plots around the keep, and an outer ring of farms and camps.
  const inner=[],outer=[];
  for(let x=-12;x<=12;x+=3) for(let y=-12;y<=12;y+=3){
    const dist=Math.max(Math.abs(x),Math.abs(y));
    if(dist>=9) outer.push([cx+x,cy+y]);
    else if(dist>=3) inner.push([cx+x,cy+y]);
  }
  function shuffle(a){for(let j=a.length-1;j;j--){const n=Math.floor(random()*(j+1));[a[n],a[j]]=[a[j],a[n]];}}
  shuffle(inner);shuffle(outer);
  for(const [k,b] of Object.entries(game.B)){
    if(k==='wall'||k==='hq'||(b.unlock||1)>hq) continue;
    const n=game.maxCount(k,hq), plots=b.kind==='defense'?inner:outer;
    for(let j=0;j<n;j++){
      const at=plots.findIndex(([x,y])=>!layout.some(o=>x<o.x+game.B[o.k].size&&o.x<x+b.size&&y<o.y+game.B[o.k].size&&o.y<y+b.size));
      if(at<0) break;
      const [x,y]=plots.splice(at,1)[0];
      put(k,x,y,Math.max(1,game.bMaxLv(k,hq)-Math.floor(random()*3)));
    }
  }
  validLayout(layout);
  const caps=game.limits(layout).caps, stockCap=amounts(k=>Math.floor(caps[k]*(.5+random()*.45)));
  return {name:botName(i),layout,hq,medals:Math.max(0,Math.floor((hq-1)*100+random()*180-90)),
    isBot:true,res:stockCap,stockCap,stockAt:time,shieldUntil:0,lockedUntil:0,onlineUntil:0,seq:0};
}
module.exports={bot,botName,BOT_COUNT};
