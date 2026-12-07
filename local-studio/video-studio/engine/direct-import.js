/* Standalone plan import: recover identity, never invent source media. */
(function(root){'use strict';
const V=typeof module==='object'&&module.exports?require('../contract.js'):UVT;
const imageTypes={png:'image/png',jpg:'image/jpeg',jpeg:'image/jpeg',webp:'image/webp'};
function prepare(p,adapter){
 const errors=V.validatePlanStructure(p);if(errors.length)throw Error(errors.join('\n'));
 const urls=[...new Set(p.description.match(/https:\/\/onemoreminute\.github\.io\/english\/player\.html\?course=[a-z0-9][a-z0-9_-]{0,63}(?![a-z0-9_-])/g)||[])];
 if(urls.length!==1)throw Error('JSON 說明須包含唯一的完整互動教材網址。');
 const topic=p.scenes[0].lines.find(l=>l.role==='highlight')?.text||p.scenes[0].lines[0].text;
 const assetIds=[...new Set(p.scenes.map(s=>s.visualAssetId).filter(id=>id!==null))];
 const request={schema:'uvt-request-v1',requestId:p.requestId,templateId:p.templateId,series:p.series,durationFrames:p.durationFrames,topic,episode:p.episode,sourceText:'由既有 video_plan.json 恢復；原教材文字及未引用素材未隨 JSON 提供，未重建原始 AI 任務。',sourceReference:urls[0],assets:assetIds.map(id=>({id,kind:'image',filename:id+'.png',rights:'公開利用權待人工確認'}))};
 const e=adapter.validateDaily(request,p);if(e.length)throw Error(e.join('\n'));
 return {request,files:assetIds.map(()=>null)};
}
function missing(request,files){return request.assets.filter((a,i)=>!files[i]||files[i].name!==a.filename).map(a=>a.id);}
function bind(request,files,id,file){const i=request.assets.findIndex(a=>a.id===id);if(i<0)throw Error('未知素材 ID');const ext=file?.name?.split('.').pop().toLowerCase();if(!imageTypes[ext]||!file.size||file.size>100*1024*1024-131072||file.type&&file.type!==imageTypes[ext])throw Error('請選擇有效 PNG、JPG 或 WEBP 圖片。');const next=files.slice();next[i]=file;if(next.reduce((n,f)=>n+(f?.size||0),0)>100*1024*1024-131072)throw Error('素材總大小超限');const r={...request,assets:request.assets.map((a,j)=>j===i?{...a,filename:file.name}:a)};const e=V.validateRequest(r);if(e.length)throw Error(e.join('\n'));return {request:r,files:next};}
function preview(scene,request,files){if(!scene.visualAssetId||!missing(request,files).includes(scene.visualAssetId))return scene;const s={...scene,visualAssetId:null};delete s.focusRect;delete s.focusContext;return s;}
const api={prepare,missing,bind,preview};if(typeof module==='object'&&module.exports)module.exports=api;else root.UVTDirectImport=api;
})(globalThis);
