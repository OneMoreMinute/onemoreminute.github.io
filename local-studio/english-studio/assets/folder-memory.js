/* Local directory handle persistence; permissions always checked by browser. */
(function(g){'use strict';
const dbName='omm-local-studio',store='settings',key='courses-directory';
function open(){return new Promise((resolve,reject)=>{const r=g.indexedDB.open(dbName,1);r.onupgradeneeded=()=>{if(!r.result.objectStoreNames.contains(store))r.result.createObjectStore(store)};r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error);r.onblocked=()=>reject(Error('資料夾記憶資料庫被其他頁面占用'))})}
async function use(mode,action){const db=await open();try{return await new Promise((resolve,reject)=>{const tx=db.transaction(store,mode),r=action(tx.objectStore(store));tx.oncomplete=()=>resolve(r.result);tx.onerror=tx.onabort=()=>reject(tx.error||r.error||Error('資料夾記憶失敗'))})}finally{db.close()}}
const load=()=>use('readonly',s=>s.get(key));const save=h=>use('readwrite',s=>s.put(h,key));const clear=()=>use('readwrite',s=>s.delete(key));
async function permission(h){return h&&typeof h.queryPermission==='function'?h.queryPermission({mode:'readwrite'}):'denied'}
async function restore(h,connect){if(!h||await permission(h)!=='granted')return false;await connect(h);return true}
g.FolderMemory=Object.freeze({load,save,clear,permission,restore});if(typeof module!=='undefined'&&module.exports)module.exports=g.FolderMemory;
})(typeof window==='undefined'?globalThis:window);
