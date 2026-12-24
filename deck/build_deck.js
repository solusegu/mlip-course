// Builds the PowerPoint version of the MLIP course from blocks.json (extracted from the course page).
const pptxgen = require('pptxgenjs');
const fs = require('fs');
const path = require('path');
const { applyTheme } = require('./theme.js');
const D = __dirname;
const B = JSON.parse(fs.readFileSync(path.join(D, 'blocks.json'), 'utf8'));
const OUT = process.argv[2] || path.join(D, 'MLIP-course.pptx');

const THEME = {
  name: 'MLIP Course',
  headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1: '14110F', lt1: 'FFFFFF', dk2: '12142B', lt2: 'F3F4F8', accent1: '1D2BD8', accent2: 'C2410C', accent3: '0F766E',
            accent4: '55595F', accent5: 'E6E8FC', accent6: 'FBE9DF', hlink: '1D2BD8', folHlink: '6D28D9' },
};
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'Machine-learned interatomic potentials: a four-week course';
pres.subject = 'MLIP course';
const C = pres.SchemeColor;
const HEX = THEME.colors;
const COLMAP = { '1D2BD8': C.accent1, 'C2410C': C.accent2, '0F766E': C.accent3, '55595F': C.accent4, '14110F': C.text1 };
const SW = 13.333, X0 = 0.6, XW = 12.133, Y0 = 1.55, Y1 = 6.85, CH = Y1 - Y0;
const LX = 0.6, LW = 5.95, RX = 6.85, RW = 5.883; // two columns
const BAND = 2.95;                                      // height of the navy band on a day opener; its picture is twice as wide
const FOOT = 'Machine-learned interatomic potentials · a four-week course';
const MAJ = '+mj-lt', MONO = 'Courier New';

// ---------- layouts ----------
pres.defineSlideMaster({ title: 'COVER', background: { color: HEX.dk2 },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 0.6, w: 6.3, h: 2.1, fontSize: 38, bold: true, color: C.background1, valign: 'bottom', align: 'left' }, text: '' } }] });
pres.defineSlideMaster({ title: 'DIVIDER', background: { color: HEX.dk2 },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 1.55, w: 6.4, h: 2.4, fontSize: 40, bold: true, color: C.background1, valign: 'top', align: 'left' }, text: '' } },
            { text: { text: FOOT, options: { x: 0.8, y: 7.0, w: 9, h: 0.3, fontSize: 10, color: C.accent5 } } }],
  slideNumber: { x: 12.23, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5 } });
pres.defineSlideMaster({ title: 'DAY', background: { color: HEX.lt1 },
  objects: [{ rect: { x: 0, y: 0, w: SW, h: BAND, fill: { color: C.text2 } } },
            { placeholder: { options: { name: 'title', type: 'title', x: 2.1, y: 0.3, w: 5.3, h: 1.75, fontSize: 26, bold: true, color: C.background1, valign: 'bottom', align: 'left' }, text: '' } },
            { text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 9, h: 0.3, fontSize: 10, color: C.accent4 } } }],
  slideNumber: { x: 12.23, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4 } });
pres.defineSlideMaster({ title: 'CONTENT', background: { color: HEX.lt1 },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.5, w: 11.25, h: 0.95, fontSize: 30, bold: true, color: C.text1, valign: 'top', align: 'left' }, text: '' } },
            { text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 9, h: 0.3, fontSize: 10, color: C.accent4 } } }],
  slideNumber: { x: 12.23, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4 } });

