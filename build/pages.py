"""Build the multi-page course website in out/site/ from the same pieces as the single page.

Called at the end of build/build.py. The single page (out/mlip-course.html) is unchanged and still
feeds the PowerPoint, so the web course and the deck keep one source. Pages written here:

  index.html              dashboard: up next, progress, the four weeks, resources, how to use
  week-1.html … week-4.html   one page per week: its introduction and a card per day
  day-01.html … day-20.html   one page per day, plus the two field guides: learning-schemes.html (end of
                              week 2) and reaction-conditions.html (after day 18)
  bonus.html              introduction to the optional units, bonus-constant-potential.html (B1) and
                          bonus-electrons.html (B2); their progress is counted apart from the course
  appendices.html         appendices A–F
  references.html         the full bibliography (appendix G)
  materials.html          slides, labs, worked modules, one-page version, source code
  assets/pictures/<id>.svg    header picture of each week, day, guide and bonus page, drawn by build/pictures.py
  assets/course.css, assets/course.js   shared styles, data and figure code
  assets/cover-motion.js  the moving homepage cover: build/cover-motion.js and its water trajectory (homepage only)
  assets/progress.js      'Mark day as done' and the dashboard's progress, kept in the browser (localStorage)
"""
import re, os, shutil, html, json

REPO = 'https://github.com/solusegu/mlip-course'
# Colab notebooks (build/nb/, made by build/notebooks.py) for the labs, by course id
NOTEBOOKS = {**{f'd{n}': f'day-{n:02d}' for n in range(1, 20)}, 'ls': 'guide-fine-tuning', 'rc': 'guide-reaction-conditions', 'b1': 'bonus-1', 'b2': 'bonus-2'}


def colab(k, text='Open in Colab', name=None):
    name = name or NOTEBOOKS[k]
    assert os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'notebooks', f'{name}.ipynb')), f'missing notebook {name}'
    return f'<a href="https://colab.research.google.com/github/solusegu/mlip-course/blob/main/notebooks/{name}.ipynb">{text}</a>'
SITE_TITLE = 'MLIP four-week course'
NAV = [('index.html', 'Dashboard'), ('week-1.html', 'Week 1'), ('week-2.html', 'Week 2'), ('week-3.html', 'Week 3'),
       ('week-4.html', 'Week 4'), ('bonus.html', 'Bonus'), ('references.html', 'References'), ('appendices.html', 'Appendices'),
       ('materials.html', 'Materials')]

