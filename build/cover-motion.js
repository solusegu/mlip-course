// The moving homepage cover: a water molecule and its neighbour list, with the water in motion and the view turning slowly.
// build/pages.py puts this file and the trajectory (compute/cover_motion.json, as window.COVER_WATER) into assets/cover-motion.js.
// It draws on a canvas over the still picture. The still picture stays for visitors who ask for less motion or have paused it,
// and when this script cannot run. The drawing follows build/cover.py: same camera, colours, sizes and fading with depth.
(() => {
  const box = document.querySelector('.hcover'), fig = box && box.querySelector('figure'), D = window.COVER_WATER; if (!fig || !D) return;
  const N = D.n, L = D.box, ME = D.centre * 27 + 13, W = 720, H = 560, CX = 336, CAM = 26, ZOOM = 30, R = 5, BG = [10, 55, 51], LOOP = 30, KEY = 'mlip-course-cover';
  const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mixn = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };

  // the trajectory: first frame, then steps; and the 27 periodic images, turned to the picture's view
  const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer, q = Int32Array.from(new Int16Array(bytes(D.first))), st = new Int8Array(bytes(D.steps)), traj = [Float32Array.from(q, v => v * D.g)];
  for (let f = 1; f < D.frames; f++) { for (let i = 0; i < q.length; i++) q[i] += st[(f - 1) * q.length + i]; traj.push(Float32Array.from(q, v => v * D.g)); }
  const LAT = []; for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) for (const k of [-1, 0, 1]) LAT.push(D.view.map(r => L * (r[0] * i + r[1] * j + r[2] * k)));

  // forward, slow down, then backward: Newton's equations run equally well both ways, so the loop has no jump
  const swing = t => { const P = LOOP, e = 1.6; let u = t % (2 * P); if (u > P) u = 2 * P - u; return (u < e ? u * u / (2 * e) : u > P - e ? P - e - (P - u) ** 2 / (2 * e) : u - e / 2) / (P - e); };
  const pos = new Float32Array(q.length);
  const water = u => { const x = u * (D.frames - 1), i = Math.min(Math.floor(x), D.frames - 2), t = x - i, a = traj[Math.max(i - 1, 0)], b = traj[i], c = traj[i + 1], d = traj[Math.min(i + 2, D.frames - 1)];
    for (let n = 0; n < pos.length; n++) pos[n] = b[n] + .5 * t * (c[n] - a[n] + t * (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n] + t * (3 * (b[n] - c[n]) + d[n] - a[n]))); };

  // colours fade towards the panel's green in 24 steps; each ball is drawn once per step and reused
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), mix = (c, t) => `rgb(${c.map((v, i) => Math.round(v * (1 - t) + BG[i] * t))})`, lev = f => Math.round(clamp(f, 0, .88) * 24);
  const COL = { focus: hex('#F2913D'), on: hex('#63D6C6'), off: hex('#3FA598'), h: hex('#EAF6F3'), link: hex('#FFC27A'), rod: hex('#CFE9E4') }, cache = {};
  const line = (k, f) => cache['l' + k + lev(f)] || (cache['l' + k + lev(f)] = mix(COL[k], lev(f) / 24));
  const ball = (k, f) => { const key = k + lev(f); if (cache[key]) return cache[key]; const S = 96, c = document.createElement('canvas'), x = c.getContext('2d'), t = lev(f) / 24, g = x.createRadialGradient(.36 * S, .32 * S, 0, .36 * S, .32 * S, .72 * S);
    c.width = c.height = S; g.addColorStop(0, mix(COL[k].map(v => v * .35 + 165.75), t)); g.addColorStop(.45, mix(COL[k], t)); g.addColorStop(1, mix(COL[k].map(v => v * .55), t));
    x.fillStyle = g; x.beginPath(); x.arc(S / 2, S / 2, S / 2 - 1, 0, 7); x.fill(); return cache[key] = c; };

  const cv = document.createElement('canvas'), g = cv.getContext('2d'); cv.setAttribute('aria-hidden', 'true');
  let k = 1, ox = 0, oy = 0, T = 0, last = 0, raf = 0, want = false, seen = true; const born = new Map(), left = new Map();
  const fit = () => { const r = cv.getBoundingClientRect(), p = Math.min(window.devicePixelRatio || 1, 2); if (!r.width) return; cv.width = Math.round(r.width * p); cv.height = Math.round(r.height * p);
    k = Math.max(cv.width / W, cv.height / H); ox = (cv.width - W * k) / 2; oy = (cv.height - H * k) / 2; };

  const draw = () => {
    water(swing(T)); const ang = T * Math.PI / LOOP, ca = Math.cos(ang), sa = Math.sin(ang), items = [], put = (z, f) => items.push([z, f]);
    const at = (x, y, z) => { const m = CAM / (CAM - z) * ZOOM; return [CX + x * m, H / 2 - y * m, m]; }, disc = (x, y, r, c, f, a) => { g.globalAlpha = a; g.drawImage(ball(c, f), x - r, y - r, 2 * r, 2 * r); };
    for (let n = 0; n < N; n++) for (let i = 0; i < 27; i++) {
      const o = n * 9, id = n * 27 + i, S = LAT[i], place = e => { const X = pos[e] + S[0], Z = pos[e + 2] + S[2]; return [ca * X + sa * Z, pos[e + 1] + S[1], ca * Z - sa * X]; };
      const [x, y, z] = place(o); if (z < -6.4 || z > R + .2 || Math.abs(y) > 13.5 || Math.abs(x) > 17) continue;
      const [sx, sy, m] = at(x, y, z); if (sx < -26 || sx > W + 26 || sy < -26 || sy > H + 26) continue;
      const me = id === ME, d = Math.hypot(x, y, z), on = me ? 1 : smooth(R + .1, R - .25, d);                  // on: 1 inside the cutoff, 0 outside
      // molecules outside the cutoff that sit in front of the circle fade away, and close ones in front of the centre turn clear
      const lat = Math.hypot(x, y) * CAM / (CAM - z), aside = Math.max(smooth(R + .5, R + 1.3, lat), smooth(-1.3, -2.4, z)); let a = Math.max(smooth(-6.3, -4.9, z) * smooth(2.2, 1.1, z) * aside, on);
      if (!me && z > 1) a *= mixn(1, .34, smooth(2.1, 1.3, lat) * smooth(1, 1.8, z)); if (a < .02) continue;
      const deep = Math.max(0, -z) * .045, near = smooth(3.75, 3.2, d), fog = me ? 0 : mixn(.68, mixn(.1, .03, near), on) + deep, rod = a * smooth(.35, .95, a);
      if (on > .5 && !me) { if (!born.has(id)) born.set(id, T - (left.has(id) ? left.get(id) : -99) < 5 ? -1 : T); } else if (on < .3 && born.delete(id)) left.set(id, T);
      const pop = born.has(id) && born.get(id) > .3 ? 1 - smooth(0, .9, T - born.get(id)) : 0;                       // a short halo when a molecule joins the list
      for (const e of [o + 3, o + 6]) { const [hx, hy, hz] = place(e), [px, py, pm] = at(hx, hy, hz);
        if (rod > .02) put(Math.min(z, hz) - .02, () => { g.globalAlpha = rod; g.strokeStyle = line('rod', fog); g.lineWidth = .13 * m; g.beginPath(); g.moveTo(sx, sy); g.lineTo(px, py); g.stroke(); });
        put(hz, () => disc(px, py, .31 * pm, 'h', fog, a)); }
      put(z, () => { const r = (me ? .66 : .54) * m; if (pop > .02) { g.globalAlpha = pop * .38; g.fillStyle = '#BFF5EA'; g.beginPath(); g.arc(sx, sy, r * (1.3 + .45 * (1 - pop)), 0, 7); g.fill(); }
        if (me) disc(sx, sy, r, 'focus', 0, 1); else { if (on < .98) disc(sx, sy, r, 'off', fog, a); if (on > .02) disc(sx, sy, r, 'on', fog, a * on); } });
      if (!me && on > .01) { const t = 1 - .45 / d, B = at(x * t, y * t, z * t); put(Math.min(0, z) - .02, () => { g.globalAlpha = on * (z > 1 ? a : 1); g.strokeStyle = line('link', (deep + .12) * (1 - near)); g.lineWidth = mixn(.075, .13, near) * ZOOM; g.beginPath(); g.moveTo(CX, H / 2); g.lineTo(B[0], B[1]); g.stroke(); }); }
    }
    items.sort((a, b) => a[0] - b[0]); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(k, 0, 0, k, ox, oy); g.lineCap = 'round';
    let i = 0; for (; i < items.length && items[i][0] < -5; i++) items[i][1]();
    g.globalAlpha = 1; g.beginPath(); g.arc(CX, H / 2, R * CAM / Math.sqrt(CAM * CAM - R * R) * ZOOM, 0, 7); g.fillStyle = 'rgba(95,212,196,.09)'; g.fill(); g.strokeStyle = 'rgba(207,245,237,.9)'; g.lineWidth = 1.7; g.setLineDash([2, 6]); g.stroke(); g.setLineDash([]);
    for (; i < items.length; i++) items[i][1](); g.globalAlpha = 1;
  };

  // 30 frames a second is smooth at this speed and saves battery; nothing runs while the picture is off screen or paused
  const frame = now => { raf = 0; if (!want || !seen) return; raf = requestAnimationFrame(frame); if (now - last < 27) return; T += clamp((now - last) / 1000, 0, .1); last = now; draw(); };
  const wake = () => { if (want && seen && !raf) { last = performance.now(); raf = requestAnimationFrame(frame); } };
  const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'cvp';
  btn.innerHTML = '<svg viewBox="0 0 32 32" aria-hidden="true"><path class="pa" d="M11 10h3.4v12H11zM17.6 10H21v12h-3.4z"/><path class="pl" d="M12.5 9.5v13l10-6.5z"/></svg>';
  const set = p => { want = p; if (p) box.classList.add('live'); btn.classList.toggle('off', !p); btn.setAttribute('aria-label', p ? 'Pause the animation' : 'Play the animation'); wake(); };
  btn.onclick = () => { set(!want); try { localStorage.setItem(KEY, want ? 'play' : 'pause'); } catch (e) {} };
  let saved = null; try { saved = localStorage.getItem(KEY); } catch (e) {}
  fig.append(cv, btn); box.classList.add('can'); fit(); draw();
  if (window.ResizeObserver) new ResizeObserver(() => { fit(); draw(); }).observe(cv); else addEventListener('resize', () => { fit(); draw(); });
  if (window.IntersectionObserver) new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; wake(); }).observe(cv);
  set(saved ? saved === 'play' : !(window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches));
})();