// ---------- text helpers ----------
const rtext = rs => (rs || []).map(r => r.text || ' ').join('');
function toRuns(runs, base) {
  const out = [];
  for (const r of runs || []) {
    if (r.br) { out.push({ text: ' ', options: { ...base } }); continue; }
    const o = { ...base };
    if (r.b) o.bold = true; if (r.i) o.italic = true; if (r.sub) o.subscript = true; if (r.sup) o.superscript = true;
    if (r.code) o.fontFace = MONO;
    if (r.color && COLMAP[r.color]) o.color = COLMAP[r.color];
    if (r.url) o.hyperlink = { url: r.url };
    out.push({ text: r.text, options: o });
  }
  if (!out.length) out.push({ text: ' ', options: { ...base } });
  return out;
}
const EMW = { body: 0.5, head: 0.56, mono: 0.61, ref: 0.54 };
function cpl(p, w) { const cw = p.size / 72 * EMW[p.font || 'body']; return Math.max(8, Math.floor((w - 0.16 - (p.bullet ? 0.32 : 0) - (p.indent || 0)) / cw)); }
function lines(p, w) { const c = cpl(p, w); const t = p.font === 'mono' ? p.text : rtext(p.runs); return t.split('\n').reduce((s, l) => s + Math.max(1, Math.ceil(l.length / c)), 0); }
function ph(p, w) { return lines(p, w) * p.size / 72 * 1.2 + ((p.after || 0) + (p.before || 0)) / 72; }
// paragraph factories
const P = (runs, o = {}) => ({ runs, size: 15, after: 7, ...o });
const SUBH = (runs, o = {}) => ({ runs: runs.map(r => ({ ...r, b: 1 })), size: 16, color: C.accent1, before: 4, after: 4, font: 'body', isHead: true, ...o });
function splitPara(p, w, availH) {
  const lh = p.size / 72 * 1.2; const n = Math.floor((availH - ((p.after || 0) + (p.before || 0)) / 72) / lh);
  if (n < 2) return null;
  const limit = Math.floor(n * cpl(p, w) * 0.92); let acc = 0; const head = [], tail = [];
  for (const r of p.runs) {
    const t = r.text || '';
    if (tail.length || acc >= limit) { tail.push(r); continue; }
    if (acc + t.length <= limit) { head.push(r); acc += t.length; continue; }
    const cut = t.lastIndexOf(' ', limit - acc); if (cut <= 0) { tail.push(r); continue; }
    head.push({ ...r, text: t.slice(0, cut) }); tail.push({ ...r, text: t.slice(cut + 1) }); acc = limit;
  }
  if (!head.length || !tail.length) return null;
  return [{ ...p, runs: head, after: 2 }, { ...p, runs: tail, bullet: false, numbered: false, indent: p.bullet ? 0.32 : (p.indent || 0), before: 0 }];
}
function splitPC(runs) {
  const idx = runs.map((r, k) => (r.b && /^(Strong|Watch)$/.test((r.text || '').trim())) ? k : -1).filter(k => k >= 0);
  if (!idx.length) return null;
  const out = []; if (idx[0] > 0) out.push(runs.slice(0, idx[0]));
  idx.forEach((k, j) => { const seg = runs.slice(k, j + 1 < idx.length ? idx[j + 1] : runs.length).map(r => ({ ...r })); seg[0].text = seg[0].text.trim() + ': '; if (seg[1] && seg[1].text) seg[1].text = seg[1].text.replace(/^\s+/, ''); out.push(seg); });
  return out;
}
function blockToParas(b) {
  if (b.t === 'p') { const sp = splitPC(b.runs); if (sp) return sp.map(r => P(r, { after: 5 })); }
  switch (b.t) {
    case 'p': return [P(b.runs)];
    case 'note': return [P(b.runs, { size: 12, color: C.accent4, after: 6 })];
    case 'eq': return [P(b.runs, { size: 17, font: 'head', fontFace: MAJ, italic: true, indent: 0.3, after: 8, before: 2 })];
    case 'h': return [SUBH(b.runs)];
    case 'list': return b.items.map((it, k) => P(it, { bullet: true, numbered: b.ordered, size: 15, after: 5 }));
    case 'code': return [{ font: 'mono', text: b.text, size: 11, kind: 'code', after: 6 }];
    case 'stats': return [P(b.items.map((s, k) => [{ text: (k ? '   ·   ' : '') }, { text: s.n + ' ', b: 1 }, ...s.label]).flat(), { size: 15 })];
    default: return [];
  }
}
// render a column of items (paras and code blocks) at x,y,w; returns used height
function renderColumn(slide, items, x, y, w) {
  let cy = y; let buf = [];
  const flush = () => {
    if (!buf.length) return; const h = buf.reduce((s, p) => s + ph(p, w), 0) + 0.12;
    const objs = []; buf.forEach((p, i) => {
      const base = { fontSize: p.size, color: p.color || C.text1 };
      if (p.fontFace) base.fontFace = p.fontFace; if (p.italic) base.italic = true; if (p.bold) base.bold = true;
      const rs = toRuns(p.runs, base);
      const f0 = rs[0].options; if (p.after) f0.paraSpaceAfter = p.after; if (p.before) f0.paraSpaceBefore = p.before;
      if (p.bullet) f0.bullet = p.numbered ? { type: 'number' } : { indent: 18 };
      if (i < buf.length - 1) rs[rs.length - 1].options.breakLine = true; objs.push(...rs);
    });
    slide.addText(objs, { x, y: cy, w, h, valign: 'top', margin: [4, 6, 4, 6], isTextBox: true, fit: 'none' });
    cy += h; buf = [];
  };
  for (const it of items) {
    if (it.kind === 'code') {
      flush(); const h = ph(it, w) + 0.16;
      slide.addText(it.text, { x, y: cy, w, h, fontFace: MONO, fontSize: it.size, color: C.text1, fill: { color: C.background2 }, valign: 'top', margin: [5, 8, 5, 8], isTextBox: true, objectName: 'Code' });
      cy += h + 0.12;
    } else buf.push(it);
  }
  flush(); return cy - y;
}
// fill a column of height H from queue (mutates queue); returns items placed
function takeColumn(queue, w, H) {
  const out = []; let used = 0.12;
  while (queue.length) {
    const it = queue[0]; const h = it.kind === 'code' ? ph(it, w) + 0.28 : ph(it, w);
    if (used + h <= H) { out.push(queue.shift()); used += h; continue; }
    if (it.noSplit && out.length) break;
    if (it.kind !== 'code') { const sp = splitPara(it, w, H - used); if (sp && (out.length || true)) { out.push(sp[0]); queue[0] = sp[1]; } else if (!out.length) { out.push(queue.shift()); } }
    else if (!out.length) { // split long code by lines
      const lh = it.size / 72 * 1.2; const n = Math.max(4, Math.floor((H - 0.3) / lh)); const L = it.text.split('\n');
      if (L.length > n) { out.push({ ...it, text: L.slice(0, n).join('\n') }); queue[0] = { ...it, text: L.slice(n).join('\n') }; } else out.push(queue.shift());
    }
    break;
  }
  while (out.length > 1 && out[out.length - 1].isHead && queue.length) queue.unshift(out.pop());
  return out;
}

