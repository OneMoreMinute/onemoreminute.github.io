(()=>{
  'use strict';
  const root=new URL('../',document.currentScript.src);
  const site=new URL('../',root);
  const host=document.querySelector('[data-studio-header]');
  if(!host)return;
  const current=host.dataset.studioHeader;
  const link=(label,url,key)=>{const a=document.createElement('a');a.textContent=label;a.href=url.href;if(key===current)a.setAttribute('aria-current','page');return a;};
  const inner=document.createElement('div');inner.className='studio-header-inner';
  const brand=link('',new URL('index.html',root),'home');brand.className='studio-brand';
  const img=document.createElement('img');img.src=new URL('assets/logo.webp?v=1.7.2',site).href;img.alt='';img.width=44;img.height=44;
  const name=document.createElement('span');name.textContent='再學一分鐘';const sub=document.createElement('small');sub.textContent='one more minute studio';name.append(sub);brand.append(img,name);
  const nav=document.createElement('nav');nav.className='studio-nav';nav.setAttribute('aria-label','Studio 導覽');
  nav.append(link('製作中心',new URL('index.html',root),'home'),link('英文教材管理',new URL('english-studio/index.html',root),'english'),link('短影音製作',new URL('video-studio/index.html',root),'video'),link('網站首頁 ↗',site,'site'));
  inner.append(brand,nav);host.replaceChildren(inner);
})();
