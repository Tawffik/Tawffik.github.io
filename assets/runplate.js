/*run plate v1: plays back the captured run in labs/run.json. Source of truth is the capture.*/
(function () {
  var plate = document.querySelector('[data-run-plate]');
  if (!plate || !window.fetch) return;
  var body = plate.querySelector('.rp-body');
  var note = plate.querySelector('.rp-note');
  var btn = plate.querySelector('.rp-btn');
  var caret = plate.querySelector('.rp-caret');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var data = null, timer = null;

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function tone(verdict) {
    return verdict === 'VULNERABLE' ? 'rp-bad' : verdict === 'SECURE' ? 'rp-ok' : 'rp-warn';
  }
  function el(cls, html) {
    var d = document.createElement('div');
    d.className = cls;
    d.innerHTML = html;
    return d;
  }
  function stamp() {
    var m = data.meta || {};
    var when = (m.run_at || '').slice(0, 10);
    if (when) { var d = new Date(when + 'T12:00:00Z'); if (!isNaN(d)) when = d.getUTCDate() + ' ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.getUTCMonth()] + ' ' + d.getUTCFullYear(); }
    var parts = ['recorded run'];
    if (when) parts.push(when);
    if (m.python) parts.push('Python ' + m.python);
    if (m.wall_seconds) parts.push(m.wall_seconds + ' s');
    parts.push('not run in your browser');
    return parts.join(' \u00b7 ');
  }
  function nodes() {
    var out = [];
    (data.cases || []).forEach(function (c) {
      out.push(el('rp-row',
        '<span class="rp-id">' + esc(c.id) + '</span>' +
        '<span class="rp-label">' + esc(c.label) + '</span>' +
        '<span class="rp-v ' + tone(c.vulnerable) + '">' + esc(c.vulnerable) + '</span>' +
        '<span class="rp-f ' + tone(c.fixed) + '">' + esc(c.fixed) + '</span>'));
    });
    (data.mutations || []).forEach(function (m) {
      out.push(el('rp-mut',
        'reopen ' + esc(m.guard) + ' \u2192 ' +
        (m.match ? '<span class="rp-ok">only ' + esc((m.flagged || []).join(', ')) + ' flagged</span>'
                 : '<span class="rp-bad">mismatch: flagged ' + esc((m.flagged || []).join(', ') || 'nothing') + '</span>')));
    });
    var ok = data.state === 'confirmed';
    out.push(el('rp-self',
      '<span class="' + (ok ? 'rp-ok' : 'rp-fail') + '">self-check ' + esc(data.self_check || 'missing') + '</span>' +
      '<span class="rp-why">vulnerable flagged on all ' + (data.cases || []).length + ', fixed build clean, each reopened guard flags only its own case</span>'));
    return out;
  }
  function show(list) {
    body.innerHTML = '';
    list.forEach(function (n) { body.appendChild(n); });
    list.forEach(function (n) { n.classList.add('in'); });
    if (caret) caret.style.animation = 'none';
  }
  function play() {
    if (timer) clearInterval(timer);
    var list = nodes();
    body.innerHTML = '';
    list.forEach(function (n) { body.appendChild(n); });
    if (reduce) { show(list); return; }
    var i = 0;
    timer = setInterval(function () {
      if (i >= list.length) { clearInterval(timer); timer = null; if (caret) caret.style.animation = 'none'; return; }
      list[i].classList.add('in');
      i += 1;
    }, 110);
  }
  if (note) note.textContent = '';
  fetch('/labs/run.json', { credentials: 'same-origin' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (json) {
      data = json;
      plate.setAttribute('data-state', json.state || 'unknown');
      if (note) note.textContent = stamp();
      play();
      if (btn) btn.addEventListener('click', function () { play(); });
    })
    .catch(function () {
      plate.setAttribute('data-state', 'unavailable');
      body.innerHTML = '<div class="rp-mut">captured run could not be loaded. the full table is on the evidence bench page.</div>';
      if (btn) btn.style.display = 'none';
    });
})();