// ---------- slide helpers ----------
let kicker = '', badge = null, section = '';
function addSection(title) { section = title; pres.addSection({ title }); }
function newSlide(master = 'CONTENT') { return pres.addSlide({ masterName: master, sectionTitle: section }); }
function contentSlide(title, opts = {}) {
  const s = newSlide('CONTENT');
  const t = title.length > 92 ? [{ text: title, options: { fontSize: 24 } }] : title;
  s.addText(t, { placeholder: 'title', align: 'left' });
  if (kicker) s.addText(kicker, { x: 0.6, y: 0.16, w: 11.2, h: 0.34, fontSize: 12, bold: true, color: badge ? badge.color : C.accent1, margin: 0, isTextBox: true, objectName: 'Kicker' });
  if (badge) {
    s.addShape(pres.shapes.OVAL, { x: 12.0, y: 0.42, w: 0.74, h: 0.74, fill: { color: badge.color }, line: { color: badge.color }, objectName: 'Day badge' });
    s.addText(badge.text, { x: 12.0, y: 0.42, w: 0.74, h: 0.74, fontFace: MAJ, fontSize: badge.text.length > 2 ? 15 : 20, bold: true, color: C.background1, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
  }
  return s;
}
const imgDims = f => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
function imgPath(shot) { return path.join(D, 'img', shot + '.png'); }
function fitBox(aspect, w, h) { let iw = w, ih = w / aspect; if (ih > h) { ih = h; iw = h * aspect; } return [iw, ih]; }
function capParas(cap, size = 12) { return cap && cap.length ? [P(cap, { size, color: C.accent4, after: 0 })] : []; }

// a visual: {t:'fig'|'vis', shot, cap, alt} or {t:'table'}
function placeImage(slide, v, x, y, w, h, align = 'center') {
  const f = v.file || imgPath(v.shot); const [pw, phh] = imgDims(f); const asp = pw / phh;
  const [iw, ih] = fitBox(asp, w, h); const ix = align === 'left' ? x : x + (w - iw) / 2;
  slide.addImage({ path: f, x: ix, y, w: iw, h: ih, altText: v.alt || rtext(v.cap).slice(0, 250) || 'Figure', objectName: v.name ? 'Figure ' + v.name : 'Diagram' });
  return [iw, ih];
}
function visInColumn(slide, v, x, y, w, h) { // image + caption under it, inside a column box
  const cap = capParas(v.cap, 11.5); const capH = cap.length ? ph(cap[0], w) + 0.15 : 0;
  const [iw, ih] = placeImage(slide, v, x, y, w, h - capH);
  if (cap.length) renderColumn(slide, cap, x, y + ih + 0.08, w);
  if (v.alt) slide.addNotes('Figure description: ' + v.alt);
  return ih + capH;
}
function visAspect(v) { const [w, h] = imgDims(v.file || imgPath(v.shot)); return w / h; }

// table slides (paginated by rows)
function tableSlides(title, tb, note, lead) {
  const leadH = lead && lead.length ? lead.reduce((a, p) => a + ph(p, XW), 0) + 0.2 : 0;
  const cols = Math.max((tb.head || []).length, ...tb.rows.map(r => r.length));
  const lens = [...Array(cols)].map((_, c) => Math.max(6, ...[tb.head || [], ...tb.rows].map(r => Math.min(70, rtext(r[c]).length))));
  const tot = lens.reduce((a, b) => a + b, 0); let colW = lens.map(l => Math.max(1.0, XW * l / tot)); const sc = XW / colW.reduce((a, b) => a + b, 0); colW = colW.map(c => c * sc);
  const fs_ = cols >= 6 ? 11 : 12; const rowH = r => Math.max(...r.map((c, k) => Math.ceil(rtext(c).length / Math.max(6, Math.floor((colW[k] - 0.15) / (fs_ / 72 * 0.5))))), 1) * fs_ / 72 * 1.22 + 0.14;
  const head = tb.head ? tb.head.map(c => ({ text: toRuns(c, { bold: true, color: C.text1, fontSize: fs_ }), options: { fill: { color: C.accent5 } } })) : null;
  let page = [], used = (head ? rowH(tb.head) : 0) + leadH, first = true; const pages = [];
  for (const r of tb.rows) { const h = rowH(r); if (page.length && used + h > CH - 0.25) { pages.push(page); page = []; used = head ? rowH(tb.head) : 0; } page.push(r); used += h; }
  if (page.length) pages.push(page);
  let lastS = null, lastEnd = Y0;
  pages.forEach((pg, k) => {
    const s = contentSlide(title + (k ? ' (continued)' : '')); lastS = s;
    let ty = Y0; if (!k && leadH) { renderColumn(s, lead, X0, Y0, XW); ty = Y0 + leadH; }
    const rows = []; if (head) rows.push(head);
    pg.forEach(r => rows.push([...Array(cols)].map((_, c) => ({ text: toRuns(r[c] || [], { fontSize: fs_, color: C.text1 }) }))));
    s.addTable(rows, { x: X0, y: ty, w: XW, colW, fontSize: fs_, valign: 'top', margin: [3, 5, 3, 5], border: { type: 'solid', pt: 0.75, color: 'D5D8E0' }, objectName: 'Table' });
    lastEnd = ty + (head ? rowH(tb.head) : 0) + pg.reduce((a, r) => a + rowH(r), 0);
    if (note && k === pages.length - 1) { const est = (head ? rowH(tb.head) : 0) + pg.reduce((a, r) => a + rowH(r), 0); if (ty + est + 0.5 < Y1) renderColumn(s, [P(note, { size: 12, color: C.accent4 })], X0, ty + est + 0.15, XW); }
  });
  if (tb.after && tb.after.length) { // notes that follow the table: under it if they fit, else on the next slide
    const q = tb.after.slice(); const need = q.reduce((a, p) => a + ph(p, XW), 0) + 0.15;
    if (lastS && lastEnd + need < Y1) renderColumn(lastS, q, X0, lastEnd + 0.15, XW);
    else { const big = q.map(p => ({ ...p, size: 16, after: 10 })); while (big.length) { const s = contentSlide(title + ' (continued)'); renderColumn(s, takeColumn(big, XW, CH), X0, Y0, XW); } }
  }
}

// ---------- topic renderer ----------
// topic: {title, paras:[], vis:[], bands:[], tables:[], galleries:[], cards:[]}
const chars = ps => ps.reduce((a, p) => a + (p.kind === 'code' ? 1e4 : rtext(p.runs).length), 0);
function renderTopic(tp) {
  let lead = null;
  if (!tp.vis.length && !tp.bands.length && (tp.tables.length || tp.galleries.length || tp.cards.length) && chars(tp.paras) < 430) { lead = tp.paras; tp = { ...tp, paras: [] }; }
  const q = tp.paras.slice(); const vis = tp.vis.slice(); const bands = tp.bands.slice();
  let first = true; const T = () => tp.title + (first ? '' : ' (continued)');
  let guard = 0;
  while ((q.length || vis.length || bands.length) && guard++ < 60) {
    const s = contentSlide(T()); let y = Y0;
    // bands (wide visuals, stats) on top
    while (bands.length) {
      const bd = bands[0];
      if (bd.t === 'stats') { const h = 1.25; if (y + h > Y1 - 1.0 && y > Y0) break; statsBand(s, bd, y); y += h + 0.2; bands.shift(); continue; }
      const asp = visAspect(bd); let ih = Math.min(XW / asp, 2.3); if (y > Y0 && y + ih > Y1 - 1.2) break;
      const [iw, hh] = placeImage(s, bd, X0, y, XW, ih); if (bd.alt) s.addNotes('Figure description: ' + bd.alt); y += hh + 0.18;
      if (bd.cap && bd.cap.length) { y += renderColumn(s, capParas(bd.cap, 11.5), X0, y, XW) + 0.05; }
      bands.shift();
    }
    const H = Y1 - y;
    if (vis.length && H > 2.6) {
      const v = vis.shift(); const asp = visAspect(v);
      if (q.length) { // text left, visual right
        const L = takeColumn(q, LW, H); renderColumn(s, L, LX, y, LW);
        visInColumn(s, v, RX, y, RW, H);
      } else { // visual alone: big image left, caption right
        const cap = capParas(v.cap, 13);
        const iwMax = asp > 1.25 ? 8.2 : 6.6; const [iw, ih] = fitBox(asp, iwMax, H);
        placeImage(s, v, X0, y, iw, ih, 'left'); if (v.alt) s.addNotes('Figure description: ' + v.alt);
        if (cap.length) renderColumn(s, cap, X0 + iw + 0.35, y, XW - iw - 0.35);
      }
    } else if (q.length) { // two text columns
      const L = takeColumn(q, LW, H); renderColumn(s, L, LX, y, LW);
      if (q.length) { const R = takeColumn(q, RW, H); renderColumn(s, R, RX, y, RW); }
    }
    first = false;
  }
  for (const v of tp.wides) {
    const s = contentSlide(tp.title); const cap = capParas(v.cap, 12); const capH = cap.length ? ph(cap[0], XW) + 0.1 : 0;
    const [iw, ih] = placeImage(s, v, X0, Y0, XW, CH - capH); if (cap.length) renderColumn(s, cap, X0, Y0 + ih + 0.1, XW);
    if (v.alt) s.addNotes('Figure description: ' + v.alt);
  }
  let used = false; const takeLead = () => { if (used || !lead || !lead.length) return null; used = true; return lead; };
  for (const g of tp.galleries) gallerySlides(tp.title, g, takeLead());
  if (tp.cards.length) { const save = kicker; kicker = kicker + ' · ' + tp.title; const fam = takeLead(); for (const c of tp.cards) cardSlide(c, fam); kicker = save; }
  tp.tables.forEach((t, k) => tableSlides(tp.title, t, t.note, k === 0 ? takeLead() : null));
  if (lead && lead.length && !used) { const s = contentSlide(tp.title); renderColumn(s, takeColumn(lead.slice(), XW, CH), X0, Y0, XW); }
}
function statsBand(s, bd, y) {
  const n = bd.items.length; const w = (XW - (n - 1) * 0.3) / n;
  bd.items.forEach((it, k) => {
    const x = X0 + k * (w + 0.3);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 1.25, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: 'Stat card' });
    s.addText(it.n, { x: x + 0.15, y: y + 0.08, w: w - 0.3, h: 0.65, fontFace: MAJ, fontSize: 30, bold: true, color: C.accent1, margin: 0, valign: 'bottom', isTextBox: true });
    s.addText(toRuns(it.label, { fontSize: 13, color: C.accent4 }), { x: x + 0.15, y: y + 0.75, w: w - 0.3, h: 0.45, margin: 0, valign: 'top', isTextBox: true });
  });
}
function gallerySlides(title, units, lead) {
  for (let i = 0; i < units.length; i += 5) {
    const grp = units.slice(i, i + 5); const n = grp.length; const gap = 0.25; const w = (XW - (n - 1) * gap) / n;
    const s = contentSlide(title + (i ? ' (continued)' : ''));
    let gy = Y0; if (!i && lead && lead.length) { gy += renderColumn(s, lead.map(p => ({ ...p, size: Math.min(p.size, 15) })), X0, Y0, XW) + 0.1; }
    const unitParas = u => [SUBH(u.head || [], { size: 14, color: C.text1 }), ...u.blocks.flatMap(blockToParas).map(p => ({ ...p, size: p.kind === 'code' ? 10 : Math.min(p.size, 12.5), indent: 0, after: 3 }))];
    const textH = Math.max(...grp.map(u => unitParas(u).reduce((a, p) => a + ph(p, w), 0) + 0.15));
    const maxIh = Math.max(1.2, Math.min(...grp.map(u => w / (u.vis.pw / u.vis.ph)), 3.2, Y1 - gy - textH - 0.15));
    grp.forEach((u, k) => {
      const x = X0 + k * (w + gap);
      const [iw, ih] = placeImage(s, { shot: u.vis.shot, alt: u.vis.alt || rtext(u.head) }, x, gy, w, maxIh);
      renderColumn(s, unitParas(u), x, gy + maxIh + 0.12, w);
    });
  }
}
function cardSlide(u, fam) {
  const s = contentSlide(rtext(u.head));
  let y = Y0; const iw = 5.6;
  const [w, h] = placeImage(s, { shot: u.vis.shot, alt: u.vis.alt || rtext(u.head) }, LX, y, iw, 3.6, 'left');
  const paras = u.blocks.flatMap(blockToParas).map(p => ({ ...p, size: p.kind === 'code' ? 10.5 : (p.font === 'head' ? 15 : Math.min(p.size, 14)) }));
  // year line under the image, the rest on the right
  const yr = paras.length && rtext(paras[0].runs).length < 90 ? [paras.shift()] : [];
  let fy = y + h + 0.12;
  if (yr.length) fy += renderColumn(s, yr.map(p => ({ ...p, size: 13, color: C.accent4 })), LX, fy, iw) + 0.1;
  if (fam && fam.length) { const fp = fam.map((p, k) => ({ ...p, size: 13, color: k ? C.accent4 : C.text1, bold: !k, after: 3 })); if (fy + fp.reduce((a, p) => a + ph(p, iw), 0) < Y1) renderColumn(s, fp, LX, fy, iw); }
  const q = paras.slice(); const R = takeColumn(q, 6.3, CH); renderColumn(s, R, 6.45, Y0, 6.28);
  if (q.length) { const s2 = contentSlide(rtext(u.head) + ' (continued)'); const L = takeColumn(q, LW, CH); renderColumn(s2, L, LX, Y0, LW); if (q.length) renderColumn(s2, takeColumn(q, RW, CH), RX, Y0, RW); }
}

