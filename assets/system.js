/* LENTY · shared heading motion (16.12.2026): one trigger per section heading.
   Line draws edge to edge, then the badge fills and the words rise. Runs once, by time. */
(function () {
  var d = document, heads = [].slice.call(d.querySelectorAll('.wd')), lines = [].slice.call(d.querySelectorAll('.ln'));
  var still = !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still) { lines.forEach(function (l) { l.classList.add('is-drawn'); }); return; }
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
  var owned = heads.map(lineOf);
  heads.forEach(function (h) { io.observe(h); });
  lines.forEach(function (l) { if (owned.indexOf(l) < 0) io.observe(l); });
})();