SITE_CSS = r'''
/* ===== Design K: learning dashboard. Overrides for the website only; the one-page course and the deck keep the original look. ===== */
:root{--blue:light-dark(#0F6B63,#5FD4C4);--bluet:light-dark(#E6F4F2,#10302D);--blue2:light-dark(#7CC4BB,#2F7F76);--teal:light-dark(#4F46E5,#A5A0FF);--tealt:light-dark(#ECEBFC,#1E1F4A);--soft:light-dark(#4F5866,#A9AFBC);--line:light-dark(#E1E5EB,#262B38);--page:light-dark(#F1F3F6,#090B10);--k:light-dark(#0F6B63,#5FD4C4);--kdark:light-dark(#0A4A44,#8FE6DA);--todo:light-dark(#6B7280,#8B93A3)}
html{scroll-padding-top:72px}
body{background:var(--page);font-family:'Plus Jakarta Sans',Inter,system-ui,sans-serif}
.mh1,.dh h3,.part h2,.pageh,.appx h3,.appx h2,.mat h2,.dcard h3,.pager a span,.res a b,.wk h3,.how h4,.dh .dn,.dcard .dnum,.kh{font-family:'Plus Jakarta Sans',Inter,system-ui,sans-serif!important;font-weight:700!important;letter-spacing:-.02em}
.dh .dn{font-size:clamp(40px,5vw,60px)}
.prose h4[style*="Spectral"]{font-family:'Plus Jakarta Sans',Inter,system-ui,sans-serif!important;font-weight:700!important;font-size:22px!important;letter-spacing:-.02em}
.mod h1,.mod h2,.mod h3,.sheet h2{font-family:'Plus Jakarta Sans',Inter,system-ui,sans-serif!important;font-weight:700!important;letter-spacing:-.02em}
/* cards: each day, week banner and page section sits on the grey page as a white card */
.day,.part,.sheet,section.appx,section.mat,.daywrap{margin:16px max(clamp(8px,2vw,24px),calc((100% - 1280px) / 2));border:1px solid var(--line);border-radius:16px;padding-left:clamp(18px,3vw,40px)!important;padding-right:clamp(18px,3vw,40px)!important}
.day,.sheet,section.appx,section.mat{background:var(--bg)}
.part{background:var(--bluet)}.part.app{background:var(--tealt)}
.day.special{background:var(--bg)}
.day .mod .band{background:transparent}
/* site bar */
.sitebar{position:sticky;top:0;z-index:30;background:var(--bg);border-bottom:1px solid var(--line);padding-left:max(clamp(16px,3vw,32px),calc((100% - 1280px) / 2 + 24px));padding-right:max(clamp(16px,3vw,32px),calc((100% - 1280px) / 2 + 24px))}
.sitebar .in{display:flex;align-items:center;gap:20px;min-height:56px}
.sitebar .brand{flex:none;font-weight:700;font-size:17px;color:var(--ink);text-decoration:none;white-space:nowrap;margin-right:auto;display:flex;align-items:center;gap:9px}
.sitebar .brand svg{display:block;flex:none;width:28px;height:28px}
.brand .lt{fill:var(--k)}.brand .ll{stroke:light-dark(#8FD6CC,#23786E)}.brand .ln{fill:light-dark(#fff,#0A1F1D)}.brand .lc{fill:light-dark(#FFC45C,#A8380A)}
.sitebar .links{display:flex;gap:4px 20px;overflow-x:auto;scrollbar-width:none}
.sitebar .links::-webkit-scrollbar{display:none}
.sitebar .links a{flex:none;font-size:14.5px;color:var(--soft);text-decoration:none;white-space:nowrap;padding:16px 0 14px;border-bottom:2px solid transparent;transition:color .15s,border-color .15s}
.sitebar .links a:hover,.sitebar .links a:focus-visible{color:var(--ink);border-bottom-color:var(--k)}
.sitebar .links a.on{color:var(--k);font-weight:600;border-bottom-color:var(--k)}
.crumbs{padding:16px max(clamp(8px,2vw,24px),calc((100% - 1280px) / 2)) 0;font-size:13.5px;color:var(--soft)}
.crumbs .mwrap{padding-left:4px}
.crumbs a{color:var(--soft)}.crumbs a:hover{color:var(--k)}
.crumbs .sep{margin:0 7px;opacity:.6}
/* jump links: checklist chips */
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:-4px 0 20px;align-items:center}
.jump a{font-size:14px;border-radius:10px;padding:7px 13px;text-decoration:none;color:var(--ink);background:var(--panel);transition:box-shadow .15s}
.jump a:hover,.jump a:focus-visible{box-shadow:inset 0 0 0 1.5px var(--k)}
/* hover lift for every card-like link */
.kc,.pager a,.res a,.dcard{transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease}
.kc:hover,.pager a:hover,.res a:hover,.dcard:hover{transform:translateY(-3px);box-shadow:0 10px 24px rgba(22,27,34,.08);border-color:var(--blue2)}
.pager{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;padding:12px max(clamp(8px,2vw,24px),calc((100% - 1280px) / 2)) 8px}
.pager a{display:block;border:1px solid var(--line);border-radius:14px;padding:14px 18px;text-decoration:none;color:var(--ink);background:var(--bg)}
.pager a small{display:block;font-size:12.5px;color:var(--soft);margin-bottom:2px}
.pager a span{font-size:16.5px;line-height:1.3}
.pager .nx{text-align:right;grid-column:2}
.res{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(230px,100%),1fr));gap:14px}
.res a{display:block;border:1px solid var(--line);border-radius:14px;padding:16px 18px;text-decoration:none;color:var(--ink);background:var(--bg)}
.res a b{display:block;font-size:18px;color:var(--k);margin-bottom:4px}
.res a span{font-size:14.5px;color:var(--soft)}
/* week pages: day cards */
.wkdays{padding:4px max(clamp(8px,2vw,24px),calc((100% - 1280px) / 2)) 8px}
.daylist{display:grid;gap:14px}
.dcard{display:grid;grid-template-columns:4.2rem minmax(0,1fr);gap:4px 18px;border:1px solid var(--line);border-radius:16px;padding:18px 20px;background:var(--bg)}
.dcard .dnum{font-size:38px;line-height:1;color:var(--todo);text-decoration:none}
.dcard.done .dnum{color:var(--k)}
.dcard.special .dnum{font-size:26px;padding-top:6px}
.dcard h3{font-size:20px;line-height:1.25;margin:0}
.dcard h3 a{color:var(--ink);text-decoration:none}.dcard h3 a:hover,.dcard h3 a:focus-visible{color:var(--k)}
.dcard .meta{font-size:13px;color:var(--soft);margin:3px 0 6px;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center}
.dcard p{margin:0;max-width:85ch}
.dcard .jump{margin:12px 0 0}
.badge{font-size:12px;font-weight:600;color:var(--k);background:var(--bluet);border-radius:999px;padding:2px 9px}
.mat h2{font-size:clamp(22px,2.4vw,26px);margin:30px 0 10px}
.pageh{font-size:clamp(28px,3.4vw,40px);line-height:1.1;margin:0 0 8px}
/* mark-as-done */
.colab{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;margin:0 0 14px}
.colab a{font-size:14px;font-weight:600;border-radius:10px;padding:7px 13px;text-decoration:none;color:var(--k);background:var(--bluet);transition:box-shadow .15s}
.colab a:hover,.colab a:focus-visible{box-shadow:inset 0 0 0 1.5px var(--k)}
.donebtn{font:inherit;font-size:14px;font-weight:600;border:0;border-radius:10px;padding:9px 16px;background:var(--k);color:var(--bg);cursor:pointer;transition:background-color .15s,transform .15s}
.donebtn:hover,.donebtn:focus-visible{background:var(--kdark);transform:translateY(-1px)}
.donebtn.done{background:var(--bluet);color:var(--k)}
.daydone{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin-top:26px;padding:16px 18px;border-radius:12px;background:var(--panel)}
.daydone p{margin:0;font-weight:600}
/* dashboard (homepage) */
.dash{padding:28px max(clamp(8px,2vw,24px),calc((100% - 1280px) / 2)) 8px}
.dh1{font-size:clamp(26px,3vw,32px);font-weight:700;letter-spacing:-.02em;line-height:1.2;margin:0 0 4px}
.dsub{margin:0 0 22px;color:var(--soft);max-width:75ch}
.hcover{position:relative;overflow:hidden;display:flex;align-items:center;min-height:300px;margin:0 0 16px;border-radius:16px;background:#0A3733;color:#fff}
.hcover .ct{position:relative;z-index:1;width:56%;padding:34px 8px 34px 34px}
.hcover .dh1{color:#fff;font-size:clamp(27px,3.3vw,40px);line-height:1.14;margin:0 0 12px;text-wrap:balance}
.hcover .dsub{color:#CFE3DF;margin:0}
.hcover figure{position:absolute;inset:0 0 0 auto;width:50%;margin:0}
.hcover img{display:block;width:100%;height:100%;object-fit:cover;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 26%);mask-image:linear-gradient(90deg,transparent 0,#000 26%)}
.hcover figcaption{position:absolute;right:12px;bottom:7px;padding:2px 9px;border-radius:8px;background:#0A3733D9;color:#E3F1EE;font-size:12.5px;line-height:1.5}
.hcover sub{font-size:.75em;line-height:0}
/* the moving cover (build/cover-motion.js) adds a canvas over the still picture and a pause button */
.hcover canvas{position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .6s;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 26%);mask-image:linear-gradient(90deg,transparent 0,#000 26%)}
.hcover.live canvas{opacity:1}.hcover.live img{opacity:0;transition:opacity .3s .5s}
.hcover figcaption,.cvp{z-index:1}.hcover.can figcaption{right:54px;bottom:12px}
.cvp{position:absolute;right:2px;bottom:1px;width:46px;height:46px;padding:0;border:0;background:none;color:#E3F1EE;cursor:pointer}
.cvp svg{display:block;margin:auto;width:32px;height:32px;border-radius:50%;background:#0A3733D9;box-shadow:inset 0 0 0 1.5px #CFE3DF80;fill:currentColor}
.cvp:hover svg{background:#12504A;box-shadow:inset 0 0 0 1.5px #fff}.cvp:focus-visible{outline:none}.cvp:focus-visible svg{outline:3px solid #F2913D;outline-offset:2px}
.cvp .pl,.cvp.off .pa{display:none}.cvp.off .pl{display:inline}
/* header of the week, day, guide and bonus pages: title on the cover green, picture (build/pictures.py) at the right */
.cov{display:grid;grid-template-columns:minmax(0,1fr) clamp(300px,38%,470px);gap:0 30px;overflow:hidden;background:#0A3733;color:#CFE3DF}
.day{padding-top:0}.day>.cov{margin:0 calc(-1*clamp(18px,3vw,40px)) 20px;border-radius:15px 15px 0 0}
.wkcov{margin:16px max(clamp(8px,2vw,24px),calc((100% - 1280px) / 2));border-radius:16px}
.cov>div{align-self:center;padding:26px 0 26px clamp(18px,3vw,40px)}
.cov p{margin:0;font-size:15.5px;line-height:1.55;max-width:62ch}.cov .ck{font-size:14px;font-weight:700;color:#5FD4C4;margin-bottom:8px}
.cov h1{font-size:clamp(23px,2.6vw,32px);font-weight:700;letter-spacing:-.02em;line-height:1.18;color:#fff;margin:0 0 10px;text-wrap:balance}
.cov sub{font-size:.75em;line-height:0}
.cov img{display:block;width:100%;height:100%;aspect-ratio:2/1;object-fit:cover;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 16%);mask-image:linear-gradient(90deg,transparent 0,#000 16%)}
@media(max-width:1100px){.cov img{height:auto;align-self:center;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 16%),linear-gradient(transparent 0,#000 12%,#000 88%,transparent);-webkit-mask-composite:source-in;mask-image:linear-gradient(90deg,transparent 0,#000 16%),linear-gradient(transparent 0,#000 12%,#000 88%,transparent);mask-composite:intersect}}
@media(max-width:760px){.cov{display:flex;flex-direction:column}.cov img{order:-1;align-self:stretch;aspect-ratio:2.1/1;-webkit-mask-image:linear-gradient(#000 82%,transparent);mask-image:linear-gradient(#000 82%,transparent)}.cov>div{align-self:stretch;padding:8px clamp(18px,3vw,40px) 22px}}
.dgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr));gap:16px;align-items:start}
.kc{background:var(--bg);border:1px solid var(--line);border-radius:16px;padding:20px 22px}
.today{grid-column:1/-1;padding:22px 26px}
.today .tl{margin:0 0 4px;font-size:13px;font-weight:600;color:var(--k)}
.today h2{margin:0 0 8px;font-size:clamp(20px,2.2vw,25px);line-height:1.2}
.today h2 a{color:var(--ink);text-decoration:none}.today h2 a:hover{color:var(--k)}
.today .ts{margin:0 0 16px;color:var(--soft);max-width:75ch}
.today .jump{margin:0 0 18px}
.kbtn{display:inline-block;background:var(--k);color:var(--bg)!important;text-decoration:none;padding:11px 18px;border-radius:10px;font-weight:600;transition:background-color .15s,transform .15s}
.kbtn:hover,.kbtn:focus-visible{background:var(--kdark);transform:translateY(-1px)}
.prog{display:flex;gap:20px;align-items:center}
.prog svg{flex:none}
.prog .big{margin:0;font-size:22px;font-weight:700}
.prog .small{margin:2px 0 8px;color:var(--soft);font-size:14px}
.linkbtn{font:inherit;font-size:13px;background:none;border:0;padding:0;color:var(--soft);text-decoration:underline;cursor:pointer}
.linkbtn:hover{color:var(--ink)}
.ring-fg{transition:stroke-dasharray .4s ease,stroke-width .2s}.prog:hover .ring-fg{stroke-width:18}
.wkc h2{margin:0;font-size:16.5px;line-height:1.3}
.wkc h2 a{color:var(--ink);text-decoration:none}.wkc h2 a:hover{color:var(--k)}
.wkc .wh{display:flex;justify-content:space-between;align-items:baseline;gap:10px}
.wcount{flex:none;font-size:13px;color:var(--soft);white-space:nowrap}
.wbar{height:6px;border-radius:3px;background:var(--line);margin:10px 0 12px;overflow:hidden}
.wbar i{display:block;height:6px;border-radius:3px;background:var(--k);width:0;transition:width .4s ease}
.wkc ol{list-style:none;margin:0;padding:0;display:grid;gap:2px;font-size:14.5px}
.kd{position:relative;display:flex;align-items:baseline;gap:10px;padding:6px 8px;border-radius:8px;color:var(--ink);text-decoration:none;line-height:1.35;transition:background-color .15s}
.kd:hover,.kd:focus-visible{background:var(--bluet)}
.kd b{min-width:1.9em;color:var(--todo)}.kd.done b{color:var(--k)}
.kd .ks{position:absolute;right:6px;top:50%;transform:translateY(-50%);padding:2px 4px 2px 16px;background:linear-gradient(90deg,transparent,var(--bluet) 14px);font-size:12.5px;font-weight:600;color:var(--k);white-space:nowrap;opacity:0;transition:opacity .15s}
.kd:hover .ks,.kd:focus-visible .ks{opacity:1}
.resc{grid-column:1/-1}.resc h2{margin:0 0 8px;font-size:16.5px}.resc div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:0 24px}
.resc a{display:block;padding:6px 0;text-decoration:none;transition:padding-left .15s}
.resc a:hover,.resc a:focus-visible{padding-left:6px}
.sheet{padding-top:22px;padding-bottom:26px}
.sheet .mwrap{max-width:none}
.foot{margin-top:28px;border-top:1px solid var(--line);background:var(--bg);padding:22px max(clamp(16px,3vw,32px),calc((100% - 1280px) / 2 + 24px)) 34px;font-size:14px;color:var(--soft)}
.foot .mwrap{max-width:none}
.foot p{margin:0 0 6px}
/* nothing to see; screen readers announce the new tab */
a[target=_blank]::after{content:"" / " (opens in a new tab)"}
@media(max-width:820px){.sitebar .in{flex-direction:column;align-items:stretch;gap:0;min-height:0}.sitebar .brand{padding:12px 0 2px}.sitebar .links a{padding:9px 0}html{scroll-padding-top:100px}}
@media(max-width:760px){.hcover{display:block;min-height:0}.hcover img{height:176px;-webkit-mask-image:none;mask-image:none}.hcover figcaption{position:static;background:none;padding:6px 20px 0}.hcover .ct{width:auto;padding:12px 20px 22px}.hcover figure{position:relative;width:auto}.hcover canvas{height:176px;bottom:auto;-webkit-mask-image:none;mask-image:none}.hcover.can figcaption{padding:12px 60px 6px 20px}.cvp{right:8px;bottom:-6px}}
@media(max-width:600px){.pager{grid-template-columns:minmax(0,1fr)}.pager .nx{grid-column:1}.dcard{grid-template-columns:minmax(0,1fr)}.prog{flex-wrap:wrap}}
@media(prefers-reduced-motion:reduce){.hcover canvas,.hcover img,.kc,.pager a,.res a,.dcard,.kd,.kd .ks,.kbtn,.donebtn,.ring-fg,.wbar i,.sitebar .links a,.jump a,.resc a{transition:none}.kc:hover,.pager a:hover,.res a:hover,.dcard:hover,.kbtn:hover,.donebtn:hover{transform:none}}
'''

