const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../app/src/main/assets');
const stories = require(path.join(root,'stories.js'));
const {trainFinder,passagePlan} = require(path.join(root,'catalog.js'));
for(const lang of ['en','th']){
  const find = trainFinder(stories,lang);
  const examples=lang==='en'?['telling a lie','worry and pain','I feel exhausted']:['อยากพูดความจริง','เสียใจคิดซ้ำ','รู้สึกเหนื่อยหมดไฟ'];
  for(const [i,story] of stories.entries()){
    assert.equal(find(examples[i])[0].story.id,story.id);
    assert.equal(story.th.lines.length,story.en.lines.length);
    const all=passagePlan(story,lang,false),brief=passagePlan(story,lang,true);
    assert.ok(brief.length<all.length && brief.every((v,i)=>all.includes(v)&&(!i||v>brief[i-1])));
    for(const segment of all){
      const clip=fs.readFileSync(path.join(root,'audio',story.id+'-'+lang+'-'+segment+'.m4a'));
      assert.equal(clip.subarray(4,8).toString(),'ftyp');
      assert.ok(clip.length>6000);
    }
  }
  assert.deepEqual(find('zzqxxv'),[]);
}
console.log('Bilingual retrieval, plans and all 24 packaged clips passed.');
