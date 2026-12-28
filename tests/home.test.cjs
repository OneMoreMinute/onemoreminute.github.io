const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=path.resolve(__dirname,'..'),catalog=JSON.parse(fs.readFileSync(path.join(root,'english/courses/catalog.json'),'utf8'));
class E{constructor(tag){this.tagName=tag;this.children=[];this.events={};this.dataset={};this.attrs={};this.value='';this.textContent=''}append(...x){this.children.push(...x)}replaceChildren(...x){this.children=x}addEventListener(k,f){this.events[k]=f}setAttribute(k,v){this.attrs[k]=v}}
const run=async(script, data=catalog)=>{
 const ids=Object.fromEntries(['tiles','search','notice','count'].map(k=>[k,new E(k)]));
 const filters=['all','science','english'].map(v=>{const e=new E('button');e.dataset.filter=v;return e});
 const ctx=vm.createContext({document:{getElementById:k=>ids[k],createElement:k=>new E(k),querySelectorAll:()=>filters},fetch:async()=>({ok:true,json:async()=>data}),URL,console});
 for(const file of ['english/assets/schema.js','assets/course-order.js',script])vm.runInContext(fs.readFileSync(path.join(root,file),'utf8'),ctx);
 await new Promise(r=>setImmediate(r));return{ids,filters,ctx};
};
const hrefs=ids=>ids.tiles.children.filter(x=>x.tagName==='article').map(x=>x.children[1].children[3].href);
(async()=>{
 const expected=[...catalog.courses].reverse().map(c=>'english/player.html?course='+c.id);
 const {ids,filters,ctx}=await run('assets/home.js');
 assert.deepEqual(hrefs(ids),[...expected,'cell/']);
 for(const t of ids.tiles.children.filter(x=>x.tagName==="article"))assert.equal(t.children[1].children[3].attrs["aria-label"],"開始學習："+t.children[1].children[1].textContent);
 filters[1].events.click();assert.deepEqual(hrefs(ids),['cell/']);
 filters[2].events.click();assert.deepEqual(hrefs(ids),expected);
 filters[0].events.click();ids.search.value='Howard Lutnick';ids.search.events.input();
 assert.deepEqual(hrefs(ids),[...catalog.courses].reverse().filter(c=>[c.title,c.subtitle,c.category].join(" ").toLowerCase().includes("howard lutnick")).map(c=>"english/player.html?course="+c.id));
 const data={...catalog,courses:[...catalog.courses,{id:'test-lesson',title:'Test lesson',subtitle:'Test',videoId:'abcdefghijk',category:'生活英文'}]};
 const newHome=await run('assets/home.js',data);
 assert.equal(hrefs(newHome.ids)[0],'english/player.html?course=test-lesson');
 const e=await run('english/assets/catalog.js',data);
 assert.deepEqual(hrefs(e.ids),['player.html?course=test-lesson',...expected.map(x=>x.replace('english/',''))]);
 for(const t of e.ids.tiles.children.filter(x=>x.tagName==="article"))assert.equal(t.children[1].children[3].attrs["aria-label"],"開始學習："+t.children[1].children[1].textContent);
 const sample=[{id:'cell'},{id:'future-science',addedAt:'2026-12-23T09:00:00+08:00'},{id:'fngzqzll9kk'},{id:'other-science',addedAt:'2026-12-15T09:00:00+08:00'}];
 assert.equal(vm.runInContext('OMMOrder.newest('+JSON.stringify(sample)+').map(c=>c.id).join(",")',ctx),'future-science,fngzqzll9kk,other-science,cell');
 assert.equal(sample[0].id,'cell');
 console.log('PASS: actual all courses, science filter, English filter, search, new append, English catalog, mixed-category registeredAt ordering');
})().catch(e=>{console.error(e);process.exitCode=1});