PROGRESS_JS = r'''// Progress for the MLIP course website: which days a visitor has marked as done, kept in this browser only.
(() => {
  const KEY = 'mlip-course-progress';
  let done;
  try { done = new Set(JSON.parse(localStorage.getItem(KEY) || '{}').done || []); } catch (e) { done = new Set(); }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ done: [...done] })); } catch (e) {} };
  const dataEl = document.getElementById('course-days');
  const DAYS = dataEl ? JSON.parse(dataEl.textContent) : null;
  const $ = id => document.getElementById(id);
  function render() {
    document.querySelectorAll('[data-k]').forEach(el => {
      const on = done.has(el.dataset.k);
      el.classList.toggle('done', on);
      if (el.matches('.donebtn')) { el.setAttribute('aria-pressed', String(on)); el.textContent = on ? 'Done \u2713 \u00b7 undo' : 'Mark day as done'; }
      const st = el.querySelector('.ks'); if (st) st.textContent = on ? 'Review \u2192' : 'Open \u2192';
      const b = el.querySelector('.badge'); if (b) b.hidden = !on;
    });
    document.querySelectorAll('[data-ks]').forEach(el => {
      const ks = el.dataset.ks.split(','), n = ks.filter(k => done.has(k)).length;
      const c = el.querySelector('.wcount'); if (c) c.textContent = n + ' of ' + ks.length + ' done';
      const bar = el.querySelector('.wbar i'); if (bar) bar.style.width = (100 * n / ks.length) + '%';
    });
    if (!DAYS) return;
    const N = DAYS.length, n = DAYS.filter(d => done.has(d.k)).length, C = 2 * Math.PI * 50;
    const ring = $('ring-fg'); if (ring) { ring.setAttribute('stroke-dasharray', (C * n / N).toFixed(1) + ' ' + C.toFixed(1)); ring.setAttribute('stroke-linecap', n ? 'round' : 'butt'); }
    if ($('ring-pc')) $('ring-pc').textContent = Math.round(100 * n / N) + '%';
    if ($('ring-title')) $('ring-title').textContent = n + ' of ' + N + ' done, ' + (N - n) + ' to go';
    if ($('pg-big')) $('pg-big').textContent = n + ' of ' + N + ' days';
    const next = DAYS.find(d => !done.has(d.k));
    const t = $('today'); if (!t) return;
    if (!next) {
      $('t-label').textContent = 'All done';
      $('t-title').innerHTML = '<a href="references.html">You have finished every day of the course</a>';
      $('t-sum').textContent = 'Two optional bonus units are waiting below, or browse the references and appendices.';
      $('t-jump').innerHTML = ''; $('t-btn').textContent = 'Browse the references'; $('t-btn').href = 'references.html';
      return;
    }
    $('t-label').textContent = (n ? 'Up next' : 'Start here') + ' \u00b7 ' + next.meta;
    $('t-title').innerHTML = '';
    const a = document.createElement('a'); a.href = next.href; a.textContent = next.label + ': ' + next.title; $('t-title').appendChild(a);
    $('t-sum').textContent = next.sum;
    $('t-jump').innerHTML = '';
    next.secs.forEach(([id, lab]) => { const s = document.createElement('a'); s.href = next.href + '#' + id; s.textContent = lab; $('t-jump').appendChild(s); });
    $('t-btn').href = next.href; $('t-btn').textContent = (n ? 'Continue with ' : 'Start ') + next.label;
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('.donebtn');
    if (b) { const k = b.dataset.k; done.has(k) ? done.delete(k) : done.add(k); save(); render(); }
    if (e.target.closest('#reset-progress') && confirm('Clear your course progress on this device?')) { done.clear(); save(); render(); }
  });
  window.addEventListener('storage', e => { if (e.key === KEY) { try { done = new Set(JSON.parse(e.newValue || '{}').done || []); } catch (x) {} render(); } });
  render();
})();
'''


