/* LENTY · Get pre-approval form: one file for every page (17.12.2026). Styles: .pa in the page head.
   Opens over the current page from [data-pa] and from any link to #pre-approval; the link itself (home page with the form open)
   stays as a fallback without JS. The capture phase runs before the page transition, so no cover and no loader play. */
(function () {
  if (document.getElementById('pa')) return;
  var ROOT = new URL('../', document.currentScript.src).href;
  document.body.insertAdjacentHTML('beforeend', `<div class="pa" id="pa" aria-hidden="true">
  <div class="pa__bg" data-pa-close></div>
  <div class="pa__card" tabindex="-1" role="dialog" aria-modal="true" aria-labelledby="paTitle" aria-describedby="paLead">
    <button class="pa__x" type="button" aria-label="Close" data-pa-close><svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9"/></svg></button>
    <header class="pa__head">
      <h2 class="pa__title" id="paTitle">Get your pre-approval</h2>
      <p class="pa__lead" id="paLead">Leave your details and a Lenty advisor will check your eligibility and get back to you shortly.</p>
    </header>
    <form class="pa__form" id="paForm" novalidate>
      <div class="pa__f" data-paf="name">
        <label class="pa__lab" for="paName">Full name</label>
        <div class="pa__box"><input class="pa__in" id="paName" name="name" type="text" autocomplete="name" autocapitalize="words" placeholder="e.g. Sarah Ahmed" aria-describedby="paNameErr"></div>
        <p class="pa__msg" id="paNameErr">Enter your full name</p>
      </div>
      <div class="pa__f" data-paf="phone">
        <label class="pa__lab" for="paPhone">Phone number</label>
        <div class="pa__box pa__box--tel">
          <div class="pa__cc"><span id="paCcVal">+971</span><svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg><select id="paCc" name="code" aria-label="Country code"></select></div>
          <input class="pa__in" id="paPhone" name="phone" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="50 123 4567" aria-describedby="paPhoneErr">
        </div>
        <p class="pa__msg" id="paPhoneErr">Enter a valid phone number</p>
      </div>
      <div class="pa__f" data-paf="email">
        <label class="pa__lab" for="paEmail">Email</label>
        <div class="pa__box"><input class="pa__in" id="paEmail" name="email" type="email" inputmode="email" autocomplete="email" autocapitalize="off" spellcheck="false" placeholder="you@example.com" aria-describedby="paEmailErr"></div>
        <p class="pa__msg" id="paEmailErr">Enter a valid email, e.g. name@example.com</p>
      </div>
      <div class="pa__f">
        <label class="pa__lab" for="paCity">Property location <span class="pa__opt">(optional)</span></label>
        <div class="pa__box"><select class="pa__in pa__sel" id="paCity" name="city" required><option value="" disabled selected>Select emirate</option></select><span class="pa__chev"><svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg></span></div>
      </div>
      <fieldset class="pa__f">
        <legend class="pa__lab">How should we contact you?</legend>
        <div class="pa__seg" id="paSeg"></div>
      </fieldset>
      <div class="pa__f" data-paf="ok">
        <label class="pa__ok">
          <input type="checkbox" id="paOk" name="ok" aria-describedby="paOkErr">
          <span class="pa__box-c" aria-hidden="true"><svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 6.2l2.3 2.3 4.7-5"/></svg></span>
          <span>I agree to the <a href="${ROOT}legal/#terms" target="_blank" rel="noopener">Terms</a> and <a href="${ROOT}legal/#privacy" target="_blank" rel="noopener">Privacy Policy</a></span>
        </label>
        <p class="pa__msg" id="paOkErr">Please accept the Terms and Privacy Policy</p>
      </div>
      <div class="pa__act">
        <button class="cta pa__send" id="paSend" type="submit">Get my pre-approval <span class="disc"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="7" y1="17" x2="17" y2="7"></line><polyline points="7 7 17 7 17 17"></polyline></svg><span class="pa__spin"></span></span></button>
        <p class="pa__note">Free · No credit check</p>
      </div>
    </form>
    <div class="pa__done" role="status" aria-live="polite">
      <div class="pa__ic"><svg width="32" height="32" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 16.5l5.5 5.5L24 11"/></svg></div>
      <div class="pa__dt"><h2 id="paDoneT">Thank you</h2><p id="paDoneP"></p></div>
      <button class="pa__back" type="button" data-pa-close>Back to the site <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg></button>
    </div>
  </div>
</div>`);
  var pa = document.getElementById('pa');
  var html = document.documentElement, card = pa.querySelector('.pa__card'), form = document.getElementById('paForm'), send = document.getElementById('paSend');
  var $ = function (id) { return document.getElementById(id); };
  var CC = [['United Arab Emirates', '+971'], ['Saudi Arabia', '+966'], ['Qatar', '+974'], ['Kuwait', '+965'], ['Oman', '+968'], ['Bahrain', '+973'], ['United Kingdom', '+44'], ['India', '+91'], ['Pakistan', '+92'], ['Egypt', '+20'], ['Russia', '+7'], ['Ukraine', '+380'], ['Germany', '+49'], ['France', '+33'], ['United States / Canada', '+1']];
  var CITY = ['Dubai', 'Abu Dhabi', 'Sharjah', 'Ajman', 'Ras Al Khaimah', 'Fujairah', 'Umm Al Quwain', 'Not decided yet'];
  var WAY = [['call', 'Call'], ['whatsapp', 'WhatsApp'], ['email', 'Email']];
  var cc = $('paCc'), phone = $('paPhone');
  cc.innerHTML = CC.map(function (c) { return '<option value="' + c[1] + '">' + c[0] + ' ' + c[1] + '</option>'; }).join('');
  $('paCity').insertAdjacentHTML('beforeend', CITY.map(function (c) { return '<option>' + c + '</option>'; }).join(''));
  $('paSeg').innerHTML = WAY.map(function (w, i) { return '<input type="radio" name="way" id="paW-' + w[0] + '" value="' + w[0] + '"' + (i ? '' : ' checked') + '><label for="paW-' + w[0] + '">' + w[1] + '</label>'; }).join('');

  cc.addEventListener('change', function () { $('paCcVal').textContent = cc.value; phone.placeholder = cc.value === '+971' ? '50 123 4567' : 'Phone number'; check('phone', true); });
  phone.addEventListener('input', function () {
    if (cc.value !== '+971') return;
    var d = phone.value.replace(/\D/g, '').replace(/^0/, '').slice(0, 9);
    phone.value = [d.slice(0, 2), d.slice(2, 5), d.slice(5)].filter(Boolean).join(' ');
  });

  var digits = function () { return phone.value.replace(/\D/g, '').replace(/^0/, ''); };
  var rules = {
    name: function () { return $('paName').value.trim().length >= 2; },
    phone: function () { var d = digits(); return cc.value === '+971' ? /^[2-9]\d{7,8}$/.test(d) : d.length >= 6 && d.length <= 13; },
    email: function () { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test($('paEmail').value.trim()); },
    ok: function () { return $('paOk').checked; }
  };
  var box = function (k) { return pa.querySelector('[data-paf="' + k + '"]'); };
  var tried = false;
  function check(k, soft) {
    var ok = rules[k](), el = box(k);
    if (ok) el.classList.remove('is-err'); else if (!soft || el.classList.contains('is-err')) el.classList.add('is-err');
    el.querySelector('input').setAttribute('aria-invalid', el.classList.contains('is-err') ? 'true' : 'false');
    return ok;
  }
  [['name', 'paName'], ['phone', 'paPhone'], ['email', 'paEmail']].forEach(function (p) {
    var i = $(p[1]);
    i.addEventListener('blur', function () { if (i.value.trim() || tried) check(p[0]); });
    i.addEventListener('input', function () { check(p[0], true); });
  });
  $('paOk').addEventListener('change', function () { check('ok', !tried); });

  form.addEventListener('submit', function (e) {
    e.preventDefault(); tried = true;
    var bad = Object.keys(rules).filter(function (k) { return !check(k); });
    if (bad.length) { box(bad[0]).querySelector('input').focus(); return; }
    var data = { name: $('paName').value.trim(), phone: cc.value + ' ' + phone.value, email: $('paEmail').value.trim(), city: $('paCity').value, contact: form.way.value, page: location.href };
    send.classList.add('is-load'); send.disabled = true;
    /* TODO: send `data` to the CRM / email endpoint here */
    setTimeout(function () { send.classList.remove('is-load'); send.disabled = false; done(data); }, 1200);
  });

  function done(d) {
    var first = d.name.split(/\s+/)[0] || '';
    $('paDoneT').textContent = first ? 'Thank you, ' + first : 'Thank you';
    var p = $('paDoneP'), b = document.createElement('b');
    p.textContent = { call: 'An advisor will call you on ', whatsapp: 'An advisor will message you on WhatsApp at ', email: 'An advisor will email you at ' }[d.contact];
    b.textContent = d.contact === 'email' ? d.email : d.phone;
    p.appendChild(b); p.appendChild(document.createTextNode(' shortly to talk through your pre-approval.'));
    pa.classList.add('is-done');
    pa.querySelector('.pa__back').focus();
  }

  var last = null;
  function open() {
    if (pa.classList.contains('is-open')) return;
    last = document.activeElement;
    var gap = innerWidth - html.clientWidth;
    if (gap > 0) html.style.paddingRight = gap + 'px';
    html.classList.add('pa-lock');
    pa.classList.add('is-open'); pa.setAttribute('aria-hidden', 'false');
    var desk = matchMedia('(min-width: 601px) and (hover: hover)').matches && !pa.classList.contains('is-done');
    setTimeout(function () { (desk ? $('paName') : card).focus({ preventScroll: true }); }, 120);
  }
  function close() {
    pa.classList.remove('is-open'); pa.setAttribute('aria-hidden', 'true');
    html.classList.remove('pa-lock'); html.style.paddingRight = '';
    if (location.hash === '#pre-approval') try { history.replaceState(null, '', location.pathname + location.search); } catch (_) {}
    if (pa.classList.contains('is-done')) setTimeout(reset, 400);
    if (last && last.focus) last.focus({ preventScroll: true });
  }
  function reset() {
    form.reset(); $('paCcVal').textContent = '+971'; phone.placeholder = '50 123 4567'; tried = false;
    pa.querySelectorAll('.is-err').forEach(function (f) { f.classList.remove('is-err'); });
    pa.classList.remove('is-done');
  }
  window.lentyPreApproval = { open: open, close: close };

  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-pa-close]') && pa.contains(e.target)) { close(); return; }
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (e.target.closest('[data-pa],a[href$="#pre-approval"]')) { e.preventDefault(); open(); }
  }, true);
  document.addEventListener('keydown', function (e) {
    if (!pa.classList.contains('is-open')) return;
    if (e.key === 'Escape') { close(); return; }
    if (e.key !== 'Tab') return;
    var f = Array.prototype.filter.call(card.querySelectorAll('button,input,select,a[href]'), function (n) { return n.offsetParent && !n.disabled; });
    if (!f.length) return;
    var a = f[0], z = f[f.length - 1];
    if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
    else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
  });
  function fromHash() { if (location.hash === '#pre-approval') open(); }
  addEventListener('hashchange', fromHash);
  if (html.classList.contains('ld-on')) addEventListener('lenty:loaded', fromHash, { once: true }); else fromHash();
})();
