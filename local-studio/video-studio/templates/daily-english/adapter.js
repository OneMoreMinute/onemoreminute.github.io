/* Daily English template adapter, unchanged UVT v1 wire contract. */
(function(root){'use strict';
const node=typeof module==='object'&&module.exports;
const V=node?require('../../contract.js'):UVT;
const P=node?require('../../engine/packaging.js'):UVTPackaging;
function create(config,prompt){
const KINDS=config.sceneKinds,BOUNDS=config.frameBounds;
function makeRequest({topic,type='auto',context='',reference='',episode,requestId,assets=[]}){
 topic=topic.trim();if(!topic)throw Error('請輸入今天的單字、片語或句子。');
 if(!['auto','word','phrase','sentence'].includes(type))throw Error('未知教材類型');
 const labels={auto:'由 AI 判斷',word:'單字',phrase:'片語',sentence:'句子'};
 const r={schema:'uvt-request-v1',requestId,templateId:config.contractTemplateId,series:config.series,durationFrames:config.durationFrames,topic,episode,sourceText:`學習類型：${labels[type]}\n今日學習重點：${topic}${context.trim()?'\n補充素材與構想：\n'+context.trim():''}`,sourceReference:reference.trim(),assets};
 const errors=V.validateRequest(r);if(errors.length)throw Error(errors.join('\n'));return r;
}
function makeTask(r){const t=V.createTask(r);t.instruction+='\n'+prompt.trim()+'\n固定分鏡（30 FPS）：'+KINDS.map((k,i)=>k+' '+BOUNDS[i]+'–'+BOUNDS[i+1]).join('；')+'。整數影格邊界固定為 '+BOUNDS.join(',')+'。';t.productionTemplate={id:config.id,version:config.version,sceneKinds:KINDS,frameBounds:BOUNDS,previewBrand:config.previewBrand};return t;}
function validateDaily(r,p){const e=V.validatePlan(r,p);if(e.length)return e;if(p.scenes.length!==KINDS.length)return ['每日英文必須為六個分鏡。'];p.scenes.forEach((s,i)=>{if(s.kind!==KINDS[i]||s.startFrame!==BOUNDS[i]||s.endFrame!==BOUNDS[i+1])e.push('分鏡 '+(i+1)+' 不符合固定類型／時間。');if(s.kind==='quiz'&&s.lines.filter(l=>l.role==='option').length!==2)e.push('測驗須有兩個選項。');if(s.kind==='quiz'&&s.lines.some(l=>l.role==='answer'))e.push('測驗不得提前顯示答案。');if(s.kind==='answer'){const opts=p.scenes[i-1].lines.filter(l=>l.role==='option').map(l=>l.text);if(new Set(opts).size!==2||s.lines.filter(l=>l.role==='answer').length!==1||s.lines.filter(l=>l.role==='answer'&&opts.includes(l.text)).length!==1)e.push('須有唯一且對應的答案。');}});return e;}
function requestEntries(r,files,logo){return P.requestEntries(makeTask(r),files,logo);}
function resultEntries(r,p,files,logo){const errors=validateDaily(r,p);if(errors.length)throw Error(errors.join('\n'));return P.resultEntries(r,p,files,logo);}
return {makeRequest,makeTask,validateDaily,requestEntries,resultEntries,zip:P.zip,crc32:P.crc32,MAX_BYTES:P.MAX_BYTES};}
if(node){const cfg=require('./template.json');const prompt=require('node:fs').readFileSync(require('node:path').join(__dirname,'prompt.txt'),'utf8');module.exports={...create(cfg,prompt),create};}else root.DailyEnglishAdapter={create};
})(globalThis);
