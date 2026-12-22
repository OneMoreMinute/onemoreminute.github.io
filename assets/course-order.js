/* Course registration order (existing entries use their first site Git commit).
   New courses may specify addedAt (ISO date/time); otherwise append order is used
   and undated new entries precede the dated historical entries. Never mutate a catalog. */
(function(g){'use strict';
 const firstAdded=Object.freeze({
  'cell':'2026-12-06T15:02:20+08:00',
  'jensen-huang':'2026-12-06T15:02:20+08:00',
  'elon-musk-ai-human-control':'2026-12-06T21:57:24+08:00',
  'dqjv5m-tr6s':'2026-12-15T09:13:12+08:00',
  'fc89mxf7dua':'2026-12-21T23:46:19+08:00',
  'fngzqzll9kk':'2026-12-21T23:46:19+08:00'
 });
 function time(c){const explicit=Date.parse(c.addedAt||'');if(Number.isFinite(explicit))return explicit;
  const known=Date.parse(firstAdded[c.id]||'');return Number.isFinite(known)?known:Infinity;}
 function newest(items){return items.map((course,index)=>({course,index,t:time(course)}))
  .sort((a,b)=>a.t===b.t?b.index-a.index:a.t>b.t?-1:1).map(x=>x.course);}
 g.OMMOrder=Object.freeze({newest});
})(typeof window==='undefined'?globalThis:window);
