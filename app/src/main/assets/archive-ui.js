'use strict';
const Archive = (() => {
 const all = window.SajjaArchive;
 const searchKey = s => s.toLowerCase().normalize('NFC').replace(/\s+/g,' ').trim();
 const hay = new Map(all.map(r=>[r[0],searchKey([r[0],...r.slice(1,6),r[0]==='ja-322'?'กระต่ายตื่นตูม hare':r[0]==='ja-002'?'น้ำกลางทะเลทราย water in the desert':''].join(' '))]));
 const el = id => document.getElementById(id);
 const tr = (th,en) => lang==='th'?th:en;
 const write = (id,s) => { el(id).textContent=s; };
 const button = (label,action,selected) => {
   const b=document.createElement('button'); b.textContent=label; b.onclick=action;
   if(selected!==undefined)b.setAttribute('aria-pressed',String(selected));
   return b;
 };
 let view='', filter='stories', query='', limit=30, selected=null, article=null, pages=null;
 let section='', chunks=[], at=0, spoken='th', ticket=0, speechId=100000, running=false, clip=null;
 let pageParent=null, listOffset=0;
 const loaded = new Map();
 function load(file,global) {
   if(loaded.has(file))return loaded.get(file);
   const work=new Promise((resolve,reject)=>{
     const tag=document.createElement('script');tag.src='archive/'+file+'.js';
     tag.onload=()=>{const value=window[global];tag.remove();resolve(value);};
     tag.onerror=()=>{tag.remove();loaded.delete(file);reject(new Error(file));};
     document.head.append(tag);
   });
   // The canonical catalogue is reused. Only the current story's body stays in memory.
   if(file==='canon-index')loaded.set(file,work);
   return work;
 }
 function pause() {
   speechId++; running=false;
   if(clip)clip.pause();
   if(window.SajjaDevice && view)SajjaDevice.stop();
   if(view==='article')controls();
 }
 function resetSound() {
   pause(); if(clip){clip.onended=null;clip.onerror=null;clip.removeAttribute('src');clip.load();clip=null;}
 }
 function shell() {
   el('home').hidden=true;el('reader').hidden=true;el('collection').hidden=false;
   el('catalogView').hidden=view!=='list';el('articleView').hidden=view!=='article';
   write('archiveBack',view==='list'?tr('‹ หน้าหลัก','‹ Home'):tr('‹ กลับ','‹ Back'));
 }
 function open(q) {
   stop();ticket++;resetSound();view='list';filter='stories';query=q;limit=30;listOffset=0;
   pageParent=null;selected=null;shell();el('catalogQuery').value=q;drawList();window.scrollTo(0,0);
 }
 const canonFilter=()=>filter==='narratives'||filter==='canon';
 async function drawList() {
   const stamp=++ticket;
   write('catalogName',tr('คลังเรื่องเล่า','Story library'));write('catalogQueryLabel',tr('ค้นชื่อ คำสอน หรือเลขอ้างอิง','Search titles, themes or references'));
   const tabs=[['stories',tr('ทุกเรื่อง','Stories')],['dhp',tr('ธรรมบท','Dhammapada')],['ja',tr('ชาดก','Jātaka')],['narratives',tr('ตอนบาลีเพิ่มเติม','Pāli episodes')],['canon',tr('พระบาลีทุกเล่ม','Full Pāli canon')]];
   el('catalogFilters').replaceChildren(...tabs.map(([k,l])=>button(l,()=>{filter=k;limit=30;drawList();},filter===k)));
   const needle=searchKey(query);const list=el('catalogRows');list.replaceChildren();el('moreRows').hidden=true;
   if(canonFilter()&&!pages){
     write('catalogCount',tr('กำลังเปิดสารบัญบนเครื่อง…','Opening the local index…'));
     try{pages=await load('canon-index','SajjaCanon');}catch{if(stamp===ticket)write('catalogCount',tr('เปิดสารบัญไม่ได้','Could not open index'));return;}
   }
   if(stamp!==ticket)return;
   const rows=canonFilter()?pages.map((p,i)=>({p,i})).filter(({p})=>(filter==='canon'||p[2])&&searchKey(p.join(' ')).includes(needle)):
     all.filter(r=>(filter==='stories'||r[0].startsWith(filter))&&hay.get(r[0]).includes(needle));
   const langIndex=lang==='th'?1:2;
   write('catalogCount',rows.length+' '+tr('รายการ','entries'));
   rows.slice(0,limit).forEach(item=>{
     const b=document.createElement('button'); b.className='row';const box=document.createElement('span'), title=document.createElement('strong'),desc=document.createElement('small');
     if(canonFilter()){title.textContent=item.p[1];desc.textContent=[item.p[2],item.p[0]].filter(Boolean).join(' · ');b.onclick=()=>{listOffset=scrollY;showPali(item.i,null);};}
     else{title.textContent=item[langIndex];desc.textContent=[item[3],lang==='th'?item[4]:null].filter(Boolean).join(' · ');b.onclick=()=>{listOffset=scrollY;showStory(item,false);};}
     box.append(title,desc);b.append(box);list.append(b);
   });
   el('moreRows').hidden=rows.length<=limit;write('moreRows',tr('แสดงอีก 30 รายการ','Show 30 more'));
 }
 function parts(text) {
   const result=[];
   for(const para of text.split(/\n\s*\n/)){
     let remaining=para.trim();
     while(remaining.length>450){
       const start=remaining.slice(0,450);
       let cut=Math.max(start.lastIndexOf('. '),start.lastIndexOf('? '),start.lastIndexOf('! '))+1;
       if(cut<160)cut=start.lastIndexOf(' ');if(cut<1)cut=450;
       result.push(remaining.slice(0,cut).trim());remaining=remaining.slice(cut).trim();
     }
     if(remaining)result.push(remaining);
   }
   return result;
 }
 function options() {
   const opts=[];
   if(selected[0]==='ja-322'||selected[0]==='ja-002')opts.push(['slides',tr('ภาพพร้อมเสียง','Illustrated telling')]);
   if(lang==='th')opts.push(['thai',tr('ข้อคิด / หัวเรื่องย่อ','Thai note')]);
   if(article.summary)opts.push(['summary',tr('เรื่องย่ออังกฤษ','Summary')]);
   opts.push(['body',tr('ต้นเรื่องอังกฤษ','Full story')],['verses',tr('คาถาฉบับอังกฤษ','Verses')]);
   return opts;
 }
 function selectPart(key){
   resetSound();section=key;at=0;
   if(key==='slides'){chunks=(selected[0]==='ja-002'?window.SajjaWater:window.SajjaHare).map(s=>s['narration_'+lang]);spoken=lang;}
   else if(key==='thai'){chunks=parts(selected[4]);spoken='th';}
   else{chunks=parts(article[key]);spoken='en';}
   el('partTabs').replaceChildren(...options().map(([k,l])=>button(l,()=>selectPart(k),k===section)));
   write('archiveMessage','');drawPart();
 }
 const saving=new Map();
 function remoteSlides(){return view==='article' && section==='slides' && selected && selected[0]==='ja-002';}
 function refreshSave(){
   const b=el('saveMedia');b.hidden=!remoteSlides();write('saveStatus','');
   if(b.hidden)return;
   const keys=StoryMedia.all(selected[0],lang,chunks.length);
   const finished=StoryMedia.available(keys), progress=saving.get(selected[0]+lang);
   b.disabled=finished || progress!==undefined;
   b.textContent=finished?tr('เก็บไว้ฟังออฟไลน์แล้ว','Saved for offline listening'):tr('เก็บทั้งเรื่องไว้ฟังออฟไลน์','Save this story offline');
   if(progress!==undefined)write('saveStatus',tr('กำลังเก็บไฟล์ ','Saving files ')+progress+' / '+keys.length);
 }
 async function saveMedia(){
   if(!remoteSlides())return;
   const id=selected[0],language=lang, job=id+language;
   if(saving.has(job))return;
   const keys=StoryMedia.all(id,language,chunks.length);
   let failed=false;
   saving.set(job,0);refreshSave();
   try{for(const [i,k] of keys.entries()){await StoryMedia.request(k,false);saving.set(job,i+1);if(remoteSlides()&&lang===language)refreshSave();}}
   catch{failed=true;}finally{saving.delete(job);if(remoteSlides()&&lang===language){refreshSave();if(failed)write('saveStatus',tr('โหลดไม่ครบ แตะเก็บอีกครั้งเพื่อโหลดต่อ','Download interrupted. Tap Save to continue.'));}}
 }
 let frameVersion=0;
 function drawPart(){
   const frame=++frameVersion;
   refreshSave();
   el('slideFigure').hidden=section!=='slides';
   if(section==='slides'){
     if(remoteSlides()){
       const id=selected[0],i=at,node=el('slideImage'),title=window.SajjaWater[i][lang];
       node.removeAttribute('src');node.hidden=true;node.alt=title;write('slideCaption',title);
       StoryMedia.request(StoryMedia.keys(id,lang,i)[0],true).then(uri=>{
         if(frame===frameVersion && remoteSlides()){node.src=uri;node.hidden=false;refreshSave();}
       }).catch(()=>{if(frame===frameVersion && remoteSlides())write('archiveMessage',tr('ภาพยังไม่อยู่ในเครื่อง เชื่อมต่อแล้วกดเล่นเพื่อโหลดต่อ','Image unavailable. Reconnect and press play to retry.'));});
     }else{
     el('slideImage').hidden=false;
     const img=Math.min(at,3);el('slideImage').src='scenes/hare-'+img+'.webp';
     const en=['The question at Jetavana','A sound under the palm','The fleeing herd','The lion investigates','Reflection'];
     const caption=lang==='th'?window.SajjaHare[at].title_th:en[at];
     el('slideImage').alt=caption;write('slideCaption',caption);
     }
   }
   el('articleText').lang=spoken;write('articleText',chunks[at]||'');controls();
 }
 function controls(){
   const pali=section==='pali';
   el('articlePlay').hidden=pali||!chunks.length;el('articlePlay').textContent=running?'Ⅱ':'▶';
   el('articlePlay').setAttribute('aria-label',running?tr('พักเสียง','Pause'):tr('ฟัง','Listen'));
   el('articlePrev').disabled=at===0;el('articleNext').disabled=at+1>=chunks.length;
   write('articleCount',chunks.length?(at+1)+' / '+chunks.length:'');
 }
 function move(step,play){
   const n=at+step;if(n<0||n>=chunks.length)return;
   resetSound();at=n;drawPart();if(play)startAudio();
 }
 function ended(){
   if(at+1<chunks.length){move(1,true);}else{resetSound();controls();write('archiveMessage',tr('จบตอนแล้ว','End of section'));}
 }
 async function startAudio(){
   if(!chunks.length||section==='pali')return;
   write('archiveMessage','');const stamp=++speechId;running=true;controls();
   if(section==='slides'){
     if(remoteSlides()&&!clip){
       const id=selected[0], language=lang, index=at;
       write('archiveMessage',tr('กำลังเปิดภาพและเสียง…','Opening picture and narration…'));
       try{
         const [image,sound]=await Promise.all(StoryMedia.keys(id,language,index).map(k=>StoryMedia.request(k,true)));
         if(stamp!==speechId||!running)return;
         el('slideImage').src=image;el('slideImage').hidden=false;clip=new Audio(sound);
         write('archiveMessage','');refreshSave();
         if(index+1<chunks.length)for(const k of StoryMedia.keys(id,language,index+1))StoryMedia.request(k,false).catch(()=>{});
       }catch{if(stamp===speechId){resetSound();write('archiveMessage',tr('โหลดไม่สำเร็จ เชื่อมต่อแล้วกดเล่นอีกครั้ง ไฟล์ที่โหลดแล้วจะใช้ต่อได้','Could not load this slide. Reconnect and press play to resume.'));}return;}
     }
     if(!clip)clip=new Audio('audio/ja-322-'+lang+'-'+at+'.m4a');
     clip.onended=()=>{if(stamp===speechId)ended();};clip.onerror=()=>fail(stamp,true);
     clip.play().catch(()=>fail(stamp,true));return;
   }
   if(!window.SajjaDevice || !SajjaDevice.speak(spoken,chunks[at],1,stamp))fail(stamp,false);
 }
 function fail(stamp,bundled){
   if(stamp!==speechId)return;resetSound();controls();
   write('archiveMessage',bundled?tr('เปิดไฟล์เสียงไม่ได้','Unable to play the audio file'):tr('หากต้องการฟัง กรุณาติดตั้งเสียงออฟไลน์'+(spoken==='th'?'ภาษาไทย':'ภาษาอังกฤษ')+'ในการตั้งค่าเสียงพูดของ Android','To listen, install the '+(spoken==='en'?'English':'Thai')+' offline voice in Android text-to-speech settings.'));
 }
 function voiceEvent(id,ok){
   if(Number(id)<100000)return false;
   if(view==='article'&&Number(id)===speechId&&running){if(ok)ended();else fail(Number(id),false);}
   return true;
 }
 function startArticle(){
   resetSound();view='article';section='';chunks=[];at=0;shell();el('articleView').hidden=true;window.scrollTo(0,0);return ++ticket;
 }
 function sourceUI(){
   const source=el('articleSource');source.replaceChildren();
   const credit=document.createElement('p');
   credit.textContent=selected[0].startsWith('ja')?'The Birth Stories (2023) · E. B. Cowell et al. · revised by Ānandajoti Bhikkhu · extracted and reformatted by Sajja · CC BY-SA 3.0 · creativecommons.org/licenses/by-sa/3.0/':'Buddhist Legends · E. W. Burlingame (1921) · Ancient Buddhist Texts';
   source.append(credit,button(tr('เปิดพระบาลีในเครื่อง','Read Pāli offline'),()=>showPali(article.pali,selected)));
   for(const [url,label] of [[article.thaiSource,tr('ที่มาฉบับไทย ↗','Thai source ↗')],[article.source,tr('ที่มาฉบับอังกฤษ ↗','English source ↗')]]){
     source.append(button(label,()=>{if(window.SajjaDevice)SajjaDevice.openCitation(url);else window.open(url,'_blank','noopener');}));
   }
 }
 async function showStory(row,play){
   const stamp=startArticle();selected=row;article=null;pageParent=null;
   try{
     const data=await load(row[0],'SajjaArticle');if(stamp!==ticket)return;
     if(data.id!==row[0])throw Error('Unexpected story');article=data;el('articleView').hidden=false;
     write('articleTitle',row[lang==='th'?1:2]);write('articleRef',[row[3],row[5]].filter(Boolean).join(' · '));
     sourceUI();selectPart(options()[0][0]);if(play)startAudio();
   }catch{if(stamp===ticket)showError();}
 }
 function showError(){
   el('articleView').hidden=false;section='';chunks=[];at=0;el('partTabs').replaceChildren();el('articleSource').replaceChildren();el('slideFigure').hidden=true;
   write('articleTitle',tr('เปิดเนื้อหาไม่ได้','Unable to open text'));write('articleRef','');write('articleText','');write('archiveMessage','');controls();
 }
 let paliId=null;
 async function showPali(i,parent){
   const stamp=startArticle();pageParent=parent;selected=null;paliId=i;
   try{
     if(!pages)pages=await load('canon-index','SajjaCanon');
     const data=await load('p-'+Math.floor(i/80),'SajjaPages');if(stamp!==ticket)return;
     const p=pages[i];section='pali';spoken='pi';chunks=parts(data[i]);if(!chunks.length)chunks=[p[1]];
     el('articleView').hidden=false;el('partTabs').replaceChildren();write('articleTitle',p[1]);write('articleRef',p[0]);
     const foot=el('articleSource');foot.replaceChildren();const note=document.createElement('p');note.textContent='World Tipiṭaka · CC0';foot.append(note);
     const stem=p[0].replace(/\.md$/,'')+'/';
     for(const [idx,child] of pages.entries())if(child[0].startsWith(stem)&&!child[0].slice(stem.length).includes('/'))foot.append(button(child[1],()=>showPali(idx,parent)));
     write('archiveMessage','');drawPart();
   }catch{if(stamp===ticket)showError();}
 }
 function back(){
   ticket++;resetSound();
   if(view==='article'&&pageParent){const last=pageParent;showStory(last,false);return;}
   if(view==='article'){view='list';selected=null;pageParent=null;article=null;shell();drawList().then(()=>window.scrollTo(0,listOffset));return;}
   view='';el('collection').hidden=true;home();
 }
 function language(){
   if(view==='list'){drawList();shell();}
   else if(selected)showStory(selected,false);else if(paliId!==null)showPali(paliId,pageParent);
 }
 function featured(play){
   open('');showStory(all.find(r=>r[0]==='ja-322'),play);
 }
 document.addEventListener('DOMContentLoaded',()=>{
   el('saveMedia').onclick=saveMedia;el('archiveBack').onclick=back;el('catalogQuery').oninput=e=>{query=e.target.value;limit=30;drawList();};
   el('moreRows').onclick=()=>{limit+=30;drawList();};el('articlePlay').onclick=()=>running?pause():startAudio();
   el('articlePrev').onclick=()=>move(-1,running);el('articleNext').onclick=()=>move(1,running);
 });
 return {open,featured,water:()=>{open('');showStory(all.find(r=>r[0]==='ja-002'),true);},language,pause,back,voiceEvent,active:()=>!!view,matches:q=>[...hay.values()].some(v=>v.includes(searchKey(q)))};
})();
