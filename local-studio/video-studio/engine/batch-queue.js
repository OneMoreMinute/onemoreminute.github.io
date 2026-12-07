/* V1.6 R1: local durable AI-task queue. No automatic uploads or publication. */
(function(root){'use strict';
const node=typeof module==='object'&&module.exports,V=node?require('../contract.js'):root.UVT,P=node?require('./packaging.js'):root.UVTPackaging;
const MAX_TASKS=20,DB='omm-uvt-batch-v1',STORE='tasks';
function record(key,request,files,logo,createdAt=new Date().toISOString()){
 if(typeof key!=='string'||!key||key.length>250)throw Error('選題識別無效');
 const errors=V.validateRequest(request);if(errors.length)throw Error(errors.join('\n'));
 if(!Array.isArray(files)||files.length!==request.assets.length||files.some((f,i)=>!f||typeof f.arrayBuffer!=='function'||f.name!==request.assets[i].filename))throw Error('任務素材不一致');
 if(files.reduce((s,f)=>s+f.size,logo?.size||0)>P.MAX_BYTES-131072)throw Error('單筆素材超過任務容量限制');
 return {key,request:structuredClone(request),files:[...files],logo:logo||null,createdAt,exportedAt:null};
}
function checkAdd(items,item){if(items.length>=MAX_TASKS)throw Error('佇列上限 '+MAX_TASKS+' 筆，請先移除已匯出的任務');if(items.some(x=>x.key===item.key||x.request.requestId===item.request.requestId))throw Error('此選題或任務已在佇列');}
async function individual(item,adapter,prefix){record(item.key,item.request,item.files,item.logo,item.createdAt);return {name:P.packageFilename(prefix,item.request),data:await adapter.zip(adapter.requestEntries(item.request,item.files,item.logo))};}
async function bundle(items,adapter,prefix){if(!items.length||items.length>MAX_TASKS)throw Error('請選擇 1–'+MAX_TASKS+' 筆任務');const ids=new Set();let size=0;const entries=[],index=[];for(const item of items){if(ids.has(item.request.requestId))throw Error('重複 Request ID');ids.add(item.request.requestId);const e=await individual(item,adapter,prefix);size+=e.data.size;if(size>P.MAX_BYTES-131072)throw Error('批次包超過 100 MiB，請分批匯出');entries.push(e);index.push({requestId:item.request.requestId,topic:item.request.topic,package:e.name,expectedResult:e.name.replace(/\.zip$/,'_video_plan.json')});}return P.zip([{name:'batch_manifest.json',data:JSON.stringify({schema:'uvt-batch-v1',tasks:index},null,2)},{name:'請先讀我.txt',data:'逐一讀取各任務 ZIP 的 request.json 與其素材。每筆獨立生成 video_plan.json，使用 batch_manifest.json 的 expectedResult 命名。不得混用 Request ID 或素材。R2 可批次匯入 JSON 或 JSON ZIP。'},...entries]);}
function open(factory=root.indexedDB){return new Promise((resolve,reject)=>{if(!factory){reject(Error('瀏覽器不支援本機任務儲存 IndexedDB'));return;}const r=factory.open(DB,1);r.onupgradeneeded=()=>{r.result.createObjectStore(STORE,{keyPath:'key'});};r.onerror=()=>reject(r.error||Error('無法開啟佇列'));r.onblocked=()=>reject(Error('佇列資料庫被其他頁面鎖定'));r.onsuccess=()=>resolve(r.result);});}
function transaction(db,mode,fn){return new Promise((resolve,reject)=>{const t=db.transaction(STORE,mode),s=t.objectStore(STORE);let result,reason;t.oncomplete=()=>resolve(result);t.onabort=t.onerror=()=>reject(reason||t.error||Error('佇列交易失敗'));try{fn(s,x=>{result=x;},e=>{reason=e;t.abort();});}catch(e){reason=e;t.abort();}});}
function all(db){return transaction(db,'readonly',(s,done)=>{const r=s.getAll();r.onsuccess=()=>done(r.result.sort((a,b)=>a.createdAt.localeCompare(b.createdAt)));});}
function add(db,item){return transaction(db,'readwrite',(s,done,fail)=>{const r=s.getAll();r.onsuccess=()=>{try{checkAdd(r.result,item);s.add(item);done(item);}catch(e){fail(e);}};});}
function remove(db,key){return transaction(db,'readwrite',s=>s.delete(key));}
function exported(db,items){return transaction(db,'readwrite',(s,done,fail)=>{for(const item of items){const r=s.get(item.key);r.onsuccess=()=>{if(!r.result||r.result.request.requestId!==item.request.requestId){fail(Error('任務已變更，請重新整理佇列'));return;}s.put({...r.result,exportedAt:new Date().toISOString()});};}});}
function update(db,item,changes){return transaction(db,'readwrite',(s,done,fail)=>{const r=s.get(item.key);r.onsuccess=()=>{const old=r.result;if(!old||old.request.requestId!==item.request.requestId||(old.revision||0)!==(item.revision||0)){fail(Error('任務已變更，請重新整理佇列'));return;}const next={...old,...changes,key:old.key,revision:(old.revision||0)+1};s.put(next);done(next);};});}
const api={update,MAX_TASKS,record,checkAdd,individual,bundle,open,all,add,remove,exported};if(node)module.exports=api;else root.UVTBatch=api;
})(globalThis);
