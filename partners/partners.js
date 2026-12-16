/* Mortgage Referral Program: tabs, figures, form */
(function () {
  var d = document, $ = function (i) { return d.getElementById(i); };
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- tabs: #agents, #brokers, #developers open their tab ---- */
  var list = d.querySelector('.pr-tabs'), tabs = [].slice.call(d.querySelectorAll('.pr-tab')), cur = -1;
  var ids = tabs.map(function (t) { return t.getAttribute('aria-controls'); });
  function pill(still) {
    var t = tabs[cur]; if (!t) return;
    if (still) list.classList.add('is-set');
    list.style.setProperty('--tx', t.offsetLeft + 'px'); list.style.setProperty('--tw', t.offsetWidth + 'px');
    if (still) { void list.offsetWidth; list.classList.remove('is-set'); }
  }
  function show(i, user) {
    if (i === cur) return;
    cur = i;
    tabs.forEach(function (t, k) {
      var on = k === i, p = $(ids[k]);
      t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1;
      p.hidden = !on; p.classList.toggle('is-new', on && !!user);
    });
    pill(!user);
  }
  function role(id) { var r = $('pr-r-' + id); if (r) r.checked = true; }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { show(i, true); role(ids[i]); history.replaceState(history.state, '', '#' + ids[i]); });
    t.addEventListener('keydown', function (e) {
      var n = { ArrowRight: (i + 1) % 3, ArrowLeft: (i + 2) % 3, Home: 0, End: 2 }[e.key];
      if (n === undefined) return;
      e.preventDefault(); tabs[n].focus(); tabs[n].click();
    });
  });
  function fromHash(user) {
    var i = ids.indexOf(location.hash.slice(1)); if (i < 0) return false;
    show(i, user); role(ids[i]);
    scrollTo({ top: list.getBoundingClientRect().top + scrollY - 108, behavior: user && !RM ? 'smooth' : 'auto' });
    return true;
  }
  show(Math.max(0, ids.indexOf(location.hash.slice(1))), false);
  if (ids.indexOf(location.hash.slice(1)) >= 0) addEventListener('load', function () { pill(true); fromHash(false); });
  addEventListener('hashchange', function () { fromHash(true); });
  addEventListener('resize', function () { pill(true); });
  if (d.fonts && d.fonts.ready) d.fonts.ready.then(function () { pill(true); });

  /* ---- in-page links glide ---- */
  d.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href="#apply"],a[href="#process"]'); if (!a || e.metaKey || e.ctrlKey) return;
    var t = $(a.getAttribute('href').slice(1)); if (!t) return;
    e.preventDefault();
    if (a.dataset.prRole) role(a.dataset.prRole);
    scrollTo({ top: t.getBoundingClientRect().top + scrollY, behavior: RM ? 'auto' : 'smooth' });
    history.replaceState(history.state, '', a.getAttribute('href'));
  });

  /* ---- scenes start when their card is on screen ---- */
  var cards = [].slice.call(d.querySelectorAll('.pr-ocs .nm-oc'));
  if (RM || !('IntersectionObserver' in window)) cards.forEach(function (c) { c.classList.add('is-in'); });
  else {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }); }, { threshold: .4 });
    cards.forEach(function (c) { io.observe(c); });
  }

  /* ---- form ----
     There is no server or CRM yet, so the form hands the details over to WhatsApp (or email) instead of pretending to send them.
     TODO: when the destination is decided, post `data()` there and change the note and the final message. */
  var form = $('prForm'), done = $('prDone');
  var v = function (k) { return $('pr-' + k).value.trim(); };
  var rules = {
    name: function () { return v('name').length >= 2; },
    phone: function () { var n = v('phone').replace(/\D/g, '').length; return n >= 7 && n <= 15; },
    email: function () { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v('email')); },
    ok: function () { return $('pr-ok').checked; }
  };
  function check(k, soft) {
    var ok = rules[k](), el = form.querySelector('[data-f="' + k + '"]');
    if (ok) el.classList.remove('is-err'); else if (!soft) el.classList.add('is-err');
    $('pr-' + k).setAttribute('aria-invalid', el.classList.contains('is-err') ? 'true' : 'false');
    return ok;
  }
  Object.keys(rules).forEach(function (k) {
    var i = $('pr-' + k);
    i.addEventListener('input', function () { check(k, true); });
    i.addEventListener('change', function () { check(k, true); });
    if (k !== 'ok') i.addEventListener('blur', function () { if (i.value.trim()) check(k); });
  });
  function data() {
    return ['Partner application', 'Role: ' + form.elements.role.value, 'Name: ' + v('name')]
      .concat(v('company') ? ['Company: ' + v('company')] : [], ['Phone: ' + v('phone'), 'Email: ' + v('email')]).join('\n');
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var bad = Object.keys(rules).filter(function (k) { return !check(k); });
    if (bad.length) { $('pr-' + bad[0]).focus(); return; }
    var t = encodeURIComponent(data());
    $('prWa').href = 'https://wa.me/971542449656?text=' + t;
    $('prMl').href = 'mailto:support@lenty.com?subject=' + encodeURIComponent('Partner application') + '&body=' + t;
    window.open($('prWa').href, '_blank', 'noopener');
    $('prDoneT').textContent = 'One step left, ' + v('name').split(/\s+/)[0];
    form.hidden = true; done.hidden = false; done.focus({ preventScroll: true });
  });
  $('prBack').addEventListener('click', function () { done.hidden = true; form.hidden = false; $('pr-name').focus(); });
})();
