"""Draw the cover picture: one water molecule and its neighbour list within a 5 A cutoff.

Reads compute/cover_water.json and writes build/cover/:
  cover.svg          homepage panel (build/pages.py copies it to assets/)
  cover-social.png   preview picture shown when a link to the site is shared
  cover-deck.png     title slide (deck/build_deck.js)
Every neighbour inside the cutoff is drawn and joined to the centre; molecules in front of the circle that are not on the
list are left out so that the centre stays visible.

Run: python3 build/cover.py      (needs numpy and the project's playwright; only when the picture changes)
"""
import json, os, subprocess, tempfile
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/build/cover'
CUT, NEAR, CAM = 5.0, 3.4, 26.0      # cutoff, first shell, camera distance (angstrom)
GREEN, NAVY = '#0A3733', '#12142B'   # homepage panel, title slide

rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def load():
    d = json.load(open(f'{ROOT}/compute/cover_water.json'))
    p, L, m = np.array(d['pos']), d['box'], d['centre']
    s = L * np.round((p[:, 0] - p[m, 0]) / L)
    q = p - p[m, 0] - s[:, None]
    shifts = np.stack(np.meshgrid(*[[-1, 0, 1]] * 3), -1).reshape(-1, 3) * L
    q = np.concatenate([q + k for k in shifts]) @ np.array(d['view']).T
    return q, np.linalg.norm(q[:, 0], axis=1)


def draw(bg, W, H, scale, cx, cy=None):
    """Return the picture as SVG text; colours fade towards bg with depth."""
    cy = H / 2 if cy is None else cy
    B = rgb(bg)
    mix = lambda c, t: '#%02x%02x%02x' % tuple(int(round(v)) for v in c * (1 - t) + B * t)
    q, r = load()
    X = q[:, 0]; k = CAM / (CAM - X[:, 2]); sx, sy = cx + X[:, 0] * k * scale, cy - X[:, 1] * k * scale
    seen = (sx > -22) & (sx < W + 22) & (sy > -22) & (sy < H + 22)
    beside = (np.hypot(X[:, 0], X[:, 1]) * k > CUT + .9) | (X[:, 2] < -2)
    keep = seen & ((r < CUT) | ((X[:, 2] > -5.5) & (X[:, 2] < 1.5) & beside))
    items, grads = [], {}

    def at(v):
        s = scale * CAM / (CAM - v[2])
        return cx + v[0] * s, cy - v[1] * s, s

    def ball(v, rad, col, fog):
        x, y, s = at(v); key = (col, round(min(max(fog, 0), .88) * 8) / 8)
        if key not in grads:
            c, f = rgb(col), key[1]
            grads[key] = (f'g{len(grads)}', mix(c * .35 + 165.75, f), mix(c, f), mix(c * .55, f))
        items.append((v[2], f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad * s:.1f}" fill="url(#{grads[key][0]})"/>'))

    def rod(a, b, col, width, fog, depth):
        (x1, y1, s), (x2, y2, _) = at(a), at(b)
        items.append((depth - .02, f'<path d="M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}" stroke="{mix(rgb(col), min(fog, .88))}" stroke-width="{width * s:.1f}" stroke-linecap="round"/>'))

    for w, d in zip(q[keep], r[keep]):
        o = w[0]; deep = max(0, -o[2]) * .045; centre, near, listed = d < .1, d < NEAR, d < CUT
        fog = 0 if centre else .03 + deep if near else .1 + deep if listed else .68 + deep
        for h in w[1:]:
            rod(o, h, '#CFE9E4', .13, fog, min(o[2], h[2])); ball(h, .31, '#EAF6F3', fog)
        ball(o, .66 if centre else .54, '#F2913D' if centre else '#63D6C6' if listed else '#3FA598', fog)
        if listed and not centre:
            rod(np.zeros(3), o * (1 - .45 / d), '#FFC27A', .13 if near else .075, 0 if near else .12 + deep, min(0, o[2]))
    items.sort(key=lambda e: e[0])
    defs = ''.join(f'<radialGradient id="{i}" cx=".36" cy=".32" r=".72"><stop stop-color="{a}"/><stop offset=".45" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>'
                   for i, a, b, c in grads.values())
    ring = (f'<circle cx="{cx:g}" cy="{cy:g}" r="{CUT * CAM / np.sqrt(CAM**2 - CUT**2) * scale:.0f}" fill="#5FD4C4" fill-opacity=".09" stroke="#CFF5ED" '
            'stroke-opacity=".9" stroke-width="1.7" stroke-dasharray="2 6" stroke-linecap="round"/>')
    drawn, true = int(((r > .1) & (r < CUT) & keep).sum()), int(((r > .1) & (r < CUT)).sum())
    assert drawn == true, f'{true - drawn} neighbours fall outside the picture'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="none"><defs>{defs}</defs>' + ''.join(e for z, e in items if z < -5)
            + ring + ''.join(e for z, e in items if z >= -5) + '</svg>'), true


FADE = 'position:absolute;right:0;top:0;height:100%;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 24%)'
SOCIAL = '''<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700&display=block" rel="stylesheet">
<body style="margin:0;width:1200px;height:630px;position:relative;overflow:hidden;background:{bg};color:#fff;font-family:'Plus Jakarta Sans',Helvetica,sans-serif">
<div style="{fade}">{svg}</div><div style="position:absolute;left:64px;top:0;height:630px;width:560px;display:flex;flex-direction:column;justify-content:center">
<div style="font-size:60px;font-weight:700;line-height:1.1;letter-spacing:-.02em">Machine-learned interatomic potentials</div>
<div style="font-size:30px;font-weight:500;margin-top:22px;color:#CFE3DF">A four-week course</div></div></body>'''
DECK = '<!doctype html><body style="margin:0;background:transparent"><div style="width:724px;height:594px;position:relative;-webkit-mask-image:linear-gradient(0deg,transparent 0,#000 20%)"><div style="{fade}">{svg}</div></div></body>'
SHOT = '''const {chromium}=require(process.argv[2]+'/node_modules/playwright');(async()=>{const b=await chromium.launch();
for(const [html,png,w,h,s] of JSON.parse(process.argv[3])){const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:s});await p.goto('file://'+html);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:png,omitBackground:true});}
await b.close()})()'''

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    svg, n = draw(GREEN, 720, 560, 30, 336)
    open(f'{OUT}/cover.svg', 'w').write(svg)
    with tempfile.TemporaryDirectory() as T:
        jobs = []
        for name, page, bg, w, h, s, art in (('cover-social', SOCIAL, GREEN, 1200, 630, 1, (700, 630, 43, 380)), ('cover-deck', DECK, NAVY, 724, 594, 1.5, (724, 594, 44, 390))):
            a = draw(bg, *art)[0].replace('<svg ', f'<svg width="{art[0]}" height="{art[1]}" ', 1)
            open(f'{T}/{name}.html', 'w').write(page.replace('{fade}', FADE).replace('{bg}', bg).replace('{svg}', a))
            jobs.append([f'{T}/{name}.html', f'{OUT}/{name}.png', w, h, s])
        open(f'{T}/shot.js', 'w').write(SHOT)
        subprocess.run(['node', f'{T}/shot.js', ROOT, json.dumps(jobs)], check=True)
    print(f'cover: {n} neighbours within {CUT:g} A;', ', '.join(f'{f} {os.path.getsize(f"{OUT}/{f}") // 1024} KB' for f in sorted(os.listdir(OUT))))
