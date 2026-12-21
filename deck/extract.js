const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:1000},deviceScaleFactor:2});
await p.setContent('<!doctype html><html><head><meta charset=utf-8><meta name=viewport content=width=device-width></head><body>'+fs.readFileSync('out/mlip-course.html','utf8')+'</body></html>');
await p.waitForTimeout(2500);
const data=await p.evaluate(()=>{
const COL={'--blue':'1D2BD8','--org':'C2410C','--teal':'0F766E','--soft':'55595F','--ink':'14110F'};
let shot=0;const mark=el=>{const id='s'+String(shot++).padStart(3,'0');el.setAttribute('data-shot',id);const r=el.getBoundingClientRect();return {shot:id,pw:Math.round(r.width),ph:Math.round(r.height)}};
function runs(node){const out=[];const rec=(n,s)=>{if(n.nodeType===3){let t=n.textContent;if(!s.pre)t=t.replace(/\s+/g,' ');if(t)out.push({text:t,...s});return}if(n.nodeType!==1)return;const tag=n.tagName.toLowerCase();
 if(['svg','button','script','style','input','select'].includes(tag))return;if(tag==='br'){out.push({br:1});return}const s2={...s};
 if(tag==='b'||tag==='strong'){s2.b=1;if(n.classList.contains('g'))s2.color='0F766E';if(n.classList.contains('w'))s2.color='C2410C'}
 if(tag==='i'||tag==='em'||n.classList.contains('m'))s2.i=1;if(tag==='sub')s2.sub=1;if(tag==='sup')s2.sup=1;if(tag==='code')s2.code=1;
 if(tag==='a'){const h=n.getAttribute('href')||'';if(h&&!h.startsWith('#'))s2.url=n.href}
 const st=n.getAttribute('style')||'';const m=st.match(/color:\s*var\((--[a-z0-9]+)\)/);if(m&&COL[m[1]])s2.color=COL[m[1]];if(n.classList.contains('why'))s2.color='55595F';
 n.childNodes.forEach(c=>rec(c,s2))};rec(node,{});
 // trim
 while(out.length&&out[0].text!==undefined&&!out[0].text.trim()){out.shift()}while(out.length&&out[out.length-1].text!==undefined&&!out[out.length-1].text.trim()){out.pop()}
 if(out.length&&out[0].text)out[0].text=out[0].text.replace(/^\s+/,'');if(out.length&&out[out.length-1].text)out[out.length-1].text=out[out.length-1].text.replace(/\s+$/,'');return out}
const txt=e=>e?e.textContent.replace(/\s+/g,' ').trim():'';
function table(tb){const trs=[...tb.querySelectorAll('tr')];let head=null;const rows=[];trs.forEach(tr=>{const cells=[...tr.children].map(c=>runs(c));if(!head&&[...tr.children].every(c=>c.tagName==='TH')&&tr.closest('thead,table')&&rows.length===0)head=cells;else rows.push(cells)});return {t:'table',head,rows}}
function list(el){return {t:'list',ordered:el.tagName==='OL',items:[...el.children].filter(c=>c.tagName==='LI').map(li=>runs(li))}}
function fig(f){const box=f.querySelector('.fig');const m=mark(box);const svg=box.querySelector('svg');const cap=f.querySelector('figcaption');return {t:'fig',...m,name:box.dataset.fig,alt:svg?svg.getAttribute('aria-label')||'':'',cap:cap?runs(cap):[]}}
function generic(el,out,ctx){if(el.nodeType!==1)return;const tag=el.tagName.toLowerCase(),cl=el.classList;
 if(cl.contains('figbtns'))return;
 if(cl.contains('cols')){const ch=[...el.children];const g=Math.random().toString(36).slice(2,8);ch.forEach((c,k)=>{const tmp=[];[...c.children].forEach(x=>generic(x,tmp,ctx));tmp.forEach(bk=>{bk.col=k?'R':'L';bk.grp=g;out.push(bk)})});return}
 if(cl.contains('obj')){out.push({t:'obj',head:txt(el.querySelector('h4')),items:[...el.querySelectorAll('li')].map(runs)});return}
 if(cl.contains('sect')){[...el.children].forEach(d=>sectPart(d,out));return}
 if(tag==='figure'&&cl.contains('fg')){out.push(fig(el));return}
 if(tag==='h4'||tag==='h3'){out.push({t:'h',runs:runs(el)});return}
 if(tag==='p'){if(!txt(el))return;out.push({t:cl.contains('eqb')?'eq':cl.contains('note')?'note':'p',runs:runs(el)});return}
 if(tag==='ul'||tag==='ol'){if(cl.contains('refs'))out.push({t:'refs',items:refItems(el)});else out.push(list(el));return}
 if(tag==='pre'){out.push({t:'code',text:el.textContent.replace(/\s+$/,'')});return}
 if(tag==='table'){out.push(table(el));return}
 if(cl.contains('scroll')){el.querySelectorAll('table').forEach(t=>out.push(table(t)));return}
 [...el.children].forEach(c=>generic(c,out,ctx))}
function refItems(ol){return [...ol.children].map(li=>{const a=li.querySelector('a');const why=li.querySelector('.why');return {cite:a?runs(a):runs(li),url:a?a.href:null,why:why?runs(why):[]}})}
function sectPart(d,out){const h=d.querySelector(':scope > h4');const title=h?txt(h):'';
 if(d.querySelector(':scope > ol.refs')){out.push({t:'refs',title,items:refItems(d.querySelector(':scope > ol.refs'))});return}
 if(d.querySelector('details.pb')){out.push({t:'probs',items:[...d.querySelectorAll('details.pb')].map(pb=>{const s=pb.querySelector('summary');const num=txt(s.querySelector('b'));const q=runs(s);if(q.length&&q[0].b)q.shift();if(q.length&&q[0].text)q[0].text=q[0].text.replace(/^\s+/,'');return {num,q,sol:[...pb.querySelectorAll('.sol > p')].map(runs)}})});return}
 if(d.querySelector(':scope > ol.lab')){const o={t:'lab',title,steps:[...d.querySelectorAll(':scope > ol.lab > li')].map(runs),code:[...d.querySelectorAll(':scope > pre')].map(x=>x.textContent.replace(/\s+$/,'')),extra:[]};[...d.children].forEach(c=>{if(c.tagName==='P')o.extra.push(runs(c))});out.push(o);return}
 if(d.querySelector(':scope > ul.chk')){out.push({t:'chk',title,items:[...d.querySelectorAll(':scope > ul.chk > li')].map(runs)});return}
 [...d.children].forEach(c=>generic(c,out,'sect'))}
// ---- modules
const SHOT=['train','flow','bars','rbf','heat','rf'];
function mod(el,out){const f=e=>[...e.children].forEach(c=>mod(c,out));if(el.nodeType!==1)return;const tag=el.tagName.toLowerCase(),cl=el.classList;
 if(cl.contains('ml'))return;
 if(tag==='h1'){out.push({t:'mh',lvl:1,runs:runs(el)});return}
 if(tag==='h2'){out.push({t:'mh',lvl:2,runs:runs(el)});return}
 if(tag==='h3'||tag==='h4'){out.push({t:'h',runs:runs(el)});return}
 if(tag==='svg'){out.push({t:'vis',...mark(el),alt:el.getAttribute('aria-label')||''});return}
 if(tag==='div'&&cl.contains('fig')){out.push({t:'vis',...mark(el),alt:(el.querySelector('svg')||el).getAttribute('aria-label')||''});return}
 if(SHOT.some(c=>cl.contains(c))){out.push({t:'vis',...mark(el),alt:''});return}
 if(cl.contains('big')){out.push({t:'stats',items:[...el.children].map(c=>({n:txt(c.querySelector('b')),label:runs(c.querySelector('span')||c)}))});return}
 if(cl.contains('paths')){out.push({t:'list',ordered:false,items:[...el.children].map(runs)});return}
 const unitHost=cl.contains('card')||cl.contains('step')||cl.contains('use')||(cl.contains('p')&&el.parentElement.classList.contains('panels'))||cl.contains('box')||['pit','limits','pick'].some(c=>el.parentElement&&el.parentElement.classList.contains(c));
 if(unitHost){const u={t:'unit',kind:cl.contains('card')?'card':(cl.contains('p')&&el.parentElement.classList.contains('panels'))?'panel':'text',head:null,vis:null,blocks:[]};
  [...el.children].forEach(c=>{if(!u.head&&/^H[2-5]$/.test(c.tagName)){u.head=runs(c);return}if(c.tagName.toLowerCase()==='svg'&&!u.vis){u.vis=mark(c);u.vis.alt=c.getAttribute('aria-label')||'';return}mod(c,u.blocks)});out.push(u);return}
 if(tag==='dl'){const items=[];[...el.children].forEach(c=>{if(c.tagName==='DT')items.push([{text:txt(c)+': ',b:1}]);else if(c.tagName==='DD'&&items.length)items[items.length-1].push(...runs(c))});out.push({t:'list',ordered:false,items});return}
 if(tag==='p'){if(!txt(el))return;const k=cl.contains('eq')?'eq':(cl.contains('note')||cl.contains('cap')||cl.contains('tag'))?'note':'p';out.push({t:k,runs:runs(el)});return}
 if(cl.contains('eq')||cl.contains('pc')){out.push({t:cl.contains('eq')?'eq':'p',runs:runs(el)});return}
 if(tag==='ul'||tag==='ol'){out.push(list(el));return}
 if(tag==='pre'){out.push({t:'code',text:el.textContent.replace(/\s+$/,'')});return}
 if(tag==='table'){out.push(table(el));return}
 // div with direct text and no block children -> paragraph
 const hasText=[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());const blockKids=[...el.children].some(c=>['DIV','P','UL','OL','TABLE','PRE','H1','H2','H3','H4','SECTION','DL'].includes(c.tagName)||c.tagName.toLowerCase()==='svg');
 if(hasText&&!blockKids){out.push({t:'p',runs:runs(el)});return}
 f(el)}
// ---- document
const B=[];
const hdr=document.querySelector('header.mband');
B.push({t:'cover',title:txt(hdr.querySelector('h1')),lede:runs(hdr.querySelector('.mlede')),stats:[...hdr.querySelectorAll('.stats > div')].map(d=>({n:txt(d.querySelector('b')),label:txt(d.querySelector('span'))}))});
B.push({t:'map',weeks:[...hdr.querySelectorAll('.wk')].map(w=>({k:txt(w.querySelector('.k')),h:txt(w.querySelector('h3')),items:[...w.querySelectorAll('li a')].map(a=>({n:txt(a.querySelector('span')),title:txt(a).replace(txt(a.querySelector('span')),'').trim()}))}))});
const st=document.querySelector('#start');B.push({t:'how',title:txt(st.querySelector('h2')),cards:[...st.querySelectorAll('.how > div')].map(d=>({h:txt(d.querySelector('h4')),runs:runs(d.querySelector('p'))})),note:runs(st.querySelector('p.note'))});
document.querySelectorAll('section[id^="week"]').forEach(sec=>{const pt=sec.querySelector('.part');B.push({t:'week',pn:txt(pt.querySelector('.pn')),h:txt(pt.querySelector('h2')),p:runs(pt.querySelector('p'))});
 sec.querySelectorAll(':scope > article.day').forEach(art=>{const dh=art.querySelector('.dh');B.push({t:'day',id:art.id,dn:txt(dh.querySelector('.dn')),title:txt(dh.querySelector('h3')),meta:txt(dh.querySelector('.meta')),sum:runs(dh.querySelector('.sum')),week:txt(pt.querySelector('.pn'))});
  [...art.children].forEach(top=>{if(top.classList.contains('mod')){B.push({t:'mod',label:txt(top.querySelector('.ml')),cls:top.querySelector('[class^="pg-"]').className});const mb=[];mod(top.querySelector('[class^="pg-"]'),mb);mb.forEach(x=>B.push(x));B.push({t:'modend'})}else [...top.children].forEach(c=>{if(!c.classList.contains('dh'))generic(c,B,'day')})})})});
const ap=document.querySelector('#appendix');B.push({t:'appx',title:txt(ap.querySelector('h2')),note:runs(ap.querySelector('p.note'))});
[...ap.querySelector('.mwrap').children].forEach(c=>{const tag=c.tagName.toLowerCase();if(tag==='h2')return;if(c===ap.querySelector('p.note'))return;
 if(tag==='h3'){B.push({t:'ah',runs:runs(c)});return}if(c.classList.contains('bib')){B.push({t:'refs',title:'Bibliography',items:refItems(c)});return}generic(c,B,'appx')});
return B});
fs.writeFileSync('deck/blocks.json',JSON.stringify(data,null,0));
// screenshots
const ids=await p.$$eval('[data-shot]',els=>els.map(e=>e.getAttribute('data-shot')));
for(const id of ids){const el=await p.$(`[data-shot="${id}"]`);await el.scrollIntoViewIfNeeded();await el.screenshot({path:`deck/img/${id}.png`})}
// interactive figure after 12 points
await p.locator('.figbtns button',{hasText:'Add three'}).click();await p.locator('.figbtns button',{hasText:'Add three'}).click();await p.locator('.figbtns button',{hasText:'Add three'}).click();
await p.locator('.fig[data-fig="lsal"]').screenshot({path:'deck/img/lsal-12.png'});
const cnt={};data.forEach(x=>cnt[x.t]=(cnt[x.t]||0)+1);console.log(JSON.stringify(cnt),'shots',ids.length);
await b.close()})();