// ---------- special slides ----------
function refsSlides(title, items, startNo = 1, lead = null) {
  const linkTail = (cite, url) => {
    const rs = cite.map(r => ({ ...r, url: undefined })); if (!url) return rs;
    if (rs.length > 1) return rs.map((r, k) => k ? { ...r, url } : r);
    const t = rs[0].text || ''; const cut = Math.max(t.lastIndexOf(', '), t.lastIndexOf(' ('));
    if (cut > 0 && t.length - cut < 60) return [{ ...rs[0], text: t.slice(0, cut + 1) }, { ...rs[0], text: t.slice(cut + 1), url }];
    return [{ ...rs[0], url }];
  };
  const paras = items.map((it, k) => P([{ text: (startNo + k) + '. ', b: 1 }, ...linkTail(it.cite, it.url), ...(it.why && it.why.length ? [{ text: ' ' }, ...it.why] : [])], { size: 12.5, after: 6, font: 'ref', noSplit: true }));
  const q = paras.slice(); let first = true;
  while (q.length) {
    const s = contentSlide(title + (first ? '' : ' (continued)'));
    let y = Y0; if (first && lead && lead.length) y += renderColumn(s, lead, X0, Y0, XW) + 0.1;
    const L = takeColumn(q, LW, Y1 - y); renderColumn(s, L, LX, y, LW);
    if (q.length) renderColumn(s, takeColumn(q, RW, Y1 - y), RX, y, RW);
    first = false;
  }
}
function labSlides(b) {
  const steps = b.steps.map(r => P(r, { bullet: true, numbered: true, size: 15, after: 6 }));
  const extra = (b.extra || []).map(r => P(r, { size: 14 }));
  const code = b.code.map(t => ({ font: 'mono', text: t, size: 10.5, kind: 'code', after: 6 }));
  const codeH = code.reduce((s, c) => s + ph(c, RW) + 0.3, 0);
  const s = contentSlide(b.title);
  const q = [...steps, ...extra];
  if (code.length && codeH <= CH) {
    renderColumn(s, takeColumn(q, LW, CH), LX, Y0, LW); renderColumn(s, code, RX, Y0, RW);
    if (q.length) { const s2 = contentSlide(b.title + ' (continued)'); renderColumn(s2, takeColumn(q, XW, CH), X0, Y0, XW); }
  } else {
    renderColumn(s, takeColumn(q, LW, CH), LX, Y0, LW); if (q.length) renderColumn(s, takeColumn(q, RW, CH), RX, Y0, RW);
    if (code.length) { const cq = code.slice(); while (cq.length) { const s2 = contentSlide(b.title + ': code'); renderColumn(s2, takeColumn(cq, LW, CH), LX, Y0, LW); if (cq.length) renderColumn(s2, takeColumn(cq, RW, CH), RX, Y0, RW); } }
  }
}
function problemSlides(pr) {
  let qsize = 17; let qparas = [P(pr.q, { size: qsize })]; if (ph(qparas[0], 5.6) > CH - 0.4) qparas = [P(pr.q, { size: 15 })];
  const sol = pr.sol.map(r => P(r, { size: 14.5, after: 8 }));
  const SX = 6.55, SWD = 6.18;
  const q = sol.slice(); let first = true;
  while (first || q.length) {
    const s = contentSlide('Problem ' + pr.num + (first ? '' : ' (solution continued)'));
    if (first) {
      renderColumn(s, qparas, LX, Y0, 5.65);
      s.addText('Try it before reading the solution.', { x: LX, y: Y1 - 0.45, w: 5.6, h: 0.35, fontSize: 12, italic: true, color: C.accent4, margin: 0, isTextBox: true });
    }
    const avail = CH - 0.55; const take = takeColumn(q, SWD - 0.3, avail);
    const h = take.reduce((a, p) => a + ph(p, SWD - 0.3), 0) + 0.7;
    const x = first ? SX : X0, w = first ? SWD : XW;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: Y0, w, h: Math.min(h, CH), rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: 'Solution card' });
    s.addText('Solution', { x: x + 0.2, y: Y0 + 0.12, w: 3, h: 0.35, fontSize: 14, bold: true, color: C.accent1, margin: 0, isTextBox: true });
    renderColumn(s, take, x + 0.12, Y0 + 0.5, w - 0.3);
    first = false;
  }
}
function checkSlide(b) {
  const s = contentSlide(b.title || 'Check yourself');
  const items = b.items.slice(); const deliv = items.findIndex(r => /deliverable/i.test(rtext(r)) && r[0] && r[0].b);
  let dv = null; if (deliv >= 0) dv = items.splice(deliv, 1)[0];
  renderColumn(s, items.map(r => P(r, { bullet: true, size: 17, after: 10 })), LX, Y0, dv ? 6.9 : XW);
  if (dv) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.85, y: Y0, w: 4.88, h: 2.9, rectRadius: 0.1, fill: { color: badge ? (badge.tint) : C.accent5 }, line: { color: badge ? badge.tint : C.accent5 }, objectName: 'Deliverable' });
    const head = dv[0]; const rest = dv.slice(1);
    s.addText(rtext([head]).replace(/:\s*$/, ''), { x: 8.1, y: Y0 + 0.2, w: 4.4, h: 0.5, fontSize: 17, bold: true, color: badge ? badge.color : C.accent1, margin: 0, isTextBox: true });
    renderColumn(s, [P(rest, { size: 15 })], 8.0, Y0 + 0.75, 4.6);
  }
}
const GUIDES = { LS: ['Learning schemes', 'end of Week 2'], RC: ['Reaction conditions', 'after Day 18'], B1: ['Bonus B1', 'optional, after Day 20'], B2: ['Bonus B2', 'optional, after Day 20'] };   // field guides between the days
const PALT = JSON.parse(fs.readFileSync(path.join(D, '..', 'build', 'pictures', 'alt.json'), 'utf8'));
function addPicture(s, id, x, h) { // header picture of a week, day or guide (build/pictures.py), flush with the top edge
  s.addImage({ path: path.join(D, '..', 'build', 'pictures', id + '.jpg'), x, y: 0, w: 2 * h, h, altText: PALT[id], objectName: 'Header picture' });
}
function dayOpener(d, obj) {
  const wk4 = d.week === 'Week 4', ls = d.dn in GUIDES;
  const col = wk4 ? C.accent3 : ls ? C.accent2 : C.accent1;
  const s = newSlide('DAY'); addPicture(s, d.id, SW - 2 * BAND, BAND);
  s.addText(d.title, { placeholder: 'title', align: 'left' });
  s.addText(d.dn, { x: 0.6, y: 0.3, w: 1.45, h: 1.75, fontFace: MAJ, fontSize: 66, bold: true, color: C.background1, align: 'left', valign: 'bottom', margin: 0, isTextBox: true, objectName: 'Day number' });
  s.addText(d.meta, { x: 2.145, y: 2.12, w: 5.3, h: 0.35, fontSize: 14, color: C.accent5, margin: [0, 4, 0, 4], isTextBox: true });
  const sp = P(d.sum, { size: 17, color: C.text1 }); const y0 = BAND + 0.2, sh = ph(sp, XW) + 0.1;
  renderColumn(s, [sp], X0 - 0.1, y0, XW + 0.1);
  if (obj) {
    const items = obj.items.map(r => P(r, { bullet: true, size: 15, after: 5 }));
    const y = y0 + sh + 0.15, h = items.reduce((a, p) => a + ph(p, XW - 0.5), 0) + 0.75;
    if (y + h > Y1 + 0.1) throw new Error(`day opener ${d.dn}: objectives end at ${(y + h).toFixed(2)} in, limit ${Y1 + 0.1}`);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X0, y, w: XW, h, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: 'Objectives' });
    s.addText(obj.head || 'By the end of today you can', { x: X0 + 0.25, y: y + 0.15, w: XW - 0.5, h: 0.38, fontSize: 15, bold: true, color: col, margin: 0, isTextBox: true });
    renderColumn(s, items, X0 + 0.15, y + 0.55, XW - 0.3);
  }
}

