/* LENTY · Blog → Article (variant D, 16.12.2026): the card photo itself becomes the article cover.
   Blog: the photo flies from the card straight to the place its cover has in the article, the list softens and fades.
   Article: the cover is already there; badge, title (word by word), lead and pills come in.
   The cover's place is measured in a hidden, script-free copy of the article, loaded when a card is pointed at. */
(function () {
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var d = document.documentElement, FLY = 860, EASE = 'cubic-bezier(.65,0,.2,1)';

  /* ---------- leaving ---------- */
  function target(a) {
    if (!a || (a.target && a.target !== '_self')) return null;
    var u; try { u = new URL(a.href, location.href); } catch (x) { return null; }
    return u.origin === location.origin && /\/blog\/[^\/]+\/(index\.html)?$/.test(u.pathname) && u.pathname !== location.pathname ? u : null;
  }
  var probe = null, going = false;
  function prepare(u) {
    if (probe && probe.path === u.pathname) return;
    if (probe) probe.el.remove();
    var f = document.createElement('iframe');
    f.setAttribute('sandbox', 'allow-same-origin'); f.setAttribute('aria-hidden', 'true'); f.tabIndex = -1;
    f.style.cssText = 'position:fixed;left:0;top:0;width:100vw;height:100vh;border:0;visibility:hidden;pointer-events:none;z-index:-1';
    f.src = u.pathname; document.body.appendChild(f);
    probe = { path: u.pathname, el: f };
  }
  function measure(u) {
    try {
      var c = probe && probe.path === u.pathname && probe.el.contentDocument.querySelector('.ar-cover'), r = c && c.getBoundingClientRect();
      if (r && r.width > 100 && r.height > 50) return { left: r.left, top: r.top, width: r.width, height: r.height, rad: getComputedStyle(c).borderRadius };
    } catch (x) {}
    /* not loaded yet: the usual place of the cover; the article corrects the rest on arrival */
    var pad = innerWidth <= 600 ? 16 : innerWidth <= 960 ? 20 : 32, w = Math.min(1320, d.clientWidth - pad * 2);
    return { left: (d.clientWidth - w) / 2, top: Math.min(523, innerHeight * .66), width: w, height: w * 9 / 21, rad: '24px' };
  }
  function css(r, rad) { return { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px', borderRadius: rad }; }
  ['pointerover', 'focusin', 'touchstart'].forEach(function (t) {
    document.addEventListener(t, function (e) {
      var u = target(e.target.closest && e.target.closest('a.bl-card[href]')); if (u) prepare(u);
    }, { passive: true });
  });
  document.addEventListener('click', function (e) {
    if (going || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a.bl-card[href]'), u = target(a), img = u && a.querySelector('.bl-card__ph img');
    if (!img || !img.animate) return;
    e.preventDefault(); e.stopPropagation(); going = true; prepare(u);
    var from = a.querySelector('.bl-card__ph').getBoundingClientRect();
    var o = document.createElement('div'); o.className = 'mx'; o.setAttribute('aria-hidden', 'true');
    o.innerHTML = '<div class="mx__bg"></div><div class="mx__ph"><img alt=""></div>';
    var ph = o.lastChild; ph.firstChild.src = img.currentSrc || img.src;
    Object.assign(ph.style, css(from, '16px'));
    document.body.appendChild(o); void o.offsetWidth; o.classList.add('is-on');
    /* a short beat lets a just-requested copy arrive; on a warm cache it is already measured */
    var t0 = Date.now();
    (function fly() {
      var ready = false; try { ready = !!probe.el.contentDocument.querySelector('.ar-cover'); } catch (x) {}
      if (!ready && Date.now() - t0 < 220) return setTimeout(fly, 30);
      var to = measure(u);
      ph.animate([css(from, '16px'), css(to, to.rad)], { duration: FLY, easing: EASE, fill: 'forwards' }).onfinish = function () {
        Object.assign(ph.style, css(to, to.rad));
        try { sessionStorage.setItem('lenty-morph', JSON.stringify({ r: to, t: Date.now() })); } catch (x) {}
        location.href = u.href;
      };
    })();
  }, true);
  window.addEventListener('pageshow', function (e) {
    if (e.persisted) { going = false; document.querySelectorAll('.mx').forEach(function (o) { o.remove(); }); }
  });

  /* ---------- arriving ---------- */
  var m = window.__lentyMorph, cv = document.querySelector('.ar-cover');
  if (!m || !d.classList.contains('ar-in')) return;
  var h1 = document.querySelector('.ar-hd h1');
  if (h1) {
    h1.setAttribute('aria-label', h1.textContent);
    h1.innerHTML = h1.textContent.trim().split(/\s+/).map(function (w, i) { return '<span class="ar-w" aria-hidden="true" style="--i:' + i + '"></span>'; }).join(' ');
    var ws = h1.getAttribute('aria-label').trim().split(/\s+/);
    h1.querySelectorAll('.ar-w').forEach(function (s, i) { s.textContent = ws[i]; });
  }
  function settle() {
    if (!cv || !m.r || !cv.animate) return;
    var r = cv.getBoundingClientRect(), dx = m.r.left - r.left, dy = m.r.top - r.top, s = m.r.width / r.width;
    if (Math.abs(dx) < 2 && Math.abs(dy) < 2 && Math.abs(s - 1) < .01) return;
    cv.parentNode.animate([{ transformOrigin: '0 0', transform: 'translate(' + dx + 'px,' + dy + 'px) scale(' + s + ')' }, { transformOrigin: '0 0', transform: 'none' }], { duration: 500, easing: 'cubic-bezier(.22,1,.36,1)' });
  }
  var shown = false;
  function show() {
    if (shown) return; shown = true; settle();
    requestAnimationFrame(function () { d.classList.add('ar-go'); d.classList.remove('ar-in'); setTimeout(function () { d.classList.remove('ar-go'); }, 2200); });
  }
  Promise.race([document.fonts && document.fonts.ready || Promise.resolve(), new Promise(function (r) { setTimeout(r, 300); })]).then(show);
  setTimeout(show, 1200);
})();
