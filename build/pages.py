"""Build the multi-page course website in out/site/ from the same pieces as the single page.

Called at the end of build/build.py. The single page (out/mlip-course.html) is unchanged and still
feeds the PowerPoint, so the web course and the deck keep one source. Pages written here:

  index.html              overview: title, course map, how to use, links to everything else
  week-1.html … week-4.html   one page per week: its introduction and a card per day
  day-01.html … day-20.html   one page per day, plus learning-schemes.html (end of week 2)
  appendices.html         appendices A–F
  references.html         the full bibliography (appendix G)
  materials.html          slides, labs, worked modules, one-page version, source code
  assets/course.css, assets/course.js   shared styles, data and figure code
"""
import re, os, shutil, html

REPO = 'https://github.com/solusegu/mlip-course'
SITE_TITLE = 'MLIP four-week course'
NAV = [('index.html', 'Overview'), ('week-1.html', 'Week 1'), ('week-2.html', 'Week 2'), ('week-3.html', 'Week 3'),
       ('week-4.html', 'Week 4'), ('references.html', 'References'), ('appendices.html', 'Appendices'),
       ('materials.html', 'Materials')]

SITE_CSS = r'''
/* ---- multi-page site: bar, breadcrumbs, jump links, pager, cards, footer ---- */
html{scroll-padding-top:72px}
.sitebar{position:sticky;top:0;z-index:30;background:color-mix(in srgb,var(--bg) 94%,transparent);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.sitebar .in{max-width:1240px;margin:0 auto;display:flex;align-items:center;gap:20px;min-height:54px}
.sitebar .brand{flex:none;font:500 18px/1.1 Spectral,Georgia,serif;color:var(--ink);text-decoration:none;white-space:nowrap;margin-right:auto}
.sitebar .brand b{color:var(--blue);font-weight:500}
.sitebar .links{display:flex;gap:4px 18px;overflow-x:auto;scrollbar-width:none}
.sitebar .links::-webkit-scrollbar{display:none}
.sitebar .links a{flex:none;font-size:14px;color:var(--soft);text-decoration:none;white-space:nowrap;padding:15px 0 13px;border-bottom:2px solid transparent}
.sitebar .links a:hover,.sitebar .links a:focus-visible{color:var(--ink)}
.sitebar .links a.on{color:var(--blue);border-bottom-color:var(--blue)}
.crumbs{padding:16px max(5vw,16px) 14px;font-size:13.5px;color:var(--soft)}
.crumbs a{color:var(--soft)}.crumbs a:hover{color:var(--blue)}
.crumbs .sep{margin:0 7px;opacity:.6}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:-4px 0 20px}
.jump a{font-size:13.5px;border:1px solid var(--line);border-radius:999px;padding:5px 13px;text-decoration:none;color:var(--ink);background:var(--bg)}
.jump a:hover,.jump a:focus-visible{border-color:var(--blue);color:var(--blue)}
.pager{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;max-width:calc(1240px + 10vw);margin:0 auto;padding:28px max(5vw,16px) 8px}
.pager a{display:block;border:1px solid var(--line);border-radius:12px;padding:12px 16px;text-decoration:none;color:var(--ink);background:var(--panel)}
.pager a:hover,.pager a:focus-visible{border-color:var(--blue)}
.pager a small{display:block;font-size:12.5px;color:var(--soft);margin-bottom:2px}
.pager a span{font:500 18px/1.25 Spectral,Georgia,serif}
.pager .nx{text-align:right;grid-column:2}
.res{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.res a{display:block;border:1px solid var(--line);border-radius:12px;padding:14px 16px;text-decoration:none;color:var(--ink);background:var(--panel)}
.res a:hover,.res a:focus-visible{border-color:var(--blue)}
.res a b{display:block;font:500 21px/1.2 Spectral,Georgia,serif;color:var(--blue);margin-bottom:4px}
.res a span{font-size:14.5px;color:var(--soft)}
.wk h3 a{color:inherit;text-decoration:none}.wk h3 a:hover,.wk h3 a:focus-visible{text-decoration:underline}
.daylist{display:grid;gap:14px}
.dcard{display:grid;grid-template-columns:4.2rem minmax(0,1fr);gap:4px 18px;border:1px solid var(--line);border-radius:12px;padding:16px 18px;background:var(--bg)}
.dcard .dnum{font:500 44px/1 Spectral,Georgia,serif;color:var(--blue);text-decoration:none}
.dcard.app .dnum{color:var(--teal)}.dcard.special .dnum{font-size:30px;padding-top:6px}
.dcard h3{font:500 22px/1.2 Spectral,Georgia,serif;margin:0}
.dcard h3 a{color:var(--ink);text-decoration:none}.dcard h3 a:hover,.dcard h3 a:focus-visible{color:var(--blue)}
.dcard .meta{font-size:13px;color:var(--soft);margin:2px 0 6px}
.dcard p{margin:0;max-width:85ch}
.dcard .jump{margin:10px 0 0}
.mat h2{font:500 clamp(24px,2.6vw,30px)/1.15 Spectral,Georgia,serif;margin:30px 0 10px}

.pageh{font:500 clamp(30px,3.8vw,46px)/1.08 Spectral,Georgia,serif;letter-spacing:-.015em;margin:0 0 8px}
.foot{margin-top:28px;border-top:1px solid var(--line);padding:22px max(5vw,16px) 34px;font-size:14px;color:var(--soft)}
.foot p{margin:0 0 6px}
@media(max-width:1000px){.res{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:820px){.sitebar .in{flex-direction:column;align-items:stretch;gap:0;min-height:0}.sitebar .brand{padding:12px 0 2px}.sitebar .links a{padding:9px 0 9px}html{scroll-padding-top:96px}}
@media(max-width:600px){.res{grid-template-columns:minmax(0,1fr)}.pager{grid-template-columns:minmax(0,1fr)}.pager .nx{grid-column:1}.dcard{grid-template-columns:minmax(0,1fr)}.dcard .dnum{font-size:34px}}
'''


