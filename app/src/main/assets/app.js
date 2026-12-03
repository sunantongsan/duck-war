'use strict';
const copy = {
 th: {headline:'สัจจะ นิทานธรรมะ',subtitle:'ฟังเรื่องเล่าจากพระไตรปิฎก',featured:'เรื่องแนะนำ',shelfTitle:'เลือกเรื่องฟัง',query:'วันนี้อยากฟังเรื่องอะไร',search:'ค้นหา',found:'เรื่องที่ตรงกับสิ่งที่คุณสนใจ',miss:'ยังไม่พบเรื่องที่ตรง ลองเลือกจากคลังด้านล่าง',back:'‹  กลับไปคลังเรื่องเล่า',full:'เรื่องเต็ม',brief:'ฉบับย่อ',reading:'บทเล่า',sourceLabel:'เรียบเรียงจากพระสูตร',sourceLink:'อ่านพระสูตรต้นทาง ↗',voiceLabel:'เสียงบรรยาย',voices:['เสียงประจำเรื่อง','สังเคราะห์เสียงบนเครื่อง'],listen:'เริ่มฟัง',resume:'ฟังต่อ',playing:'กำลังเล่า',pause:'พักเสียง',ended:'ฟังอีกครั้ง',part:'ตอน',voiceFail:'เครื่องนี้ยังไม่มีเสียงออฟไลน์ที่พร้อมใช้สำหรับภาษานี้ กำลังใช้เสียงประจำเรื่อง',error:'เปิดเสียงประจำเรื่องไม่ได้ กรุณาลองอีกครั้ง',rate:'ความเร็วในการเล่า'},
 en: {headline:'Sajja · Dhamma Stories',subtitle:'Listen to stories from the Tipiṭaka',featured:'Featured story',shelfTitle:'Choose a story',query:'What is on your mind today?',search:'Find',found:'Stories related to your words',miss:'No matching story yet. Explore the collection below.',back:'‹  Back to stories',full:'Full story',brief:'Short telling',reading:'Story text',sourceLabel:'Retold from the discourse',sourceLink:'Read the source ↗',voiceLabel:'Narration voice',voices:['Story voice','On-device synthesis'],listen:'Listen',resume:'Resume',playing:'Now playing',pause:'Pause',ended:'Play again',part:'Part',voiceFail:'An offline system voice is unavailable for this language. Switching to the story voice.',error:'The story audio could not play. Please try again.',rate:'Narration speed'}
};
const $ = id => document.getElementById(id);
const stored = key => { try { return localStorage.getItem(key); } catch (_) { return null; } };
function save(key,value) { try { localStorage.setItem(key,value); } catch (_) {} }
let lang = stored('language') === 'en' ? 'en' : 'th';
let story = null, short = false, plan = [], pos = 0, status = 'idle';
let voice = 'bundle', rate = 1, epoch = 0, player = null;
const models = { th:trainFinder(stories,'th'), en:trainFinder(stories,'en') };
const symbols = {mirror:'◉',arrow:'↗',lute:'♪'};
const txt = k => copy[lang][k];
function setText(id,s){ $(id).textContent=s; }
function pressed(id,b){ $(id).setAttribute('aria-pressed',String(b)); }
function stop() {
 epoch++;
 if (player) { player.onended=null; player.onerror=null; player.pause(); player.removeAttribute('src'); player.load(); player=null; }
 if (window.SajjaDevice) SajjaDevice.stop();
 status='idle';
}
function rows(items) {
 const list=$('library'); list.replaceChildren();
 for (const s of items) {
   const row=document.createElement('button'); row.className='row';
   const icon=document.createElement('span'); icon.className='emblem '+s.color; icon.textContent=symbols[s.id]; icon.setAttribute('aria-hidden','true');
   const info=document.createElement('span'), name=document.createElement('strong'), topic=document.createElement('small');
   name.textContent=s[lang].title; topic.textContent=s[lang].theme+' · '+s.ref; info.append(name,topic);
   const arrow=document.createElement('span'); arrow.textContent='›'; arrow.className='chev'; arrow.setAttribute('aria-hidden','true');
   row.append(icon,info,arrow); row.onclick=()=>openStory(s,false); list.append(row);
 }
}
function find() {
 const q=$('query').value.trim(); const hits=q ? models[lang](q) : [];
 setText('match',q ? txt(hits.length ? 'found':'miss') : '');
 rows(hits.length ? hits.map(hit=>hit.story) : stories);
}
function home() {
 stop(); story=null; $('home').hidden=false; $('reader').hidden=true; find(); window.scrollTo(0,0);
}
function header() {
 document.documentElement.lang=lang;
 for(const id of ['headline','subtitle','featured','shelfTitle','search','back','full','brief','reading','sourceLabel','sourceLink','voiceLabel']) setText(id,txt(id));
 setText('openWater',lang==='th'?'ฟังตอน น้ำกลางทะเลทราย  ›':'Listen to Water in the Desert  ›'); setText('featuredTitle',lang==='th'?'กระต่ายตื่นตูม':'The Frightened Hare'); setText('openArchive',lang==='th'?'เปิดคลังธรรมบท ชาดก และพระบาลี  ›':'Browse Dhammapada, Jātaka and Pāli texts  ›'); $('heroPlay').setAttribute('aria-label',txt('listen')+' · '+$('featuredTitle').textContent);
 $('query').placeholder=txt('query'); $('query').setAttribute('aria-label',txt('query'));
 pressed('th',lang==='th'); pressed('en',lang==='en');
 $('voice').replaceChildren(...txt('voices').map((name,i)=>new Option(name,i?'device':'bundle')));
 $('voice').value=voice;
}
function renderPlayer() {
 const on=status==='playing';
 setText('play',on?'Ⅱ':'▶'); $('play').setAttribute('aria-label',txt(on?'pause':status==='done'?'ended':'listen'));
 setText('playerStatus',txt(on?'playing':status==='done'?'ended':status==='paused'?'resume':'listen'));
 setText('count',txt('part')+' '+(pos+1)+' / '+plan.length);
 setText('speed',rate+'×'); $('speed').setAttribute('aria-label',txt('rate')+' '+rate+'×');
 Array.from($('passages').children).forEach((el,i)=>el.setAttribute('aria-current',String(i===pos)));
}
function reader() {
 const part=story[lang]; plan=passagePlan(story,lang,short);
 setText('ref',story.ref+' · '+part.theme); setText('title',part.title); setText('hint',part.hint);
 setText('source',story.source+' · '+story.ref); $('sourceLink').href=story.url;
 pressed('full',!short); pressed('brief',short); $('voice').value=voice;
 $('passages').replaceChildren(...plan.map((idx,i)=>{
   const b=document.createElement('button'); b.className='passage'; b.textContent=part.lines[idx];
   b.onclick=()=>{stop();pos=i;start();}; return b;
 }));
 renderPlayer();
}
function openStory(s,autoplay) {
 stop(); story=s; pos=0; short=false; setText('message',''); $('home').hidden=true; $('reader').hidden=false;
 reader(); window.scrollTo(0,0); if(autoplay)start();
}
function next() {
 stop();
 if(pos+1<plan.length){pos++; start();}
 else {status='done';renderPlayer();}
}
function start() {
 if(status==='done'){stop();pos=0;}
 const stamp=++epoch; status='playing'; renderPlayer();
 if(voice==='device' && window.SajjaDevice && SajjaDevice.speak(lang,story[lang].lines[plan[pos]],rate,stamp)) return;
 if(voice==='device'){voice='bundle';$('voice').value=voice;setText('message',txt('voiceFail'));}
 if(!player)player=new Audio('audio/'+story.id+'-'+lang+'-'+plan[pos]+'.m4a');
 player.playbackRate=rate;
 player.onended=()=>{if(stamp===epoch)next();};
 const fail=()=>{if(stamp===epoch){stop();setText('message',txt('error'));renderPlayer();}};
 player.onerror=fail;
 player.play().catch(fail);
}
window.sajjaVoiceEvent=(stamp,ok)=>{
 if (Archive.voiceEvent(stamp,ok)) return;
 if(Number(stamp)!==epoch||!story||status!=='playing')return;
 if(ok)next();else {stop();voice='bundle';$('voice').value=voice;setText('message',txt('voiceFail'));start();}
};
function pause(){
 if(status!=='playing')return;
 epoch++; if(player)player.pause(); if(window.SajjaDevice)SajjaDevice.stop();
 status='paused';renderPlayer();
}
function setLang(nextLang) {
 if(lang===nextLang)return;
 stop();lang=nextLang;save('language',lang);setText('message','');$('query').value='';header();
 if(Archive.active())Archive.language();else if(story)reader();else find();
}
$('th').onclick=()=>setLang('th');$('en').onclick=()=>setLang('en');
$('finder').onsubmit=e=>{e.preventDefault();find();$('query').blur();const q=$('query').value.trim();if(q && Archive.matches(q))Archive.open(q);}; $('query').oninput=()=>{if(!$('query').value)find();};
$('back').onclick=home; $('heroPlay').onclick=()=>Archive.featured(true); $('openWater').onclick=()=>Archive.water(); $('openArchive').onclick=()=>Archive.open('');
$('play').onclick=()=>status==='playing'?pause():start();
for(const id of ['full','brief'])$(id).onclick=()=>{const value=id==='brief';if(value===short)return;stop();short=value;pos=0;reader();};
$('speed').onclick=()=>{const rates=[0.85,1,1.15,1.3];rate=rates[(rates.indexOf(rate)+1)%rates.length];if(player)player.playbackRate=rate;if(voice==='device'&&status==='playing'){stop();start();}renderPlayer();};
$('voice').onchange=()=>{const on=status==='playing';stop();voice=$('voice').value;setText('message','');if(on)start();else renderPlayer();};
$('sourceLink').onclick=e=>{if(window.SajjaDevice){e.preventDefault();SajjaDevice.openSource(story.ref);}};
window.sajjaBack=()=>{if(Archive.active()){Archive.back();return true;}if(!story)return false;home();return true;};
document.addEventListener('visibilitychange',()=>{if(document.hidden){pause();Archive.pause();}});
window.sajjaPause=()=>{pause();Archive.pause();};
header();home();