// ---------- build ----------
const map = B.find(b => b.t === 'map');
const cover = B.find(b => b.t === 'cover');
addSection('Front matter');
{ // cover
  const s = newSlide('COVER');
  s.addImage({ path: path.join(D, '..', 'build', 'cover', 'cover-deck.png'), x: SW - 6.0, y: 0, w: 6.0, h: 6.0 * 594 / 724, objectName: 'Cover picture',
    altText: 'One water molecule, its oxygen in orange, joined by lines to the oxygens around it, inside a dashed circle that marks the 5 Å cutoff.' });
  s.addText(cover.title, { placeholder: 'title', align: 'left' });
  renderColumn(s, [P(cover.lede, { size: 16, color: C.accent5 })], 0.75, 2.85, 6.4);
  const n = cover.stats.length, w = (11.7 - (n - 1) * 0.3) / n;
  cover.stats.forEach((st, k) => {
    const x = 0.8 + k * (w + 0.3);
    s.addText(st.n, { x, y: 5.25, w, h: 0.85, fontFace: MAJ, fontSize: 44, bold: true, color: C.background1, margin: 0, valign: 'bottom', isTextBox: true });
    s.addText(st.label, { x, y: 6.12, w, h: 0.6, fontSize: 13, color: C.accent5, margin: 0, valign: 'top', isTextBox: true });
  });
}
{ // course map
  kicker = 'Course map'; badge = null;
  const s = contentSlide('Four weeks, twenty days, two field guides and a bonus');
  const main = map.weeks.slice(0, 4), bonus = map.weeks[4], H = CH - 0.62;          // the bonus units get a strip under the four columns
  const n = main.length, gap = 0.25, w = (XW - gap * (n - 1)) / n;
  main.forEach((wk, k) => {
    const x = X0 + k * (w + gap); const col = k === 3 ? C.accent3 : C.accent1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: Y0, w, h: H, rectRadius: 0.1, fill: { color: k === 3 ? 'E3F1EF' : C.background2 }, line: { color: k === 3 ? 'E3F1EF' : C.background2 }, objectName: wk.k });
    s.addText(wk.k, { x: x + 0.2, y: Y0 + 0.15, w: w - 0.4, h: 0.3, fontSize: 13, bold: true, color: col, margin: 0, isTextBox: true });
    s.addText(wk.h, { x: x + 0.2, y: Y0 + 0.45, w: w - 0.4, h: 0.45, fontFace: MAJ, fontSize: 19, bold: true, color: C.text1, margin: 0, isTextBox: true });
    const items = wk.items.map(it => P([{ text: it.n + '  ', b: 1, color: k === 3 ? '0F766E' : '1D2BD8' }, { text: it.title }], { size: 12.5, after: 3 }));
    const need = items.reduce((a, p) => a + ph(p, w - 0.2) + 3 / 72, 1.0); if (need > H) throw new Error(`course map: ${wk.k} needs ${need.toFixed(2)} in, has ${H.toFixed(2)}`);
    renderColumn(s, items, x + 0.1, Y0 + 1.0, w - 0.2);
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X0, y: Y0 + H + 0.12, w: XW, h: 0.5, rectRadius: 0.1, fill: { color: C.background1 }, line: { color: C.accent1, dashType: 'dash', width: 1 }, objectName: bonus.k });
  s.addText([{ text: `${bonus.k}  `, options: { bold: true, color: C.accent1 } }, { text: bonus.items.map(it => `${it.n} ${it.title.split(':')[0]}`).join('   ·   ') + '   (optional)', options: { color: C.text1 } }], { x: X0 + 0.15, y: Y0 + H + 0.12, w: XW - 0.3, h: 0.5, fontSize: 13, valign: 'middle', margin: 0, isTextBox: true });
}
{ // how to use
  const how = B.find(b => b.t === 'how'); kicker = 'Before you start';
  const s = contentSlide(how.title);
  const n = how.cards.length, gap = 0.25, w = (XW - gap * (n - 1)) / n;
  how.cards.forEach((c, k) => {
    const x = X0 + k * (w + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: Y0, w, h: 3.9, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: c.h });
    s.addText(c.h, { x: x + 0.2, y: Y0 + 0.2, w: w - 0.4, h: 0.4, fontSize: 17, bold: true, color: C.accent1, margin: 0, isTextBox: true });
    renderColumn(s, [P(c.runs, { size: 14 })], x + 0.1, Y0 + 0.7, w - 0.2);
  });
  renderColumn(s, [P(how.note, { size: 12.5, color: C.accent4 })], X0, Y0 + 4.15, XW);
}

