// Progress for the MLIP course website: which days a visitor has marked as done, kept in this browser only.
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
