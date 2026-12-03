'use strict';
const el = id => document.getElementById(id);
const native = window.SajjaDevice;
const pref = key => localStorage.getItem('sajja.' + key) || '';
const save = (key,value) => localStorage.setItem('sajja.' + key, value);
let lang = pref('language') || 'th';
const t = (th,en) => lang === 'th' ? th : en;
const free = ['ja-322','ja-002','mirror'];
const art = SajjaArt.photos;
const artPath = photo => 'gallery/' + photo.id + '.webp';
const credits = new Map(art.map(p => [artPath(p), p]));
const unlocked = c => free.includes(c.id) || Boolean(native && native.unlocked(c.id));
const elNew = (tag, text, cls) => {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (cls) node.className = cls;
  return node;
};
function button(text,click,cls) {
  const b = elNew('button',text,cls);
  b.onclick = click;
  return b;
}
function openLink(url) { if (native) native.openCitation(url); else window.open(url,'_blank','noopener'); }
const collection = kind => ({ja:t('ชาดก','Jātaka'),dhp:t('ธรรมบท','Dhammapada'),sutta:t('พระสูตร','Discourses')})[kind];
const chaptersTH = 'ยมก|อัปปมาท|จิตต|ปุปผ|พาล|บัณฑิต|อรหันต|สหัสส|ปาป|ทัณฑ|ชรา|อัตต|โลก|พุทธ|สุข|ปิย|โกธ|มล|ธัมมัฏฐ|มัคค|ปกิณณก|นิรย|นาค|ตัณหา|ภิกขุ|พราหมณ'.split('|');
const chaptersEN = 'Pairs|Diligence|The Mind|Flowers|Fools|The Wise|The Arahant|Thousands|Evil|Violence|Old Age|The Self|The World|The Buddha|Happiness|Affection|Anger|Impurities|The Just|The Path|Miscellaneous|Hell|The Elephant|Craving|The Monk|The Brahmin'.split('|');
function chapter(c) {
  if(c.kind==='dhp') return t('บทที่ '+c.ch+' · '+chaptersTH[c.ch-1]+'วรรค','Chapter '+c.ch+' · '+chaptersEN[c.ch-1]);
  if(c.kind==='ja') return t('นิบาตที่ ','Book ')+c.ch;
  return collection(c.kind);
}
const cards=[], byId=new Map(), byThai=new Map();
for(const row of SajjaArchive){
  const [id,th,en,ref,lesson,locator,order,ch,pali]=row;
  const kind=id.startsWith('ja-')?'ja':'dhp';
  if(kind==='dhp' && byThai.has(order)){byThai.get(order).parts.push(id);continue;}
  const c={id,th,en,ref,lesson,locator,ch,pali,kind,parts:[id]};
  if(kind==='dhp')byThai.set(order,c);
  cards.push(c);byId.set(id,c);
}
for(const s of stories){
  const c={id:s.id,th:s.th.title,en:s.en.title,ref:s.ref,kind:'sutta',ch:1,s};
  cards.push(c);byId.set(c.id,c);
}
const title = c => c.id==='ja-322'?t('กระต่ายตื่นตูม','The Hare and the Falling Fruit'):c.id==='ja-002'?t('น้ำกลางทะเลทราย','Water in the Desert'):c[lang];
const normalize = s => String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const artName = s => normalize(s).replace(/[^a-z]/g,'').replace(/jataka.*/,'');
const matching = c => {
  const key=artName(c.pali);
  return key.length<4?[]:art.filter(p=>p.group==='stories' && /jataka/i.test(p.title) && artName(p.title)===key);
};
const themePhotos=art.filter(p=>p.group==='thai');
const generic=['bodhi.webp',artPath(art.find(p=>p.title.includes('Jataka Park View'))),...themePhotos.map(artPath)];
function images(c){
  if(c.id==='ja-322'||c.id==='ja-002'){
    const name=c.id==='ja-322'?'hare':'water';
    return [...[0,1,2,3].map(i=>'scenes/'+name+'-'+i+'.webp'),generic[1],'bodhi.webp'];
  }
  const offset=Array.from(c.id).reduce((n,s)=>n*31+s.charCodeAt(0)>>>0,0)%generic.length;
  const motifs=['king','queen','prince','merchant','monk','elephant','monkey','lion','deer','hare','turtle','snake','fish','bird','peacock','brahmin','tree','water','village','river','forest','mother','father','farmer','ascetic'];
  const words=normalize(c.en);
  const tags=motifs.filter(m=>new RegExp('\\b'+m+'s?\\b').test(words));
  const related=art.filter(p=>tags.some(m=>new RegExp('\\b'+m+'s?\\b').test(normalize(p.title))));
  return [...new Set([...matching(c).map(artPath),...related.slice(0,3).map(artPath),...Array.from({length:6},(_,i)=>generic[(offset+i*5)%generic.length])])].slice(0,6);
}
const reference=c=>lang==='en'?c.ref.replace(/^ชาดก /,'Jātaka '):c.ref;
const formatCount=n=>n.toLocaleString(lang==='th'?'th-TH':'en-US');
let page='shelf', kind='',book=0,filter='',limit=32,current=null,slides=[],index=0,playing=false,serial=1,activeSpeech=0,queue=null;
let speed=Number(pref('rate'))||1;
let modal='',voiceDraft=lang,extraType='',extraLimit=32;
function show(name){
  page=name;
  for(const id of ['shelf','reader','extra'])el(id).hidden=id!==name;
  window.scrollTo(0,0);
}
function dialog(name,heading){
  modal=name;el('dlgTitle').textContent=heading;
  for(const id of ['dlgBody','dlgActions','dlgStatus'])el(id).replaceChildren();
  el('dialog').hidden=false;
}
function dismiss(){modal='';el('dialog').hidden=true;}
function chooseVoices(){
  stop();
  voiceDraft=lang;
  dialog('voices',t('ภาษาและเสียงเล่า','Language and narrator'));
  const language=elNew('select');language.setAttribute('aria-label','ภาษา / Language');
  for(const [v,label] of [['th','ไทย'],['en','English']])language.add(new Option(label,v));
  language.value=lang;
  const voices=elNew('select');voices.id='voiceNames';voices.setAttribute('aria-label','เสียง / Voice');
  const hint=elNew('p');hint.id='voiceHelp';
  function refresh(){
    const old=voices.value;voiceDraft=language.value;
    let available=[];try{available=JSON.parse(native.voices(voiceDraft));}catch(_){}
    voices.replaceChildren();
    for(const name of available)voices.add(new Option(name,name));
    if(available.length){const chosen=available.includes(old)?old:native.chosenVoice(voiceDraft);if(available.includes(chosen))voices.value=chosen;}
    voices.disabled=!available.length;
    hint.textContent=available.length?'':'ดาวน์โหลดเสียงออฟไลน์ในระบบ หรืออ่านเป็นข้อความได้ · Install an offline voice or continue reading.';
  }
  language.onchange=refresh;window.sajjaVoicesChanged=()=>{if(modal==='voices')refresh();};
  refresh();
  el('dlgBody').append(language,voices,hint,
    button(t('ฟังตัวอย่าง','Preview voice'),()=>{if(!voices.value)return;native.chooseVoice(voiceDraft,voices.value);native.speak(voiceDraft,voiceDraft==='th'?'ขอต้อนรับสู่สัจจะ นิทานธรรมะ':'Welcome to Sajja. Let us listen to a story.',speed,++serial);},'light'),
    button(t('ตั้งค่าเสียงใน Android','Android voice settings'),()=>native&&native.voiceSettings(),'light'));
  if(native&&native.patchRevision){
    const state=elNew('small');
    const showVersion=(rev,ok)=>{state.textContent=t('แพตช์เนื้อหา ','Content revision ')+rev+(ok?'':t(' · ออฟไลน์ ใช้ข้อมูลในเครื่อง',' · Offline, using saved content'));};
    showVersion(native.patchRevision(),true);
    window.sajjaPatchStatus=showVersion;
    el('dlgBody').append(button(t('ตรวจแพตช์','Check for content updates'),()=>{state.textContent=t('กำลังตรวจแพตช์…','Checking…');native.syncPatches();},'light'),state);
  }
  if(native&&native.needsPrivacyOptions())el('dlgBody').append(button(t('ความเป็นส่วนตัวของโฆษณา','Ad privacy choices'),()=>native.privacySettings(),'light'));
  el('dlgActions').append(button(t('ใช้ภาษานี้','Continue'),()=>{
    if(native){native.stop();if(voices.value)native.chooseVoice(voiceDraft,voices.value);}
    lang=voiceDraft;save('language',lang);dismiss();labels();
    if(page==='reader'&&current)prepare(current,false,index);else if(page==='extra')openExtra(extraType);else shelf();
  },'primary'));
}
function labels(){
  document.documentElement.lang=lang;
  el('settings').textContent=t('ภาษา / เสียง','Language / voice');
  el('query').placeholder=t('ค้นหาชื่อเรื่อง ข้อคิด หรือเลขอ้างอิง','Find a story, lesson or reference');
  el('query').setAttribute('aria-label',el('query').placeholder);
  el('back').textContent=el('extraBack').textContent=t('‹ กลับ','‹ Back');
  el('more').textContent=el('extraMore').textContent=t('ดูเพิ่มเติม','Show more');
  el('speed').textContent=speed+'×';
}
function cover(label,meta,src,click){
  const b=button('',click,'card'),im=elNew('img');
  im.alt='';im.loading='lazy';im.src=src;
  const wrap=elNew('span');wrap.append(elNew('strong',label),elNew('small',meta));b.append(im,wrap);return b;
}
function status(c){return free.includes(c.id)?t('ฟังฟรี','Free'):unlocked(c)?t('ปลดล็อกแล้ว','Unlocked'):t('ดูโฆษณาเพื่อปลดล็อก','Unlock with an ad');}
function section(root,label){root.append(elNew('h2',label));const grid=elNew('div',null,'grid');root.append(grid);return grid;}
function storyCard(c){
  const src=c.id==='ja-322'?'scenes/hare-1.webp':c.id==='ja-002'?'scenes/water-2.webp':c.id==='mirror'?'bodhi.webp':images(c)[0];
  return cover(title(c),reference(c)+' · '+status(c),src,()=>chooseStory(c));
}
function reset(){stop();queue=null;current=null;kind='';book=0;filter='';limit=32;el('query').value='';shelf();}
function shelf(){
  show('shelf');
  const query=normalize(el('query').value.trim());
  el('shelfTag').textContent=t('สัจจะ นิทานธรรมะ','Sajja · Dhamma stories');
  el('shelfTitle').textContent=kind?(book?chapter({kind,ch:book}):collection(kind)):t('เลือกเรื่องฟัง','Listen to a story');
  const filters=el('filters');filters.replaceChildren();
  const chip=(name,fn,on)=>{const b=button(name,fn);b.setAttribute('aria-pressed',String(!!on));filters.append(b);};
  chip(t('หน้าหลัก','Home'),reset,!kind&&!filter);
  for(const k of ['dhp','ja','sutta'])chip(collection(k),()=>{kind=k;book=0;filter='';limit=32;el('query').value='';shelf();},kind===k);
  chip(t('ฟังได้แล้ว','Available'),()=>{kind='';book=0;filter='open';limit=32;shelf();},filter==='open');
  chip(t('คลังภาพ','Artwork'),()=>openExtra('art'));
  chip(t('พระบาลี','Pāli texts'),()=>openExtra('canon'));
  const resume=byId.get(pref('recent'));el('resume').hidden=!resume||!unlocked(resume);
  if(resume){el('resume').textContent=t('ฟังต่อ · ','Continue · ')+title(resume);el('resume').onclick=()=>chooseStory(resume);}
  const root=el('listing');root.replaceChildren();el('more').hidden=true;
  if(query||filter||book||kind==='sutta'){
    const rows=cards.filter(c=>(!kind||c.kind===kind)&&(!book||c.ch===book)&&(!filter||unlocked(c))&&(!query||normalize([c.th,c.en,c.ref,c.lesson,c.id,title(c),...(c.s?c.s.th.cues.concat(c.s.en.cues):[])].join(' ')).includes(query)));
    const g=section(root,formatCount(rows.length)+t(' เรื่อง',' stories'));for(const c of rows.slice(0,limit))g.append(storyCard(c));
    el('more').hidden=rows.length<=limit;return;
  }
  if(!kind){const g=section(root,t('เริ่มฟังฟรี','Free to listen'));for(const id of free)g.append(storyCard(byId.get(id)));}
  for(const k of kind?[kind]:['dhp','ja']){
    const grid=section(root,collection(k));
    const groups=new Map();for(const c of cards.filter(c=>c.kind===k)){if(!groups.has(c.ch))groups.set(c.ch,[]);groups.get(c.ch).push(c);}
    for(const [num,rows] of [...groups].sort((a,b)=>a[0]-b[0])){
      grid.append(cover(chapter(rows[0]),rows.length+t(' เรื่อง',' stories'),artPath(art[(num*7+(k==='ja'?42:0))%art.length]),()=>{kind=k;book=num;limit=32;shelf();}));
    }
  }
}
const scripts=new Map();
function loadScript(path,variable){
  if(!scripts.has(path)){
    scripts.set(path,new Promise((resolve,reject)=>{const script=elNew('script');script.src='archive/'+path+'.js';
      script.onload=()=>{resolve(window[variable]);script.remove();};
      script.onerror=()=>{scripts.delete(path);script.remove();reject(Error(path));};document.head.append(script);}));
  }
  return scripts.get(path);
}
function splitText(text){
  const out=[];let chunk='';
  for(const paragraph of text.trim().split(/\n\s*\n/)){
    let rest=paragraph.trim();
    while(rest.length){
      let end=Math.min(rest.length,850);
      if(end<rest.length){
        const stop=rest.lastIndexOf(' ',end);
        if(stop>300)end=stop;
      }
      const next=rest.slice(0,end);rest=rest.slice(end).trimStart();
      if(chunk.length+next.length+2>850){if(chunk)out.push(chunk);chunk='';}
      chunk+=(chunk?'\n\n':'')+next;
    }
  }
  if(chunk)out.push(chunk);return out;
}
async function hareReading(){
  const info=await loadScript('ja-322','SajjaArticle');
  const verses=lang==='th'?info.thaiPassage.split('\n\n'):info.verses.split(/\n(?=[2-4]\. )/);
  const intro=SajjaIntroductions['ja-322'];
  const setting=t('เหตุที่ทรงเล่า · อรรถกถา','Setting · Commentary');
  const tale=t('นิทานจากอรรถกถา','Story from the commentary');
  const teaching=t('คาถา · ฉบับหลวง ข้อ ๕๘๗–๕๘๙','Source verses 2–4');
  const slides=[];
  const add=(label,pic,text)=>slides.push({label,pic,text});
  add(t('บทเกริ่น · สะพานบรุกลิน','Introduction · Brooklyn Bridge'),'bodhi.webp',intro[lang]);
  add(setting,'scenes/hare-0.webp',t(
    'อรรถกถาเล่าว่า ระหว่างกลับจากบิณฑบาต ภิกษุกลุ่มหนึ่งเห็นนักบวชนอนบนหนาม จึงไปทูลถามพระพุทธเจ้าที่พระเชตวันว่า การทรมานตนเช่นนี้มีแก่นสารอย่างไร พระองค์ทรงยกเรื่องกระต่ายที่ตกใจเสียงดังขึ้นมาเปรียบ เมื่อภิกษุขอฟังเรื่องนั้น พระองค์จึงทรงเล่าเรื่องในอดีต',
    'The commentary tells how some monks, returning from their alms round, saw ascetics lying on thorns. At Jetavana they asked the Buddha what value such practices held. He compared them to the noise that frightened a hare. When the monks asked about the hare, he told this story.'));
  add(tale,'scenes/hare-1.webp',t(
    'ครั้งหนึ่ง มีกระต่ายนอนอยู่ใต้ใบตาลใกล้ต้นมะตูม มันกำลังนึกว่า ถ้าแผ่นดินถล่ม จะหนีไปทางไหน พอดีลูกมะตูมสุกหล่นกระทบใบตาลเสียงดัง กระต่ายนึกว่าแผ่นดินถล่มจริง ๆ มันกระโดดหนีทันทีโดยไม่ได้หันไปดู',
    'A hare was resting under a palm leaf beside a wood apple tree. It was wondering where it could go if the earth broke up. Just then a ripe fruit fell on the palm leaf with a thud. Convinced that the earth was breaking up, the hare bounded away without looking back.'));
  add(tale,'scenes/hare-2.webp',t(
    'กระต่ายอีกตัวเห็นมันวิ่งก็ถามว่าหนีอะไร พอได้ยินว่าแผ่นดินถล่ม ก็วิ่งตามไป ฝูงกวางเห็นกระต่ายหนีก็หนีด้วย หมูป่า ควาย และช้างต่างวิ่งตามกันไป ราชสีห์เห็นฝูงสัตว์กำลังมุ่งไปทางทะเล จึงวิ่งไปดักข้างหน้า แล้วคำรามสามครั้ง ฝูงสัตว์หยุดอยู่ตรงนั้น',
    'Another hare ran alongside and asked what was wrong. Hearing that the earth was breaking up, it fled too. Deer followed the hares. Wild pigs, buffaloes and elephants joined them. A lion saw the animals heading toward the sea. He ran ahead and roared three times. The herd stopped.'));
  add(tale,'scenes/hare-3.webp',t(
    'ราชสีห์ถามว่า ใครเห็นแผ่นดินถล่ม พวกสัตว์บอกให้ถามช้าง ช้างก็บอกให้ถามสัตว์อื่น ราชสีห์ถามย้อนทีละพวก จนพบกระต่ายตัวแรก กระต่ายบอกว่าได้ยินเสียงตอนนอนอยู่ใต้ใบตาล ราชสีห์ให้ฝูงสัตว์รอ แล้วให้กระต่ายขึ้นหลัง พากลับไปยังต้นมะตูม กระต่ายยังกลัวอยู่ จึงชี้ที่เกิดเหตุให้ดูแต่ไกล คาถาข้อต่อไปนี้เป็นคำของกระต่าย',
    'The lion asked who had seen the earth break up. The herd referred him to the elephants, who referred him to other animals. He traced the report back to the first hare. It had heard the sound under a palm leaf. Leaving the herd to wait, the lion carried the hare back to the tree. Still afraid to go near, the hare pointed from a distance. In the first verse, it speaks to the lion.'));
  add(t('คำของกระต่าย · ฉบับหลวง ข้อ ๕๘๖','The hare’s words · Verse 1'),'scenes/hare-3.webp',verses[0]);
  add(tale,'scenes/hare-3.webp',t(
    'ราชสีห์เดินเข้าไปที่ใต้ต้นมะตูม เห็นที่ที่กระต่ายเคยนอน และเห็นลูกมะตูมสุกตกอยู่บนใบตาล แผ่นดินตรงนั้นยังอยู่ดี ราชสีห์จึงพากระต่ายกลับไปบอกฝูงสัตว์ว่าเสียงดังมาจากอะไร พวกสัตว์คลายกลัวแล้วแยกย้ายกันไป ต่อไปเป็นพระคาถาสามข้อท้ายจากพระไตรปิฎกฉบับหลวง',
    'The lion went under the tree. He saw the place where the hare had lain and the ripe fruit on the palm leaf. The ground was intact. He took the hare back and told the waiting animals what he had found. Reassured, they dispersed. Here are the final three verses in the published English translation.'));
  for(const verse of verses.slice(1))add(teaching,'bodhi.webp',verse);
  return {output:slides,info,pics:[...new Set(slides.map(s=>s.pic))]};
}
async function bundledContent(c){
  if(c.id==='ja-322')return hareReading();
  if(c.id==='ja-002'){
    const [info,rows]=await Promise.all([loadScript(c.id,'SajjaArticle'),loadScript('water-'+lang,'SajjaWaterReading')]);
    const output=[];
    for(const row of rows)for(const text of (row.text.length<=850?[row.text]:splitText(row.text)))output.push({...row,text});
    return {info,output,pics:[...new Set(output.map(row=>row.pic))]};
  }
  const output=[];const add=(text,label)=>{for(const part of splitText(text))output.push({text:part,label});};
  const intro=SajjaIntroductions[c.id];if(intro)add(intro[lang],t('เรื่องจริงก่อนฟัง','From history'));
  const expanded=SajjaListening[c.id]&&SajjaListening[c.id][lang];
  let info=null;
  if(c.s){if(expanded&&expanded.length){for(const line of expanded)add(line,c.ref);}else{for(const line of c.s[lang].lines)add(line,c.s[lang].theme);}}
  else {
    const articles=await Promise.all(c.parts.map(id=>loadScript(id,'SajjaArticle')));
    info=articles[0];
    if(expanded&&expanded.length){for(const [i,line] of expanded.entries())add(line,i===0?t('เหตุที่ทรงเล่า','Setting'):i===expanded.length-1?t('ชวนพิจารณา','Reflection'):t('นิทาน','Story'));}
    if(lang==='en'){
      for(const a of articles){
        const marker=/^Keywords?:[^\n]*\n\n/m.exec(a.body);
        const body=marker?a.body.slice(marker.index+marker[0].length):a.body;
        add(body||a.body,t('ต้นเรื่อง','Source narrative'));add(a.verses,t('คาถา','Verses'));
      }
    }else{if(info.thaiPassage)add(info.thaiPassage,c.locator+' · ฉบับหลวง');else add(c.lesson,t(c.kind==='dhp'?'ข้อคิดจากคาถา':'หัวข้อกำกับเรื่อง','Teaching'));}
  }

  const pics=images(c);
  output.forEach((s,i)=>{s.pic=pics[Math.min(pics.length-1,Math.floor(i*pics.length/output.length))];});
  return {output,info,pics};
}
async function content(c){
  const base=await bundledContent(c);
  if(!native||!native.contentPatch)return base;
  try{
    const raw=native.contentPatch(c.id,lang);
    if(!raw)return base;
    const patch=JSON.parse(raw);
    let rows;
    if(Array.isArray(patch.slides)){
      rows=patch.slides.map(s=>Object.assign({},Number.isInteger(s.base)?base.output[s.base]:null,s));
    }else{
      rows=base.output.map(s=>({...s}));
      for(const [key,fields] of Object.entries(patch.overrides)){
        if(!rows[key]||!/^\d+$/.test(key))return base;
        Object.assign(rows[key],fields);
      }
    }
    if(!rows.length)return base;
    const output=[],pictures=new Map();
    for(const row of rows){
      let pic=row.pic;
      if(typeof pic!=='string'||typeof row.text!=='string'||!row.text.trim()||typeof row.label!=='string')return base;
      if(/^patch:[0-9a-f]{64}$/.test(pic)){
        if(!pictures.has(pic)){
          const data=native.patchImage(pic.slice(6));
          if(!data)return base;
          pictures.set(pic,'data:image/webp;base64,'+data);
        }
        pic=pictures.get(pic);
      }else if(!Object.prototype.hasOwnProperty.call(SajjaArt.sizes,pic))return base;
      const chunks=row.text.length<=850?[row.text]:splitText(row.text);
      for(const text of chunks)output.push({text,label:row.label,pic,caption:row.caption});
    }
    return {output,info:base.info,pics:[...new Set(output.map(s=>s.pic))]};
  }catch(_){return base;}
}
function stop(){playing=false;activeSpeech=0;if(native)native.stop();el('play').textContent=t('▶ ฟัง','▶ Play');}
function positionKey(c){return 'position.'+c.id+'.'+lang+(c.id==='ja-322'?'.2':'');}
function draw(){
  if(!current||!slides.length)return;
  const s=slides[index],pic=credits.get(s.pic);
  el('picture').src=s.pic;el('picture').alt=pic?pic.title:s.label;
  el('caption').textContent=pic?t('ภาพศิลปกรรมประกอบ · ','Illustrative artwork · ')+pic.title+' · '+pic.artist:(s.pic==='bodhi.webp'?t('ภาพประกอบ · ต้นโพธิ์','Illustration · Bodhi tree'):t('ภาพประกอบเรื่อง · ','Story illustration · ')+title(current));
  if(s.caption)el('caption').textContent=s.caption;
  el('passage').textContent=s.text;el('counter').textContent=(index+1)+' / '+slides.length;
  el('prev').disabled=index===0;el('next').disabled=index===slides.length-1;
  el('play').textContent=playing?t('Ⅱ พัก','Ⅱ Pause'):t('▶ ฟัง','▶ Play');
  save(positionKey(current),String(index));
}
function speak(){
  if(!current)return;
  activeSpeech=++serial;playing=true;el('message').textContent='';draw();
  if(!native||!native.speak(lang,slides[index].text,speed,activeSpeech)){
    stop();el('message').textContent=t('เลือกหรือติดตั้งเสียงไทยออฟไลน์ที่ปุ่ม ภาษา / เสียง','Choose or install an English offline voice under Language / voice.');
  }
}
window.sajjaVoiceEvent=(id,ok)=>{
  if(!playing||id!==activeSpeech)return;
  if(!ok||index+1===slides.length){stop();if(!ok)el('message').textContent=t('เสียงหยุดลง กดฟังเพื่อลองอีกครั้ง','Voice stopped. Tap play to retry.');return;}
  index++;speak();
};
function shift(n){const resume=playing;stop();index=Math.max(0,Math.min(slides.length-1,index+n));draw();if(resume)speak();}
function chooseStory(c){
  if(unlocked(c)){prepare(c,false);return;}
  dialog('offer',title(c));
  el('dlgBody').append(elNew('p',t('ดูโฆษณาหนึ่งครั้งเพื่อปลดล็อกเรื่องนี้ทั้งภาษาไทยและอังกฤษ ฟังซ้ำบนเครื่องนี้ได้','Watch one ad to unlock both languages and replay on this device.')));
  if(!c.s)el('dlgBody').append(elNew('p',t('ภาษาไทยมีข้อคิดหรือคาถาที่คัดจากฉบับหลวง ภาษาอังกฤษมีต้นเรื่องและคาถา','Thai includes a teaching or canonical passage. English includes the full source and verses.')));
  if(c.lesson)el('dlgBody').append(elNew('p',c.lesson));
  el('dlgActions').append(button(t('ไว้ทีหลัง','Later'),dismiss),button(t('ดูโฆษณาเพื่อปลดล็อก','Watch to unlock'),()=>prepare(c,true),'primary'));
}
function report(q){
  if(queue!==q)return;
  el('dlgStatus').textContent=t('เตรียมภาพในเครื่อง ','Preparing local pictures ')+q.percent+'%'+(!q.closed?t(' · รอโฆษณา',' · Waiting for ad'):'');
  if(q.ready&&q.closed&&unlocked(q.c))enter(q);
}
async function prepare(c,ad,position){
  stop();const q={c,closed:!ad,ready:false,percent:0,position};queue=q;
  dialog('loading',ad?t('ปลดล็อกเรื่อง','Unlock story'):title(c));report(q);
  if(ad){
    if(!native){adFailure(q);return;}
    native.requestReward(c.id);
  }
  try{
    const data=await content(c);if(q!==queue)return;
    const bytes=p=>SajjaArt.sizes[p]||1,total=data.pics.reduce((a,p)=>a+bytes(p),0);let done=0;
    await Promise.all(data.pics.map(src=>new Promise((yes,no)=>{const im=new Image();im.onload=()=>{done+=bytes(src);q.percent=Math.floor(done*100/total);report(q);yes();};im.onerror=no;im.src=src;})));
    Object.assign(q,{ready:true,data});report(q);
  }catch(_){if(queue!==q)return;queue=null;dialog('error',t('เปิดข้อมูลเรื่องนี้ไม่ได้','Could not open this story'));el('dlgActions').append(button(t('กลับ','Back'),dismiss));}
}
function adFailure(q){
  if(queue!==q)return;queue=null;
  dialog('error',t('ยังไม่ได้ปลดล็อก','Story still locked'));
  el('dlgBody').append(elNew('p',t('ต้องเชื่อมต่ออินเทอร์เน็ตและดูโฆษณาจนครบเพื่อรับสิทธิ์','Connect to the internet and complete the ad to unlock.')));
  el('dlgActions').append(button(t('กลับ','Back'),dismiss),button(t('ลองอีกครั้ง','Retry'),()=>prepare(q.c,true),'primary'));
}
window.sajjaReward=(id,state)=>{
  const q=queue;if(!q||q.c.id!==id)return;
  if(state==='unavailable'){adFailure(q);return;}
  if(state==='closed'){q.closed=true;if(!unlocked(q.c)){adFailure(q);return;}}report(q);
};
function enter(q){
  queue=null;dismiss();current=q.c;slides=q.data.output;
  index=Math.min(slides.length-1,Math.max(0,Number(q.position==null?pref(positionKey(current)):q.position)||0));
  save('recent',current.id);show('reader');el('ref').textContent=reference(current);el('title').textContent=title(current);
  el('subtitle').textContent=chapter(current)+(lang==='th'&&!current.s&&!free.includes(current.id)?' · ข้อคิดหรือคาถาภาษาไทย':'');
  el('message').textContent='';const tabs=el('tabs');tabs.replaceChildren();
  const labels=new Set();slides.forEach((s,i)=>{if(labels.has(s.label))return;labels.add(s.label);tabs.append(button(s.label,()=>{stop();index=i;draw();}));});
  const src=el('source');src.replaceChildren();
  if(SajjaIntroductions[current.id])src.append(button(t('ที่มาเรื่องเกริ่น','Historical source'),()=>openLink(SajjaIntroductions[current.id].url),'light'));
  if(current.id==='ja-322')src.append(button(t('ฉบับหลวง · ข้อ ๕๘๖–๕๘๙','Royal Thai edition · 586–589'),()=>openLink('https://84000.org/tipitaka/read/v.php?A=2914&B=27&Z=2927'),'light'),button(t('อรรถกถาเรื่องนี้','Thai commentary'),()=>openLink('https://84000.org/tipitaka/attha/attha.php?b=27&i=586'),'light'));
  if(current.id==='ja-002')src.append(button(t('ฉบับหลวง · เล่ม ๒๗ ข้อ ๒','Royal Thai edition · 27.2'),()=>openLink('https://84000.org/tipitaka/read/byitem.php?book=27&item=2&items=1'),'light'),button(t('อ่านอรรถกถาไทย','Read the Thai commentary'),()=>openLink('https://84000.org/tipitaka/attha/attha.php?b=27&i=2'),'light'));
  if(current.id==='mirror')src.append(button('Bhikkhu Sujato · CC0',()=>openLink('https://suttacentral.net/mn61/en/sujato'),'light'));
  if(current.s){src.append(button(current.ref,()=>openLink(current.s.url),'light'));}
  if(q.data.info){const a=q.data.info;src.append(button(t('ต้นฉบับไทย','Thai reference'),()=>openLink(a.thaiSource),'light'),button(t('ต้นฉบับอังกฤษ','English reference'),()=>openLink(a.source),'light'),button(t('พระบาลี','Pāli text'),()=>paliPage(a.pali),'light'));}
  el('caption').onclick=()=>{const p=credits.get(slides[index].pic);if(p)openLink(p.source);};
  if(q.data.info)src.append(elNew('p','English texts · E. W. Burlingame / The Jātaka translators, edited by Ānandajoti Bhikkhu · CC BY-SA 3.0'),button('CC BY-SA 3.0',()=>openLink('https://creativecommons.org/licenses/by-sa/3.0/'),'light'));
  src.append(button(t('ที่มาของภาพ','Image credits'),()=>openExtra('art'),'light'));
  draw();speak();
}
async function paliPage(i){
  const canon=await loadScript('canon-index','SajjaCanon');const doc=await loadScript('p-'+Math.floor(i/80),'SajjaPages');
  dialog('text',canon[i][1]);el('dlgBody').append(elNew('p',doc[i],'pali'));el('dlgActions').append(button(t('ปิด','Close'),dismiss));
}
let canon=[],extraReturn='shelf';
async function openExtra(type){
  if(page!=='extra')extraReturn=page;
  stop();extraType=type;extraLimit=32;show('extra');el('extraFilters').replaceChildren();el('extraQuery').value='';
  el('extraQuery').placeholder=t('ค้นหา','Search');el('extraQuery').setAttribute('aria-label',el('extraQuery').placeholder);
  el('extraTitle').textContent=type==='art'?t('ภาพประกอบและเครดิต','Artwork and credits'):t('คลังพระบาลี','Pāli library');
  if(type==='canon'&&!canon.length)canon=await loadScript('canon-index','SajjaCanon');renderExtra();
}
function renderExtra(){
  const root=el('extraList');root.replaceChildren();const query=normalize(el('extraQuery').value);
  if(extraType==='art'){
    root.append(elNew('p',t('ย่อและแปลงภาพเป็น WebP ภาพแต่ละภาพใช้สัญญาอนุญาตตามที่ระบุ','Images resized and converted to WebP. Each adaptation retains the license shown.')));
    const found=art.filter(p=>normalize(p.title+' '+p.artist).includes(query));
    for(const p of found.slice(0,extraLimit)){const div=elNew('div',null,'credit'),img=elNew('img');img.loading='lazy';img.src=artPath(p);img.alt=p.title;
      div.append(img,elNew('strong',p.title),elNew('div',p.artist),p.licenseUrl?button(p.license,()=>openLink(p.licenseUrl),'light'):elNew('span',p.license),button(t('ต้นทาง','Source'),()=>openLink(p.source),'light'));root.append(div);}
    el('extraMore').hidden=found.length<=extraLimit;
  }else{
    let count=0;canon.forEach((r,i)=>{if(!normalize(r.join(' ')).includes(query))return;
      if(++count<=extraLimit)root.append(button(r[1]+' · '+r[0],()=>paliPage(i),'row'));});el('extraMore').hidden=count<=extraLimit;
  }
}
el('brand').onclick=reset;el('settings').onclick=chooseVoices;
el('query').oninput=()=>{limit=32;shelf();};el('more').onclick=()=>{limit+=32;shelf();};
el('extraQuery').oninput=()=>{extraLimit=32;renderExtra();};el('extraMore').onclick=()=>{extraLimit+=32;renderExtra();};
window.sajjaBack=()=>{
  if(modal){if(modal==='loading'||(modal==='voices'&&!pref('language')))return true;dismiss();return true;}
  if(page==='extra'){show(extraReturn);return true;}
  if(page==='reader'){stop();shelf();return true;}
  if(book){book=0;shelf();return true;}
  if(kind||filter||el('query').value){reset();return true;}
  return false;
};
el('extraBack').onclick=el('back').onclick=window.sajjaBack;el('prev').onclick=()=>shift(-1);el('next').onclick=()=>shift(1);
el('play').onclick=()=>playing?stop():speak();el('speed').onclick=()=>{const rates=[0.8,1,1.2,1.5];speed=rates[(rates.indexOf(speed)+1)%rates.length];save('rate',speed);el('speed').textContent=speed+'×';if(playing)speak();};
window.sajjaPause=()=>{if(playing)stop();};
labels();shelf();if(!pref('language'))chooseVoices();