GUIDES = {'ls': ('learning-schemes.html', 'Learning schemes'), 'rc': ('reaction-conditions.html', 'Reaction conditions'),
          'b1': ('bonus-constant-potential.html', 'Bonus B1'), 'b2': ('bonus-electrons.html', 'Bonus B2')}
COVER_ALT = ('One water molecule, its oxygen in orange, joined by lines to the oxygens around it, inside a dashed circle that marks the cutoff. '
             'Molecules outside the circle are dimmed.')
SOCIAL = (f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="MLIP Course">\n'
          '<meta property="og:image" content="https://solusegu.github.io/mlip-course/assets/cover-social.png">\n'
          '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
          f'<meta property="og:image:alt" content="{COVER_ALT}">\n<meta name="twitter:card" content="summary_large_image">')
# The logo (an atom receiving messages from its neighbours). build/icons/favicon.svg is the only source: build/icons.js makes the PNGs
# from it, and logo() puts it in the site bar with colours that follow light and dark mode.
def logo(C):
    s = open(f'{C}/build/icons/favicon.svg').read().strip().replace('<svg ', '<svg aria-hidden="true" ', 1)
    for old, new in (('fill="#0F6B63"', 'class="lt"'), ('stroke="#8FD6CC"', 'class="ll"'), ('fill="#fff"', 'class="ln"'), ('fill="#FFC45C"', 'class="lc"')):
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    return s
# Raise ?v= when the logo changes, or browsers keep showing the old tab icon.
ICONS = ('favicon.svg', 'favicon-32.png', 'apple-touch-icon.png')
ICON_LINKS = ('<link rel="icon" href="assets/favicon-32.png?v=2" sizes="32x32" type="image/png">\n<link rel="icon" href="assets/favicon.svg?v=2" type="image/svg+xml">\n'
              '<link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v=2">')
