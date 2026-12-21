// Render check of the multi-page site: open every page in out/site on desktop and phone,
// and fail on script errors, empty or broken figures, or pages wider than the screen.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const dir=path.resolve(process.argv[2]||'out/site');const files=fs.readdirSync(dir).filter(f=>f.endsWith('.html')).sort();
const b=await chromium.launch();let bad=0;
for(const [w,tag] of [[1280,'desktop'],[390,'phone']]){
 const ctx=await b.newContext({viewport:{width:w,height:900}});
 for(const f of files){const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.goto('file://'+path.join(dir,f));await p.waitForTimeout(600);
  const i=await p.evaluate(()=>{const sv=[...document.querySelectorAll('svg')];
   return {svgs:sv.length,empty:sv.filter(s=>s.childElementCount===0).length,
    figerr:[...document.querySelectorAll('.fig svg')].filter(s=>/(TypeError|ReferenceError|RangeError|SyntaxError):/.test(s.textContent)).length,
    over:document.documentElement.scrollWidth-window.innerWidth}});
  const ok=!errs.length&&!i.empty&&!i.figerr&&i.over<=1;if(!ok){bad++;console.log('FAIL',tag,f,JSON.stringify(i),errs.slice(0,3))}
  await p.close()}
 await ctx.close()}
await b.close();console.log(`site render check: ${files.length} pages × 2 screens, ${bad} problems`);process.exit(bad?1:0)})();
