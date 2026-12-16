/* LENTY · shared heading motion (16.12.2026): one trigger per section heading.
   Line draws edge to edge, then the badge fills and the words rise. Runs once, by time. */
(function () {
  var d = document, heads = [].slice.call(d.querySelectorAll('.wd')), lines = [].slice.call(d.querySelectorAll('.ln'));
  var still = !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches;
  var draws = [].slice.call(d.querySelectorAll('[data-draw]'));
  if (still) { draws.forEach(function (e) { e.classList.add('is-in'); }); lines.forEach(function (l) { l.classList.add('is-drawn'); }); return; }
  d.documentElement.classList.add('wd-js');
  heads.forEach(function (h) { h.querySelectorAll('.w').forEach(function (w, i) { w.style.setProperty('--wd-d', (i * .05).toFixed(2) + 's'); }); });
  var lineOf = function (h) { var s = h.closest('section'); return s && s.querySelector('.ln'); };
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      var t = e.target; io.unobserve(t);
      if (t.classList.contains('ln')) { t.classList.add('is-drawn'); return; }
      t.classList.add('is-in');
      var l = lineOf(t); if (l) l.classList.add('is-drawn');
    });
  }, { threshold: .4, rootMargin: '0px 0px -12% 0px' });
  /* line drawings in cards start when the card is on screen */
  var dr = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); dr.unobserve(e.target); } }); }, { threshold: .35 });
  draws.forEach(function (e) { dr.observe(e); });
  var owned = heads.map(lineOf);
  heads.forEach(function (h) { io.observe(h); });
  lines.forEach(function (l) { if (owned.indexOf(l) < 0) io.observe(l); });
})();