def slug(k):
    return 'learning-schemes.html' if k == 'ls' else f'day-{int(k[1:]):02d}.html'


def strip(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def relink(s):
    """Turn the single page's in-page links into links between the site's pages."""
    s = re.sub(r'href="#d(\d+)"', lambda m: f'href="{slug("d" + m.group(1))}"', s)
    s = s.replace('href="#ls"', 'href="learning-schemes.html"')
    s = s.replace('href="#appx-g"', 'href="references.html"')
    s = re.sub(r'href="#(appx-[a-f])"', r'href="appendices.html#\1"', s)
    s = s.replace('href="#appendix"', 'href="appendices.html"')
    s = re.sub(r'href="#week(\d)"', r'href="week-\1.html"', s)
    s = s.replace('href="#top"', 'href="index.html"').replace('href="#start"', 'href="index.html#start"')
    return s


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

    written = {}

    def page(fname, title, body, cur=None):
        body = fill(relink(body))
        js = '\n'.join(j for k, (_, (c, b, j)) in mods.items() if j.strip() and f'class="pg-{k}"' in body)
        links = ''.join(f'<a href="{h}"' + (' class="on"' if h == cur else '') + (' aria-current="page"' if h == fname else '')
                        + f'>{t}</a>' for h, t in NAV)
        doc = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
               '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
               f'<title>{title}</title>\n<meta name="description" content="{desc}">\n{fonts}\n'
               '<link rel="stylesheet" href="assets/course.css">\n</head>\n<body>\n'
               f'<nav class="sitebar" aria-label="Site"><div class="in"><a class="brand" href="index.html">MLIP <b>four-week course</b></a>'
               f'<div class="links">{links}</div></div></nav>\n<main>\n{body}\n</main>\n'
               '<footer class="foot"><div class="mwrap"><p>Machine-learned interatomic potentials: a four-week course · '
               '<a href="materials.html">Materials</a> · <a href="MLIP-course.pptx">Slides (PowerPoint)</a> · '
               f'<a href="all.html">Whole course on one page</a> · <a href="{REPO}">Source on GitHub</a></p></div></footer>\n'
               '<script src="assets/course.js"></script>\n' + (f'<script>\n{js}\n</script>\n' if js else '') + '</body>\n</html>\n')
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
            d['label'] = 'Learning schemes' if k == 'ls' else f'Day {d["num"]}'
            W[n]['days'].append(d); days.append(d)
    assert len(days) == 21 and [d['k'] for d in days].count('ls') == 1, [d['k'] for d in days]

    SECTIONS = [('<h4>Read</h4>', 'read', 'Readings'), ('<h4>Lab:', 'lab', 'Lab'),
                ('<h4>Problems</h4>', 'problems', 'Problems'), ('<h4>Check yourself</h4>', 'check', 'Self-check')]

    def jumps(d, href=''):
        return ''.join(f'<a href="{href}#{i}">{t}</a>' for h, i, t in SECTIONS if h in d['html'])

    # ---- day pages ----
    for i, d in enumerate(days):
        art = d['html']
        for h, i_, _ in SECTIONS:
            art = art.replace(h, h.replace('<h4>', f'<h4 id="{i_}">'), 1)
        j = jumps(d)
        if j:
            a = art.index('<p class="sum">'); b = art.index('</div>', a) + 6
            art = art[:b] + f'\n<nav class="jump" aria-label="On this page">{j}</nav>' + art[b:]
        prev = (slug(days[i - 1]['k']), f"{days[i - 1]['label']}: {days[i - 1]['title']}") if i else ('week-1.html', 'Week 1: ' + W[1]['name'])
        nxt = (slug(days[i + 1]['k']), f"{days[i + 1]['label']}: {days[i + 1]['title']}") if i + 1 < len(days) else ('references.html', 'References')
        body = crumbs(('index.html', 'Course'), (f'week-{d["week"]}.html', f'Week {d["week"]}'), (None, d['label'])) + art + pager(prev, nxt)
        page(slug(d['k']), f"{d['label']}: {d['title']} · {SITE_TITLE}", body, cur=f'week-{d["week"]}.html')

    # ---- week pages ----
    for n, w in W.items():
        cards = ''
        for d in w['days']:
            extra = ' app' if 'app' in d['cls'] else (' special' if 'special' in d['cls'] else '')
            cards += (f'<article class="dcard{extra}"><a class="dnum" href="{slug(d["k"])}" aria-label="{d["label"]}">{d["num"]}</a><div>'
                      f'<h3><a href="{slug(d["k"])}">{d["title"]}</a></h3><p class="meta">{d["meta"]}</p><p>{d["sum"]}</p>'
                      f'<nav class="jump" aria-label="Sections of {d["label"]}">{jumps(d, slug(d["k"]))}</nav></div></article>')
        prev = (f'week-{n - 1}.html', f'Week {n - 1}: {W[n - 1]["name"]}') if n > 1 else ('index.html', 'Course overview')
        nxt = (f'week-{n + 1}.html', f'Week {n + 1}: {W[n + 1]["name"]}') if n < 4 else ('references.html', 'References')
        body = (crumbs(('index.html', 'Course'), (None, f'Week {n}')) + w['part'].replace('<h2>', '<h1 class="pageh" style="flex-basis:100%">', 1).replace('</h2>', '</h1>', 1)
                + f'<section class="mband"><div class="mwrap"><div class="daylist">{cards}</div></div></section>' + pager(prev, nxt))
        page(f'week-{n}.html', f'Week {n}: {w["name"]} · {SITE_TITLE}', body, cur=f'week-{n}.html')

    # ---- appendices (A–F) and references (G) ----
    g = appx.index('<h3 id="appx-g">')
    toc = ''.join(f'<a href="#{i}">{strip(t)}</a>' for i, t in re.findall(r'<h3 id="(appx-[a-f])">(.*?)</h3>', appx))
    app = appx[:g] + '</div></section>'
    app = app.replace('<h2 ', '<h1 class="pageh" ', 1).replace('</h2>', '</h1>', 1)
    a = app.index('</p>', app.index('</h1>')) + 4
    app = app[:a] + f'\n<nav class="jump" style="margin-top:14px" aria-label="Appendices">{toc}</nav>' + app[a:]
    page('appendices.html', f'Appendices · {SITE_TITLE}', crumbs(('index.html', 'Course'), (None, 'Appendices')) + app
         + pager(('week-4.html', 'Week 4: ' + W[4]['name']), ('references.html', 'References')), cur='appendices.html')

    bib = appx[g:]
    bib = re.sub(r'<h3 id="appx-g">.*?</h3>', '<h1 class="pageh">References</h1>', bib, count=1, flags=re.S)
    bib = bib.replace('Every reference cited on this page, alphabetical.',
                      f'All {nref} references cited in the course, alphabetical. Each day also lists its own readings, with a note on why each one matters.')
    page('references.html', f'References · {SITE_TITLE}', crumbs(('index.html', 'Course'), (None, 'References'))
         + '<section id="references" class="mband appx"><div class="mwrap">' + bib
         + pager(('appendices.html', 'Appendices'), ('materials.html', 'Materials')), cur='references.html')

    # ---- materials ----
    labs = ''.join(f'<tr><td class="n"><a href="{slug(d["k"])}">{d["label"]}</a></td><td><a href="{slug(d["k"])}#lab">{d["lab"]}</a></td>'
                   f'<td>{d["title"]}</td></tr>' for d in days if d['lab'])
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
<div class="scroll"><table class="t"><thead><tr><th>Day</th><th>Lab</th><th>Topic of the day</th></tr></thead><tbody>{labs}</tbody></table></div>
<h2>Worked modules</h2>
<p class="note" style="margin:0 0 10px">Four longer, interactive walk-throughs inside the week 1 days.</p>
<ul class="refs" style="font-size:15px">{modrows}</ul>
<h2>Code and data behind the course</h2>
<ul class="refs" style="font-size:15px">
<li><a href="{tree('compute')}">compute/</a> <span class="why">— scripts and results behind the computed figures and tables (MACE, SevenNet, ASE)</span></li>
<li><a href="{tree('research')}">research/</a> <span class="why">— research notes behind the deployment section and the "Models in use and why" tables</span></li>
<li><a href="{tree('build')}">build/</a> <span class="why">— course sources: one file per week, figures, appendices, and the page builders</span></li>
<li><a href="{tree('deck')}">deck/</a> <span class="why">— how the course is turned into slides</span></li>
</ul>
</div></section>'''
    page('materials.html', f'Materials · {SITE_TITLE}', crumbs(('index.html', 'Course'), (None, 'Materials')) + mat
         + pager(('references.html', 'References'), None), cur='materials.html')

    # ---- home ----
    header = shell[shell.index('<header'): shell.index('</header>') + 9].replace('<!--MAP-->', mp)
    header = re.sub(r'<div class="wk (w(\d))"><span class="k">(Week \d)</span><h3>(.*?)</h3>',
                    r'<div class="wk \1"><span class="k">\3</span><h3><a href="week-\2.html">\4</a></h3>', header)
    s0 = shell.index('<section class="mband" style="padding-top:0" id="start">')
    how = shell[s0: shell.index('</section>', s0) + 10]
    more = f'''<section class="mband" style="padding-top:0" id="more"><div class="mwrap">
<h2 style="font:500 clamp(24px,2.6vw,30px)/1.15 Spectral,Georgia,serif;margin:0 0 14px">Beyond the twenty days</h2>
<div class="res">
<a href="learning-schemes.html"><b>Learning schemes</b><span>A field guide to fine-tuning, distillation, Δ-learning and uncertainty, read alongside days 7–10.</span></a>
<a href="appendices.html"><b>Appendices</b><span>Training data sets, foundation models, software, constants, a glossary and further resources.</span></a>
<a href="references.html"><b>References</b><span>All {nref} references in the course, alphabetical, with DOIs checked against Crossref.</span></a>
<a href="materials.html"><b>Materials</b><span>Slides, a table of every lab, the worked modules, a one-page version and the source code.</span></a>
</div></div></section>'''
    page('index.html', 'MLIP Four-Week Course', header + how + more, cur='index.html')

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
