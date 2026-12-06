/* E5.2A.1 — deterministic transcript normalization. No API calls. */
(function(g){'use strict';
const clock=/^(?:(\d+):)?(\d{1,3}):(\d{2})(?:[.,](\d{1,3}))?/;
const duration=/^(?:(\d+)\s*(?:小時|小时|時|时|hours?\b|hrs?\b)\s*)?(?:(\d+)\s*(?:分鐘|分钟|分|min(?:ute)?s?\b)\s*)?(?:(\d+)\s*(?:秒(?:鐘|钟)?|sec(?:ond)?s?\b))?/i;
function readClock(s){const m=s.match(clock);if(!m)return null;const h=Number(m[1]||0),min=Number(m[2]),sec=Number(m[3]);if(sec>=60||(m[1]&&min>=60))throw Error('時間戳不合法：'+m[0]);return {t:h*3600+min*60+sec+Number('0.'+(m[4]||'0')),rest:s.slice(m[0].length),label:m[0]};}
const ui=/^(?:transcript|show transcript|search transcript|轉錄稿|顯示轉錄稿|搜尋轉錄稿|文字記錄|搜索文字记录|转录稿|显示转录稿|搜尋字幕|與影片時間同步|与视频时间同步|sync to video|chapters|章節|章节)$/i;
const chapter=/^(?:chapter\s+\d+\s*[:：.\-]|第\s*[\d一二三四五六七八九十]+\s*[章節节]\s*[:：.\-]|(?:章節|章节|chapter)\s*[:：])\s*\S/i;
const event=/^\[(?:[♪♫♬\s]+|music(?: fades? (?:in|out))?|instrumental|applause|laughter|silence|cheering|音樂|音乐|掌聲|掌声|笑聲|笑声)\]$/i;
const inlineEvent=/\[(?:[♪♫♬\s]+|music(?: fades? (?:in|out))?|instrumental|applause|laughter|silence|cheering|音樂|音乐|掌聲|掌声|笑聲|笑声)\]/gi;
function parse(source){if(typeof source!=='string'||!source.trim())throw Error('請提供英文轉錄稿');const lines=source.replace(/^\uFEFF/,'').split(/\r\n|\n|\r/),cues=[],metadata=[],warnings=[];let current=null,dual=0,duplicates=0,marks=0;const note=(kind,text,line)=>metadata.push({kind,text,line});
function flush(){if(!current)return;current.text=current.parts.join(' ').trim();delete current.parts;if(!current.text)throw Error('時間戳 '+current.label+' 沒有字幕文字（第 '+current.line+' 行）');const last=cues.at(-1);if(last&&current.start===last.start){if(current.text===last.text&&current.explicitEnd===last.explicitEnd){duplicates++;note('duplicate',current.text,current.line);current=null;return;}throw Error('相同時間戳有不同字幕：'+current.label+'，請確認來源');}if(last&&current.start<last.start)throw Error('時間戳未依序排列：'+current.label);cues.push(current);current=null;}
for(let i=0;i<lines.length;i++){const s=lines[i].trim(),line=i+1;if(!s)continue;
 if(/^WEBVTT(?:\s|$)/.test(s)||(/^\d+$/.test(s)&&/-->/.test(lines[i+1]||''))){note('format',s,line);continue;}
 if(/^NOTE(?:\s|$)/.test(s)&&!current){note('metadata',s,line);continue;}
 if(ui.test(s)){note('interface',s,line);continue;}
 if(chapter.test(s)){note('chapter',s,line);continue;}
 const first=readClock(s);if(first){flush();let rest=first.rest,explicitEnd=null;
 if(/^\s*-->/.test(rest)){const end=readClock(rest.replace(/^\s*-->\s*/,''));if(!end||end.t<=first.t)throw Error('字幕起訖時間不合法：'+s);explicitEnd=end.t; if(end.rest.trim()&&!/^(?:(?:line|position|size|align|vertical|region):\S+\s*)+$/.test(end.rest.trim()))throw Error('未支援的字幕時間設定：'+end.rest);rest='';}
 else {const d=rest.trimStart().match(duration);if(d&&d[0].trim()&&[d[1],d[2],d[3]].some(v=>v!==undefined)){const t=Number(d[1]||0)*3600+Number(d[2]||0)*60+Number(d[3]||0);if(t!==first.t)throw Error('雙重時間戳不一致：'+first.label+' / '+d[0].trim());dual++;rest=rest.trimStart().slice(d[0].length);}else if(/^\d/.test(rest))throw Error('時間戳後缺少分隔或有效雙重時間：'+s);}
 current={start:first.t,explicitEnd,label:first.label,line,parts:rest.trim()?[rest.trim()]:[]};continue;}
 if(current){current.parts.push(s);}else{note('preamble',s,line);warnings.push('第 '+line+' 行時間戳前文字已隔離，請確認不是遺漏對話：'+s);}
}flush();if(!cues.length)throw Error('找不到有效時間戳');if(cues.length>5000)throw Error('原始字幕超過 5000 段');const raw=[],events=[],audit=[];
for(let i=0;i<cues.length;i++){const c=cues[i],next=cues[i+1],end=c.explicitEnd??next?.start??null;if(next&&end!==null&&end>next.start+1e-7)throw Error('字幕時間重疊：'+c.label+'，暫不自動刪除或裁切原文');const removed=[];let en=c.text.replace(/(?:^|\s)(?:與影片時間同步|与视频时间同步|Sync to video)\s*$/i,m=>{note('interface',m.trim(),c.line);return ' ';}).replace(inlineEvent,m=>{removed.push(m);return ' ';}).replace(/[♪♫♬]/g,m=>{marks++;return ' ';}).replace(/\s+/g,' ').trim();if(removed.length)events.push({start:c.start,end,labels:removed,line:c.line});if(!en&&!removed.length&&/[♪♫♬]/.test(c.text))events.push({start:c.start,end,labels:[c.text],line:c.line});if(!en&&!removed.length&&!/[♪♫♬]/.test(c.text))throw Error('字幕清理後無文字：'+c.label);if(en){raw.push({id:raw.length+1,start:c.start,end,en});}audit.push({line:c.line,start:c.start,end,original:c.text,cleaned:en,rawId:en?raw.length:null});}
if(!raw.length)throw Error('沒有可供學習的語音／歌詞字幕');return {raw,events,metadata,warnings,audit,stats:{inputCues:cues.length,learningCues:raw.length,dualTimestamps:dual,duplicates,musicMarks:marks,eventCues:events.length,isolatedLines:metadata.length}};}
g.Transcript=Object.freeze({parse});if(typeof module!=='undefined'&&module.exports)module.exports=g.Transcript;
})(typeof window==='undefined'?globalThis:window);
