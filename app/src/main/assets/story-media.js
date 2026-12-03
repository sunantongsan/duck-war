'use strict';
const StoryMedia=(()=>{
 const waiting=new Map(), inflight=new Map();let seq=0;
 function request(key,data){
   if(!window.SajjaDevice || typeof SajjaDevice.getMedia!=='function')return Promise.reject(new Error('Android media unavailable'));
   const token=key+(data?'#read':'#save');
   if(inflight.has(token))return inflight.get(token);
   if(!data && SajjaDevice.hasMedia(key))return Promise.resolve(true);
   const promise=new Promise((resolve,reject)=>{
     const id=++seq;waiting.set(id,{resolve,reject});SajjaDevice.getMedia(key,id,data);
   }).finally(()=>inflight.delete(token));
   inflight.set(token,promise);return promise;
 }
 window.sajjaMediaDone=(id,value)=>{
   const pending=waiting.get(id);if(!pending)return;waiting.delete(id);
   if(value)pending.resolve(value);else pending.reject(new Error('Media unavailable'));
 };
 function keys(id,language,i){
   const dir='v1/'+id+'/';return [dir+i+'.webp',dir+id+'-'+language+'-'+i+'.m4a'];
 }
 function all(id,language,count){const list=[];for(let i=0;i<count;i++)list.push(...keys(id,language,i));return list;}
 function available(keys){return !!window.SajjaDevice && typeof SajjaDevice.hasMedia==='function' && keys.every(k=>SajjaDevice.hasMedia(k));}
 return {keys,all,available,request};
})();