let i = B.findIndex(b => b.t === 'week');
let day = null, dayTitle = '';
const weekDays = {};
map.weeks.forEach(w => weekDays[w.k] = w.items);
function topicNew(title) { return { title, paras: [], vis: [], bands: [], wides: [], tables: [], galleries: [], cards: [], grp: null }; }
function flushTopics(topics, grpVis) {
  // assign right-column visuals to topics of the same group
  for (const g of Object.keys(grpVis)) {
    const tps = topics.filter(t => t.grp === g); const vs = grpVis[g];
    if (!tps.length) { const t = topicNew(dayTitle); t.grp = g; topics.push(t); tps.push(t); }
    const unassigned = [];
    for (const v of vs) {
      if (v.t === 'table') { const at = topicNew('At a glance'); at.grp = g; at.tables.push(v); topics.splice(topics.indexOf(tps[tps.length - 1]) + 1, 0, at); continue; }
      const num = (rtext(v.cap).match(/^Figure\s+([0-9A-Z]+\.[0-9]+)/) || [])[1];
      const t = num && tps.find(t => t.paras.some(p => rtext(p.runs).includes('Figure ' + num)));
      if (t) t.vis.push(v); else unassigned.push(v);
    }
    const STOP = new Set(['figure', 'which', 'their', 'there', 'these', 'about', 'with', 'from', 'schematic', 'computed', 'course', 'shows', 'where', 'after', 'other']);
    const words = t => new Set(t.toLowerCase().replace(/[^a-z\u00c0-\u024f ]+/g, ' ').split(/\s+/).filter(w => w.length >= 5 && !STOP.has(w)));
    let lastT = null;
    for (const v of unassigned) {
      if (v.follow && lastT) { lastT.vis.push(v); continue; }
      const cw = words(rtext(v.cap) + ' ' + (v.alt || ''));
      let best = null, bs = -1;
      for (const t of tps) { const tw = words(t.title + ' ' + t.paras.map(p => rtext(p.runs)).join(' ')); let sc = 0; cw.forEach(w => { if (tw.has(w)) sc++; }); sc -= t.vis.length * 0.5; if (sc > bs) { bs = sc; best = t; } }
      best.vis.push(v); lastT = best;
    }
  }
  renderWithCards(topics);
}
const plain = t => !t.vis.length && !t.bands.length && !t.wides.length && !t.tables.length && !t.galleries.length && !t.cards.length && t.paras.length && !t.paras.some(p => p.kind === 'code');
function cardH(t, w) { return t.paras.reduce((a, p) => a + ph({ ...p, size: Math.min(p.size, 14.5) }, w - 0.3), 0) + 0.75; }
function renderWithCards(topics) {
  for (let k = 0; k < topics.length;) {
    let grp = [topics[k]];
    if (plain(topics[k])) {
      for (let j = k + 1; j < topics.length && j < k + 3 && plain(topics[j]); j++) grp.push(topics[j]);
      while (grp.length > 1) { const n = grp.length, w = (XW - 0.3 * (n - 1)) / n; if (grp.every(t => cardH(t, w) <= CH)) break; grp.pop(); }
    }
    if (grp.length === 1) { renderTopic(grp[0]); k++; continue; }
    const n = grp.length, w = (XW - 0.3 * (n - 1)) / n;
    const joined = grp.map(t => t.title).join(' · ');
    const s = contentSlide(joined.length <= 64 ? joined : dayTitle);
    const hmax = Math.max(...grp.map(t => cardH(t, w)));
    grp.forEach((t, j) => {
      const x = X0 + j * (w + 0.3);
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: Y0, w, h: Math.min(CH, hmax), rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: t.title });
      s.addText(t.title, { x: x + 0.2, y: Y0 + 0.15, w: w - 0.4, h: 0.45, fontSize: 17, bold: true, color: badge ? badge.color : C.accent1, margin: 0, isTextBox: true });
      renderColumn(s, t.paras.map(p => ({ ...p, size: Math.min(p.size, 14.5) })), x + 0.1, Y0 + 0.62, w - 0.2);
    });
    k += n;
  }
}
function processModule(label) {
  const short = label.replace(/^Worked module\s*·\s*/i, '');
  const save = kicker; kicker = `${day.dn in GUIDES ? GUIDES[day.dn][0] : 'Day ' + day.dn} · Worked module: ${short}`;
  const topics = []; let cur = null;
  const ensure = () => { if (!cur) { cur = topicNew(short.charAt(0).toUpperCase() + short.slice(1)); topics.push(cur); } return cur; };
  const addVis = (t, v) => { const asp = v.pw / v.ph; if (asp >= 4) t.bands.push(v); else if (v.pw >= 1000) t.wides.push(v); else if (asp > 2.6) t.bands.push(v); else t.vis.push(v); };
  let h2 = '';
  let panelRun = null;
  for (i++; i < B.length && B[i].t !== 'modend'; i++) {
    const b = B[i];
    if (b.t !== 'unit' || b.kind !== 'panel') panelRun = null;
    if (b.t === 'mh') { h2 = rtext(b.runs); cur = topicNew(h2); topics.push(cur); continue; }
    if (b.t === 'h') {
      const h3 = rtext(b.runs); const nt = topicNew(h2 && (h2 + ': ' + h3).length <= 64 ? h2 + ': ' + h3 : h3);
      if (cur && plain(cur) && chars(cur.paras) < 320 && cur.title === h2) { nt.paras.push(...cur.paras); topics.splice(topics.indexOf(cur), 1); }
      nt.sub = h3; cur = nt; topics.push(cur); continue;
    }
    const t = ensure();
    if (b.t === 'vis') { addVis(t, b); continue; }
    if (b.t === 'stats') { t.bands.push(b); continue; }
    if (b.t === 'table') { t.tables.push(b); continue; }
    if (b.t === 'unit') {
      if (b.kind === 'panel' && b.vis) { if (!panelRun) { panelRun = []; t.galleries.push(panelRun); } panelRun.push(b); continue; }
      if (b.kind === 'card' && b.vis) { t.cards.push(b); continue; }
      if (b.head) t.paras.push(SUBH(b.head));
      for (const x of b.blocks) { if (x.t === 'table') t.tables.push(x); else if (x.t === 'vis') addVis(t, x); else if (x.t === 'unit') { if (x.head) t.paras.push(SUBH(x.head, { size: 15 })); x.blocks.flatMap(blockToParas).forEach(p => t.paras.push(p)); } else blockToParas(x).forEach(p => t.paras.push(p)); }
      continue;
    }
    blockToParas(b).forEach(p => t.paras.push(p));
  }
  // small h3 callouts fold back into the section before them
  for (let k = topics.length - 1; k > 0; k--) {
    const t = topics[k]; if (t.sub && plain(t) && chars(t.paras) < 360) { topics[k - 1].paras.push(SUBH([{ text: t.sub }], { size: 15 }), ...t.paras); topics.splice(k, 1); }
  }
  topics.forEach(renderTopic);
  kicker = save;
}