BONUS = 5                      # the section after week 4: optional, with its own progress bar


def week(n):
    """File name and label of a week page."""
    return ('bonus.html', 'Bonus') if n == BONUS else (f'week-{n}.html', f'Week {n}')


def slug(k):
    return GUIDES[k][0] if k in GUIDES else f'day-{int(k[1:]):02d}.html'


def strip(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def relink(s):
    """Turn the single page's in-page links into links between the site's pages."""
    s = re.sub(r'href="#d(\d+)"', lambda m: f'href="{slug("d" + m.group(1))}"', s)
    for k, (f, _) in GUIDES.items(): s = s.replace(f'href="#{k}"', f'href="{f}"')
    s = s.replace('href="#appx-g"', 'href="references.html"')
    s = re.sub(r'href="#(appx-[a-f])"', r'href="appendices.html#\1"', s)
    s = s.replace('href="#appendix"', 'href="appendices.html"')
    s = re.sub(r'href="#week(\d)"', lambda m: f'href="{week(int(m.group(1)))[0]}"', s)
    s = s.replace('href="#top"', 'href="index.html"').replace('href="#start"', 'href="index.html#start"')
    return s


def new_tab(s, internal=False):
    """Open links in a new tab: links to other sites always, links to other pages of this site only if `internal`.
    Jumps within a page (#lab) and file downloads are left alone."""
    def one(m):
        h = re.search(r'\bhref="([^"]+)"', m.group(1))
        if not h or 'target=' in m.group(1): return m.group(0)
        go = h.group(1).startswith(('http://', 'https://')) or (internal and re.match(r'[\w-]+\.html', h.group(1)))
        return f'<a{m.group(1)} target="_blank" rel="noopener">' if go else m.group(0)
    return re.sub(r'<a\b([^>]*)>', one, s)


def lesson_links(s):
    """Inside a day or guide, links to other days open in a new tab too, so readers keep their place. Menus,
    breadcrumbs, cards and Previous/Next stay in the same tab."""
    return re.sub(r'<article class="day.*?</article>', lambda m: new_tab(m.group(0), internal=True), s, flags=re.S)


def build(C, shell, mp, weeks, appx, mods, fill, data_js, figjs, nref):
    out = f'{C}/out/site'
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(f'{out}/assets')

    # ---- shared head, styles and scripts ----
    desc = re.search(r'<meta name="claude:search" content="([^"]*)">', shell).group(1)
    fonts = '\n'.join(re.findall(r'<link [^>]+>', shell[:shell.index('<style>')]))
    css = shell[shell.index('<style>') + 7: shell.index('</style>')]
    css = css.replace('/*MOD_CSS*/', '\n'.join(c for _, (c, b, j) in mods.values())) + SITE_CSS
    open(f'{out}/assets/course.css', 'w').write(css)
    open(f'{out}/assets/course.js', 'w').write(data_js + '\n' + figjs + '\n')
    open(f'{out}/assets/progress.js', 'w').write(PROGRESS_JS)
    fonts += '\n<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">'

    LOGO = logo(C)
    for f in ICONS: shutil.copy(f'{C}/build/icons/{f}', f'{out}/assets/{f}')
    for f in ('cover.svg', 'cover-social.png'): shutil.copy(f'{C}/build/cover/{f}', f'{out}/assets/{f}')
    open(f'{out}/assets/cover-motion.js', 'w').write('window.COVER_WATER = ' + open(f'{C}/compute/cover_motion.json').read() + ';\n' + open(f'{C}/build/cover-motion.js').read())
    alt = json.load(open(f'{C}/build/pictures/alt.json'))
    os.makedirs(f'{out}/assets/pictures')
    for k in alt: shutil.copy(f'{C}/build/pictures/{k}.svg', f'{out}/assets/pictures/{k}.svg')

    def cov(k, label, title, text, cls=''):
        return (f'<div class="cov{cls}"><div><p class="ck">{label}</p><h1>{title}</h1><p>{text}</p></div>'
                f'<img src="assets/pictures/{k}.svg" width="640" height="320" alt="{html.escape(alt[k])}"></div>')

    written = {}

    def page(fname, title, body, cur=None):
        body = lesson_links(fill(relink(body)))
        js = '\n'.join(j for k, (_, (c, b, j)) in mods.items() if j.strip() and f'class="pg-{k}"' in body)
        links = ''.join(f'<a href="{h}"' + (' class="on"' if h == cur else '') + (' aria-current="page"' if h == fname else '')
                        + f'>{t}</a>' for h, t in NAV)
        doc = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
               '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
               f'<title>{title}</title>\n<meta name="description" content="{desc}">\n{fonts}\n'
               f'<meta property="og:title" content="{title}">\n<meta property="og:description" content="{desc}">\n'
               f'<meta property="og:url" content="https://solusegu.github.io/mlip-course/{"" if fname == "index.html" else fname}">\n{SOCIAL}\n'
               f'{ICON_LINKS}\n<link rel="stylesheet" href="assets/course.css">\n</head>\n<body>\n'
               f'<nav class="sitebar" aria-label="Site"><div class="in"><a class="brand" href="index.html">{LOGO}MLIP Course</a>'
               f'<div class="links">{links}</div></div></nav>\n<main>\n{body}\n</main>\n'
               '<footer class="foot"><div class="mwrap"><p>Machine-learned interatomic potentials: a four-week course · '
               '<a href="materials.html">Materials</a> · <a href="MLIP-course.pptx">Slides (PowerPoint)</a> · '
               f'<a href="all.html">Whole course on one page</a> · <a href="{REPO}">Source on GitHub</a></p></div></footer>\n'
               '<script src="assets/course.js"></script>\n<script src="assets/progress.js"></script>\n' + (f'<script>\n{js}\n</script>\n' if js else '') + '</body>\n</html>\n')
        doc = new_tab(doc)
        open(f'{out}/{fname}', 'w').write(doc)
        written[fname] = doc

    def crumbs(*items):
        parts = [f'<a href="{h}">{t}</a>' if h else f'<span aria-current="page">{t}</span>' for h, t in items]
        return '<nav class="crumbs" aria-label="Breadcrumb"><div class="mwrap">' + '<span class="sep">›</span>'.join(parts) + '</div></nav>'

    def pager(prev, nxt):
        s = '<nav class="pager" aria-label="Previous and next">'
        if prev: s += f'<a class="pv" href="{prev[0]}"><small>← Previous</small><span>{prev[1]}</span></a>'
        if nxt: s += f'<a class="nx" href="{nxt[0]}"><small>Next →</small><span>{nxt[1]}</span></a>'
        return s + '</nav>'

    # ---- split the weeks into week introductions and days ----
    starts = [(m.start(), int(m.group(1))) for m in re.finditer(r'<section id="week(\d)"[^>]*>', weeks)]
    W, days = {}, []
    for i, (pos, n) in enumerate(starts):
        chunk = weeks[pos: starts[i + 1][0] if i + 1 < len(starts) else len(weeks)]
        part = re.search(r'<div class="part[^"]*"><div class="mwrap">.*?</div></div>', chunk, re.S).group(0)
        W[n] = {'part': part, 'name': strip(re.search(r'<h2>(.*?)</h2>', part).group(1)), 'days': []}
        for m in re.finditer(r'<article class="(day[^"]*)" id="(\w+)">(.*?)</article>', chunk, re.S):
            cls, k, inner = m.groups()
            g = lambda p: re.search(p, inner, re.S)
            d = {'k': k, 'week': n, 'cls': cls, 'html': m.group(0), 'num': strip(g(r'<span class="dn">(.*?)</span>').group(1)),
                 'title': strip(g(r'<h3>(.*?)</h3>').group(1)), 'meta': strip(g(r'<span class="meta">(.*?)</span>').group(1)),
                 'sum': g(r'<p class="sum">(.*?)</p>').group(1)}
            lab = re.search(r'<h4>Lab: (.*?)</h4>', inner)
            d['lab'] = strip(lab.group(1)) if lab else None
            d['mods'] = re.findall(r'class="pg-(\w+)"', inner)
            d['label'] = GUIDES[k][1] if k in GUIDES else f'Day {d["num"]}'
            W[n]['days'].append(d); days.append(d)
    assert len(days) == 20 + len(GUIDES) and all([d['k'] for d in days].count(k) == 1 for k in GUIDES), [d['k'] for d in days]

    SECTIONS = [('<h4>Read</h4>', 'read', 'Readings'), ('<h4>Lab:', 'lab', 'Lab'),
                ('<h4>Problems</h4>', 'problems', 'Problems'), ('<h4>Check yourself</h4>', 'check', 'Self-check')]

    def jumps(d, href=''):
        return ''.join(f'<a href="{href}#{i}">{t}</a>' for h, i, t in SECTIONS if h in d['html'])

    # ---- day pages ----
    for i, d in enumerate(days):
        art = d['html']
        for h, i_, _ in SECTIONS:
            art = art.replace(h, h.replace('<h4>', f'<h4 id="{i_}">'), 1)
        if d['lab'] and d['k'] in NOTEBOOKS:
            e = art.index('</h4>', art.index('<h4 id="lab">')) + 5
            art = art[:e] + f'\n<p class="colab">{colab(d["k"])}{colab("d10", "UMA version", "day-10-uma") if d["k"] == "d10" else ""}<span class="note">A ready-made notebook that runs in your browser, with short settings.</span></p>' + art[e:]
        kind = 'Field guide · ' if d['k'] in ('ls', 'rc') else 'Bonus ' + d['num'] + ' · ' if d['week'] == BONUS else d['label'] + ' · '
        m = re.match(r'(<article [^>]*>)\s*(<div class="mwrap">)\s*<div class="dh[^"]*">((?:(?!<div).)*?)</div>', art, re.S)
        art = m.group(1) + cov(d['k'], kind + d['meta'].removeprefix('Bonus · '), re.search(r'<h3>(.*?)</h3>', m.group(3)).group(1), d['sum']) + m.group(2) + art[m.end():]
        j = jumps(d)
        if j:
            b = art.index('<div class="mwrap">') + len('<div class="mwrap">')
            art = art[:b] + f'\n<nav class="jump" aria-label="On this page">{j}<button type="button" class="donebtn" data-k="{d["k"]}" aria-pressed="false">Mark day as done</button></nav>' + art[b:]
        e = art.rindex('</div></article>')
        art = (art[:e] + f'<div class="daydone"><p>Finished {d["label"]}?</p><button type="button" class="donebtn" data-k="{d["k"]}" aria-pressed="false">Mark day as done</button>'
               f'<span class="note">Saved in this browser only.</span></div>' + art[e:])
        prev = (slug(days[i - 1]['k']), f"{days[i - 1]['label']}: {days[i - 1]['title']}") if i else ('week-1.html', 'Week 1: ' + W[1]['name'])
        nxt = (slug(days[i + 1]['k']), f"{days[i + 1]['label']}: {days[i + 1]['title']}") if i + 1 < len(days) else ('references.html', 'References')
        body = crumbs(('index.html', 'Dashboard'), week(d['week']), (None, d['label'])) + art + pager(prev, nxt)
        page(slug(d['k']), f"{d['label']}: {d['title']} · {SITE_TITLE}", body, cur=week(d['week'])[0])

    # ---- week pages ----
    for n, w in W.items():
        cards = ''
        for d in w['days']:
            extra = (' app' if 'app' in d['cls'] else '') + (' special' if 'special' in d['cls'] else '')
            cards += (f'<article class="dcard{extra}" data-k="{d["k"]}"><a class="dnum" href="{slug(d["k"])}" aria-label="{d["label"]}">{d["num"]}</a><div>'
                      f'<h3><a href="{slug(d["k"])}">{d["title"]}</a></h3><p class="meta"><span>{d["meta"]}</span><span class="badge" hidden>Done</span></p><p>{d["sum"]}</p>'
                      f'<nav class="jump" aria-label="Sections of {d["label"]}">{jumps(d, slug(d["k"]))}</nav></div></article>')
        prev = (week(n - 1)[0], f'{week(n - 1)[1]}: {W[n - 1]["name"]}') if n > 1 else ('index.html', 'Dashboard')
        nxt = (week(n + 1)[0], f'{week(n + 1)[1]}: {W[n + 1]["name"]}') if n + 1 in W else ('references.html', 'References')
        body = (crumbs(('index.html', 'Dashboard'), (None, week(n)[1])) + cov(f'w{n}', week(n)[1], *re.search(r'<h2>(.*?)</h2>\s*<p>(.*?)</p>', w['part'], re.S).groups(), ' wkcov')
                + f'<section class="wkdays"><div class="daylist">{cards}</div></section>' + pager(prev, nxt))
        page(week(n)[0], f'{week(n)[1]}: {w["name"]} · {SITE_TITLE}', body, cur=week(n)[0])

    # ---- appendices (A–F) and references (G) ----
    g = appx.index('<h3 id="appx-g">')
    toc = ''.join(f'<a href="#{i}">{strip(t)}</a>' for i, t in re.findall(r'<h3 id="(appx-[a-f])">(.*?)</h3>', appx))
    app = appx[:g] + '</div></section>'
    app = app.replace('<h2 ', '<h1 class="pageh" ', 1).replace('</h2>', '</h1>', 1)
    a = app.index('</p>', app.index('</h1>')) + 4
    app = app[:a] + f'\n<nav class="jump" style="margin-top:14px" aria-label="Appendices">{toc}</nav>' + app[a:]
    page('appendices.html', f'Appendices · {SITE_TITLE}', crumbs(('index.html', 'Dashboard'), (None, 'Appendices')) + app
         + pager(('bonus.html', 'Bonus: ' + W[BONUS]['name']), ('references.html', 'References')), cur='appendices.html')

    bib = appx[g:]
    bib = re.sub(r'<h3 id="appx-g">.*?</h3>', '<h1 class="pageh">References</h1>', bib, count=1, flags=re.S)
    bib = bib.replace('Every reference cited on this page, alphabetical.',
                      f'All {nref} references cited in the course, alphabetical. Each day also lists its own readings, with a note on why each one matters.')
    page('references.html', f'References · {SITE_TITLE}', crumbs(('index.html', 'Dashboard'), (None, 'References'))
         + '<section id="references" class="mband appx"><div class="mwrap">' + bib
         + pager(('appendices.html', 'Appendices'), ('materials.html', 'Materials')), cur='references.html')

    # ---- materials ----
    labs = ''.join(f'<tr><td class="n"><a href="{slug(d["k"])}">{d["label"]}</a></td><td><a href="{slug(d["k"])}#lab">{d["lab"]}</a></td>'
                   f'<td>{d["title"]}</td><td class="n">{colab(d["k"], "Open") if d["k"] in NOTEBOOKS else ""}</td></tr>' for d in days if d['lab'])
    modrows = ''
    for k, (lab, _) in mods.items():
        where = [d for d in days if k in d['mods']]
        if where:
            d = where[0]
            modrows += f'<li><a href="{slug(d["k"])}">{lab.replace("Worked module · ", "").capitalize()}</a> <span class="note">— {d["label"]}</span></li>'
    tree = lambda p: f'{REPO}/tree/main/{p}'
    mat = f'''<section class="mband mat"><div class="mwrap">
<h1 class="pageh">Course materials</h1>
<p class="mlede" style="margin-bottom:22px">Everything that comes with the course, in one place: the slides, the labs, the worked modules and the code behind the figures.</p>
<div class="res">
<a href="MLIP-course.pptx"><b>Slides</b><span>The whole course as a PowerPoint deck: every day, figure, problem and reference.</span></a>
<a href="all.html"><b>One-page version</b><span>All twenty days on a single page, for printing or searching with Ctrl+F.</span></a>
<a href="references.html"><b>References</b><span>All {nref} references, alphabetical, with DOIs checked against Crossref.</span></a>
<a href="{REPO}"><b>Source on GitHub</b><span>The sources, build scripts and computed data. Fork it to adapt the course.</span></a>
</div>
<h2>Labs</h2>
<p class="note" style="margin:0 0 10px">Each day has a hands-on lab of about 1.5–2 hours. Software is listed on the <a href="index.html#start">overview</a> and in <a href="appendices.html#appx-c">Appendix C</a>.</p>
<div class="scroll"><table class="t"><thead><tr><th>Day</th><th>Lab</th><th>Topic of the day</th><th>Colab</th></tr></thead><tbody>{labs}</tbody></table></div>
<h2>Worked modules</h2>
<p class="note" style="margin:0 0 10px">Four longer, interactive walk-throughs inside the week 1 days.</p>
<ul class="refs" style="font-size:15px">{modrows}</ul>
<h2>Code and data behind the course</h2>
<ul class="refs" style="font-size:15px">
<li><a href="{REPO}/blob/main/labs/physics_checks.py">labs/physics_checks.py</a> <span class="why">— nine physics checks for any MLIP, no DFT needed (Day 9), and the approach scan of the reaction-conditions guide</span></li>
<li><a href="{REPO}/blob/main/labs/potentiostat.py">labs/potentiostat.py</a> and <a href="{REPO}/blob/main/labs/silicon_two_models.py">labs/silicon_two_models.py</a> <span class="why">— the laptop labs of the bonus units</span></li>
<li><a href="{tree('compute')}">compute/</a> <span class="why">— scripts and results behind the computed figures and tables (MACE, SevenNet, ASE)</span></li>
<li><a href="{tree('research')}">research/</a> <span class="why">— research notes behind the deployment section and the "Models in use and why" tables</span></li>
<li><a href="{tree('build')}">build/</a> <span class="why">— course sources: one file per week, figures, appendices, and the page builders</span></li>
<li><a href="{tree('deck')}">deck/</a> <span class="why">— how the course is turned into slides</span></li>
</ul>
</div></section>'''
    page('materials.html', f'Materials · {SITE_TITLE}', crumbs(('index.html', 'Dashboard'), (None, 'Materials')) + mat
         + pager(('references.html', 'References'), None), cur='materials.html')

    # ---- home: the learning dashboard ----
    first = days[0]; main = [d for d in days if d['week'] != BONUS]
    secs = lambda d: [[i, t] for h, i, t in SECTIONS if h in d['html']]
    data = [{'k': d['k'], 'href': slug(d['k']), 'label': d['label'], 'title': d['title'], 'meta': d['meta'],
             'sum': strip(d['sum']), 'secs': secs(d)} for d in days if d['week'] != BONUS]
    first_jump = ''.join(f'<a href="{slug(first["k"])}#{i}">{t}</a>' for i, t in secs(first))
    weekcards = ''
    for n, w in W.items():
        rows = ''.join(f'<li><a class="kd" href="{slug(d["k"])}" data-k="{d["k"]}"><b>{d["num"]}</b><span>{d["title"]}</span>'
                       f'<span class="ks">Open →</span></a></li>' for d in w['days'])
        ks = ','.join(d['k'] for d in w['days'])
        weekcards += (f'<section class="kc wkc" data-ks="{ks}" aria-label="{week(n)[1]}"><div class="wh"><h2><a href="{week(n)[0]}">{week(n)[1]} · {w["name"]}</a></h2>'
                      f'<span class="wcount">0 of {len(w["days"])} done</span></div><div class="wbar"><i></i></div><ol>{rows}</ol>'
                      + ('<p class="note" style="margin:10px 0 0">Optional. Counted apart, so the 20 days alone reach 100%.</p>' if n == BONUS else '') + '</section>')
    s0 = shell.index('<section class="mband" style="padding-top:0" id="start">')
    how = shell[s0: shell.index('</section>', s0) + 10].replace('class="mband" style="padding-top:0" id="start"', 'class="sheet" id="start"')
    C = 314.2
    data_json = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    home = f"""<section class="dash" aria-label="Dashboard">
<div class="hcover">
<figure><img src="assets/cover.svg" width="720" height="560" alt="{COVER_ALT}"><figcaption>Neighbour list within the cutoff, <i>r</i><sub>c</sub> = 5 Å</figcaption></figure>
<div class="ct">
<h1 class="dh1">Machine-learned interatomic potentials: a four-week course</h1>
<p class="dsub">Twenty study days and two field guides, from the potential-energy surface to batteries, catalysts and drugs, with <!--NPROB--> worked problems and <!--NREF--> references. Two bonus units follow the electrons, if you want more. Mark each day as done and this page keeps your place. Your progress is saved in this browser only.</p>
</div>
</div>
<div class="dgrid">
<section class="kc today" id="today" aria-label="Up next">
<p class="tl" id="t-label">Start here · {first['meta']}</p>
<h2 id="t-title"><a href="{slug(first['k'])}">{first['label']}: {first['title']}</a></h2>
<p class="ts" id="t-sum">{strip(first['sum'])}</p>
<nav class="jump" id="t-jump" aria-label="Sections of the next day">{first_jump}</nav>
<a class="kbtn" id="t-btn" href="{slug(first['k'])}">Start {first['label']}</a>
</section>
<section class="kc prog" aria-label="Progress">
<svg width="110" height="110" viewBox="0 0 120 120" role="img" aria-labelledby="ring-title"><title id="ring-title">0 of {len(main)} done, {len(main)} to go</title>
<circle cx="60" cy="60" r="50" fill="none" stroke="var(--bluet)" stroke-width="14"/>
<circle id="ring-fg" class="ring-fg" cx="60" cy="60" r="50" fill="none" stroke="var(--k)" stroke-width="14" stroke-dasharray="0 {C}" stroke-linecap="butt" transform="rotate(-90 60 60)"/>
<text id="ring-pc" x="60" y="67" text-anchor="middle" font-size="22" font-weight="700" fill="currentColor">0%</text></svg>
<div><p class="big" id="pg-big">0 of {len(main)} days</p><p class="small">20 days plus two field guides</p><button type="button" class="linkbtn" id="reset-progress">Clear progress</button></div>
</section>
{weekcards}
<section class="kc resc" aria-label="Resources">
<h2>Resources</h2>
<div>
<a href="learning-schemes.html">Learning schemes: a field guide →</a>
<a href="reaction-conditions.html">Reaction conditions: a field guide →</a>
<a href="appendices.html">Appendices A–F →</a>
<a href="references.html">All <!--NREF--> references →</a>
<a href="materials.html">Slides, labs and source code →</a>
<a href="all.html">The whole course on one page →</a>
</div>
</section>
</div>
</section>
{how}
<script type="application/json" id="course-days">{data_json}</script>
<script src="assets/cover-motion.js" defer></script>"""
    page('index.html', 'MLIP Four-Week Course', home, cur='index.html')

    # ---- check: every link to another page or anchor in the site resolves ----
    ids = {f: set(re.findall(r'\bid="([^"]+)"', doc)) for f, doc in written.items()}
    bad = []
    for f, doc in written.items():
        for h in re.findall(r'href="([^"]+)"', doc):
            if h.startswith(('http', 'mailto:')) or h in ('MLIP-course.pptx', 'all.html') or h.startswith('assets/'):
                continue
            p, _, a = h.partition('#')
            p = p or f
            if p not in written or (a and a not in ids[p]):
                bad.append(f'{f} -> {h}')
    print(f'site: {len(written)} pages in out/site, broken links {len(bad)}', bad[:8])
    assert not bad, 'broken links in the site'
