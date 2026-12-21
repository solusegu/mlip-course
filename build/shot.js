const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const f=process.argv[2];
for(const [w,n,dark] of [[1280,'d',false],[390,'m',false],[1280,'k',true]]){const p=await b.newPage({viewport:{width:w,height:1000},colorScheme:dark?'dark':'light'});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.setContent('<!doctype html><html><head><meta charset=utf-8><meta name=viewport content=width=device-width></head><body>'+fs.readFileSync(f,'utf8')+'</body></html>');
await p.waitForTimeout(2500);
const info=await p.evaluate(()=>{const sv=[...document.querySelectorAll('svg')];const empty=sv.filter(s=>s.childElementCount===0).map(s=>s.closest('[id]')?.id||s.parentElement?.dataset?.fig||'?');const errs=[...document.querySelectorAll('.fig svg')].filter(s=>/(TypeError|ReferenceError|RangeError|SyntaxError):/.test(s.textContent)).map(s=>s.parentElement.dataset.fig+': '+s.textContent.slice(0,120));return {sw:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,total:sv.length,empty,errs}});
console.log(n,JSON.stringify(info),errs.slice(0,6));
if(n==='d'){await p.screenshot({path:'out/top.png'});}
}
await b.close();})();