for (; i < B.length; i++) {
  const b = B[i];
  if (b.t === 'week') {
    addSection(`${b.pn}: ${map.weeks.find(w => w.k === b.pn).h}`);
    const s = newSlide('DIVIDER'); addPicture(s, 'w' + (b.pn === 'Bonus' ? 5 : b.pn.slice(-1)), SW - 6.2, 3.1);
    s.addText(b.h, { placeholder: 'title', align: 'left' });
    s.addText(b.pn, { x: 0.8, y: 1.0, w: 6, h: 0.45, fontSize: 16, bold: true, color: C.accent5, margin: 0, isTextBox: true });
    renderColumn(s, [P(b.p, { size: 16, color: C.accent5 })], 0.75, 4.15, 6.5);
    const items = weekDays[b.pn].map(it => P([{ text: it.n + '   ', b: 1 }, { text: it.title }], { size: 15, color: C.background1, after: 7 }));
    const need = items.reduce((a, p) => a + ph(p, 5.0), 0); if (3.35 + need > Y1 + 0.05) throw new Error(`${b.pn} divider: the list of days needs ${need.toFixed(2)} in`);
    renderColumn(s, items, 7.75, 3.35, 5.0);
    continue;
  }
  if (b.t === 'day') {
    day = b; dayTitle = b.title;
    const wk4 = b.week === 'Week 4', ls = b.dn in GUIDES;
    badge = { text: b.dn, color: wk4 ? C.accent3 : ls ? C.accent2 : C.accent1, tint: wk4 ? 'E3F1EF' : ls ? C.accent6 : C.accent5 };
    kicker = ls ? GUIDES[b.dn].join(' · ') : `Day ${b.dn} · ${b.title}`;
    const obj = B[i + 1] && B[i + 1].t === 'obj' ? B[i + 1] : null;
    dayOpener(b, obj); if (obj) i++;
    // gather the day's blocks
    let topics = [], cur = null, grpVis = {};
    const flush = () => { flushTopics(topics, grpVis); topics = []; cur = null; grpVis = {}; };
    for (i++; i < B.length && !['day', 'week', 'appx'].includes(B[i].t); i++) {
      const x = B[i];
      if (x.t === 'mod') { flush(); processModule(x.label); continue; }
      if (x.t === 'obj') continue;
      if (x.t === 'refs') { flush(); refsSlides(x.title && x.title !== 'Read' ? x.title : 'Reading', x.items); continue; }
      if (x.t === 'lab') { flush(); labSlides(x); continue; }
      if (x.t === 'probs') { flush(); x.items.forEach(problemSlides); continue; }
      if (x.t === 'chk') { flush(); checkSlide(x); continue; }
      if (x.t === 'fig' && x.name === 'lsal') { // interactive in the web course: show start and converged states
        x.cap = x.cap.map(r => ({ ...r, text: (r.text || '').replace(/^\s*Interactive\.\s*/, ' Static copy of an interactive figure in the web course. ') }));
        (grpVis[x.grp] = grpVis[x.grp] || []).push(x, { ...x, follow: true, file: path.join(D, 'img', 'lsal-12.png'), name: 'lsal-12', alt: 'The same Gaussian-process demonstration after nine more points chosen by largest sigma: the band has collapsed onto the curve and the largest sigma is below 0.01 eV',
          cap: [{ text: 'Figure LS.6, continued.', b: 1 }, { text: ' The same demonstration after nine more points, each placed where σ was largest: 12 points in all, largest σ 7.5 meV and a true RMSE of 7 meV, so the loop stops.' }] });
        continue; }
      if ((x.t === 'fig' || x.t === 'table') && x.col === 'R') { (grpVis[x.grp] = grpVis[x.grp] || []).push(x); continue; }
      if (x.t === 'h') { cur = topicNew(rtext(x.runs)); cur.grp = x.grp || null; topics.push(cur); continue; }
      if (!cur || (x.grp && cur.grp && x.grp !== cur.grp)) { cur = topicNew(cur ? cur.title : dayTitle); cur.grp = x.grp || null; topics.push(cur); }
      if (!cur.grp && x.grp) cur.grp = x.grp;
      if (x.t === 'fig') { if (x.pw / x.ph > 2.6) cur.bands.push(x); else cur.vis.push(x); continue; }
      if (x.t === 'table') { cur.tables.push(x); continue; }
      if (x.t === 'note' && cur.tables.length) { const t = cur.tables[cur.tables.length - 1]; (t.after = t.after || []).push(...blockToParas(x)); continue; } // notes that follow a table stay with it
      blockToParas(x).forEach(p => cur.paras.push(p));
    }
    flush(); i--; continue;
  }
  if (b.t === 'appx') {
    addSection('Appendices'); badge = null; kicker = 'Appendices';
    const s = newSlide('DIVIDER'); s.addText(b.title, { placeholder: 'title', align: 'left' });
    renderColumn(s, [P(b.note, { size: 16, color: C.accent5 })], 0.75, 4.15, 6.5);
    const heads = B.slice(i).filter(x => x.t === 'ah').map(x => P([{ text: rtext(x.runs) }], { size: 16, color: C.background1, after: 12 }));
    renderColumn(s, heads, 7.75, 1.55, 5.0);
    let topics = [], cur = null, ah = '';
    const flushA = () => { topics.forEach(renderTopic); topics = []; cur = null; };
    for (i++; i < B.length; i++) {
      const x = B[i];
      if (x.t === 'ah') { flushA(); ah = rtext(x.runs); kicker = 'Appendix ' + ah; continue; }
      if (x.t === 'p' && B[i + 1] && B[i + 1].t === 'refs' && rtext(x.runs).length < 40) { B[i + 1].title = rtext(x.runs); continue; }
      if (x.t === 'refs') {
        let lead = null; if (cur && plain(cur) && chars(cur.paras) < 400 && !cur.tables.length) { lead = cur.paras.map(p => ({ ...p, size: 13, color: C.accent4 })); topics.splice(topics.indexOf(cur), 1); }
        flushA(); refsSlides(x.title === 'Bibliography' ? ah : (x.title || 'Tutorial reviews'), x.items, 1, lead); continue;
      }
      if (x.t === 'h') { const nt = topicNew(rtext(x.runs)); if (cur && plain(cur) && chars(cur.paras) < 420) { nt.paras.push(...cur.paras); topics.splice(topics.indexOf(cur), 1); } cur = nt; topics.push(cur); continue; }
      if (!cur) { cur = topicNew(ah); topics.push(cur); }
      if (x.t === 'table') { cur.tables.push(x); continue; }
      if (x.t === 'p' && cur.tables.length && rtext(x.runs).length < 200 && !topics.at(-1).paras.length) { // note after a table
        cur.tables[cur.tables.length - 1].note = x.runs; continue; }
      blockToParas(x).forEach(p => cur.paras.push(p));
    }
    flushA(); break;
  }
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  const JSZip = require(require.resolve('jszip', { paths: [require.resolve('pptxgenjs')] }));
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT)); let fixed = 0;
  for (const name of Object.keys(zip.files).filter(n => /^ppt\/(slides|slideLayouts|slideMasters)\/[^/]+\.xml$/.test(n))) {
    const xml = await zip.file(name).async('string');
    const out = xml.replace(/<a:p>([\s\S]*?)<\/a:p>/g, (m, body) => {
      const k = body.search(/<a:(r|br|fld)[ >\/]/); if (k < 0) return m;
      const head = body.slice(0, k), tail = body.slice(k);
      const t2 = tail.replace(/<a:pPr\b[^>]*\/>|<a:pPr\b[^>]*>[\s\S]*?<\/a:pPr>/g, () => { fixed++; return ''; });
      return '<a:p>' + head + t2 + '</a:p>';
    });
    if (out !== xml) zip.file(name, out);
  }
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
  console.log('removed stray pPr', fixed);
  await applyTheme(OUT, THEME);
  console.log('wrote', OUT, 'slides', pres.slides.length);
})();
