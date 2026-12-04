/* Zero Track KB: scroll reveal, checklist progress, method picker.
   Vanilla, offline, no dependencies. Motion respects prefers-reduced-motion. */
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function initReveal() {
    var targets = document.querySelectorAll('.zt-grid > .zt-card, .zt-stat > div, .zt-diagram, .zt-lockup');
    if (!targets.length) return;
    if (reduce || !('IntersectionObserver' in window)) {
      targets.forEach(function (el) { el.classList.add('zt-reveal', 'is-in'); });
      return;
    }
    var byParent = new Map();
    targets.forEach(function (el) {
      var p = el.parentElement;
      var i = byParent.get(p) || 0;
      byParent.set(p, i + 1);
      el.classList.add('zt-reveal');
      el.style.setProperty('--zt-delay', Math.min(i * 70, 420) + 'ms');
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    targets.forEach(function (el) { io.observe(el); });
  }

  function initChecklists() {
    var lists = document.querySelectorAll('.md-typeset ul.task-list');
    if (!lists.length) return;
    var key = 'zt-checks:' + location.pathname;
    var saved = {};
    try { saved = JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) { saved = {}; }

    var boxes = document.querySelectorAll('.md-typeset ul.task-list input[type="checkbox"]');
    var total = boxes.length;
    if (!total) return;

    boxes.forEach(function (box, i) {
      box.disabled = false;
      box.removeAttribute('disabled');
      if (saved[i]) box.checked = true;
      box.addEventListener('change', function () {
        saved[i] = box.checked;
        try { localStorage.setItem(key, JSON.stringify(saved)); } catch (e) {}
        render();
      });
    });

    var bar = document.createElement('div');
    bar.className = 'zt-progress';
    bar.innerHTML = '<div class="zt-progress__row"><span class="zt-progress__label">checklist progress</span>' +
      '<span class="zt-progress__count"></span></div><div class="zt-progress__track"><i></i></div>' +
      '<button type="button" class="zt-progress__reset">reset</button>';
    var h1 = document.querySelector('.md-content__inner h1');
    if (h1 && h1.parentElement) h1.parentElement.insertBefore(bar, h1.nextSibling);

    function render() {
      var n = 0;
      boxes.forEach(function (b) { if (b.checked) n++; });
      bar.querySelector('.zt-progress__count').textContent = n + ' / ' + total;
      bar.querySelector('.zt-progress__track i').style.width = total ? (100 * n / total) + '%' : '0%';
    }
    bar.querySelector('.zt-progress__reset').addEventListener('click', function () {
      boxes.forEach(function (b) { b.checked = false; });
      saved = {};
      try { localStorage.removeItem(key); } catch (e) {}
      render();
    });
    render();
  }

  function initMethodPicker() {
    var root = document.getElementById('zt-picker');
    var dataEl = document.getElementById('zt-picker-data');
    if (!root || !dataEl) return;
    var data;
    try { data = JSON.parse(dataEl.textContent); } catch (e) { return; }

    var chips = document.createElement('div');
    chips.className = 'zt-chips';
    var panel = document.createElement('div');
    panel.className = 'zt-result';
    panel.innerHTML = '<p class="zt-result__empty">Pick what you are looking at. You get the property to test, the first three experiments, and when to stop.</p>';

    var keys = Object.keys(data);
    Object.keys(data).forEach(function (k) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'zt-chip';
      b.textContent = k;
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () {
        chips.querySelectorAll('.zt-chip').forEach(function (c) {
          c.classList.remove('is-on');
          c.setAttribute('aria-pressed', 'false');
        });
        b.classList.add('is-on');
        b.setAttribute('aria-pressed', 'true');
        try {
          var url = new URL(location.href);
          url.searchParams.set('m', k);
          history.replaceState(null, '', url);
        } catch (e) {}
        var d = data[k];
        panel.innerHTML = '<div class="zt-result__kicker">' + d.kicker + '</div>' +
          '<h3 class="zt-result__title">' + d.title + '</h3>' +
          '<p class="zt-result__prop"><b>Property:</b> ' + d.property + '</p>' +
          '<ol class="zt-result__tests">' + d.tests.map(function (t) { return '<li>' + t + '</li>'; }).join('') + '</ol>' +
          '<p class="zt-result__stop"><b>Stop if:</b> ' + d.stop + '</p>' +
          '<p class="zt-result__link"><a href="' + d.link + '">Open the full module</a></p>';
        panel.style.animation = 'none';
        void panel.offsetWidth;
        panel.style.animation = '';
      });
      chips.appendChild(b);
    });

    root.appendChild(chips);
    root.appendChild(panel);

    var want = null;
    try { want = new URL(location.href).searchParams.get('m'); } catch (e) {}
    if (want) {
      var hit = Array.prototype.filter.call(chips.children, function (c) { return c.textContent === want; })[0];
      if (!hit) { var idx = parseInt(want, 10); if (idx >= 1 && idx <= keys.length) hit = chips.children[idx - 1]; }
      if (hit) hit.click();
    }
  }

  function boot() { initReveal(); initChecklists(); initMethodPicker(); }
  if (window.document$ && typeof window.document$.subscribe === 'function') {
    window.document$.subscribe(boot);
  } else if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else { boot(); }
})();


/* Site header and theme: one header, six site links plus Contact, one theme source (localStorage zt-theme). */
(function () {
  var links = [['/', 'Home'], ['/work/', 'Work'], ['/writing/', 'Writing'],
               ['/labs/', 'Labs'], ['/knowledge/', 'Knowledge'], ['/about/', 'About'], ['/contact/', 'Contact']];
  function current(href) {
    var p = location.pathname;
    if (href === '/') return p === '/';
    return p === href || p.indexOf(href) === 0;
  }
  function build() {
    var html = links.map(function (l) {
      return '<a href="' + l[0] + '"' + (current(l[0]) ? ' aria-current="page"' : '') + '>' + l[1] + '</a>';
    }).join('');
    var inner = document.querySelector('.md-header__inner');
    var title = inner && inner.querySelector('.md-header__title');
    if (inner && title && !inner.querySelector('.zt-sitenav')) {
      var nav = document.createElement('nav');
      nav.className = 'zt-sitenav';
      nav.setAttribute('aria-label', 'Site sections');
      nav.innerHTML = html;
      title.insertAdjacentElement('afterend', nav);
    }
    var drawer = document.querySelector('.md-nav--primary');
    if (drawer && !drawer.querySelector('.zt-drawernav')) {
      var d = document.createElement('nav');
      d.className = 'zt-drawernav';
      d.setAttribute('aria-label', 'Site sections');
      d.innerHTML = html;
      drawer.insertBefore(d, drawer.firstChild);
    }
    var meta = document.querySelector('.md-footer-meta__inner');
    if (meta && !meta.querySelector('.zt-contact')) {
      var a = document.createElement('a');
      a.className = 'zt-contact';
      a.href = '/contact/';
      a.textContent = 'Contact';
      meta.appendChild(a);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();
