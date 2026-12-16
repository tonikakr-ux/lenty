#!/usr/bin/env python3
"""Builds partners/index.html (Mortgage Referral Program).
Shell (head CSS, header, How it works, Why Lenty scenes, footer, scripts) = about/index.html;
FAQ and the bank logo ribbon = homepage. New sections live in partners/partners.css and partners/partners.js.
Edit texts here, never in partners/index.html (it is overwritten). Run after any change in about/index.html,
partners/*.css, partners/*.js or assets/:  python3 tools/partners-page/build.py"""
import hashlib, html, json, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf-8').read()
ABOUT, HOME = rd('about/index.html'), rd('index.html')
E = lambda t: html.escape(t, quote=False)
ver = lambda f: hashlib.sha1(rd(f).encode()).hexdigest()[:10]
URL = 'https://lenty.com/partners'
WA = 'https://wa.me/971542449656'

def svg(p, s=16, w=1.7):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
UR = svg('<path d="M7 17 17 7M7 7h10v10"></path>')
CK = lambda s, c='': svg(f'<path{c} pathLength="1" d="m5 12 5 5 9-10"></path>', s, 2.6)

def one(s, a, b):
    assert s.count(a) >= 1, ('missing', a[:90])
    return s.replace(a, b, 1)
def words(t):
    return ' '.join(f'<span class="w">{E(w)}</span>' for w in t.split(' '))
def cta(t='Apply to Partner', light=False, href='#apply', extra=''):
    c = 'background: #efe3c7; color: #002c1f' if light else 'background: #002c1f; color: #efe3c7'
    return f'<a href="{href}" class="cta" style="{c}"{extra}>{t} <span class="disc">{UR}</span></a>'
def head(tag, hid, title, lead=None):
    s = f'''  <div class="ab-head">
    <span class="rv wv tag">{E(tag)}</span>
    <h2 id="{hid}" class="h2 wd ab-h">{words(title)}</h2>
  </div>
  <div class="ab-mid">
    <span aria-hidden="true" class="ln ab-line"></span>
  </div>
'''
    return s + (f'  <p class="rv pr-lead">{lead}</p>\n' if lead else '')

# ---------------------------------------------------------------- texts (source: lenty.com/partners)
WAYS = [
 dict(id='agents', name='Real Estate Agents', short='Agents', img='solutions/self-employed-partners.jpg', pos='50% 30%', size=(862, 1078),
  h='Buyers. Ready to Close.',
  lead='We help buyers secure mortgages so you can close with confidence.',
  b=[('48-hour pre-approval', 'A clear bank decision before the deal deadline.'),
     ('Your clients stay yours', 'We handle mortgages, never compete for your listings or clients.'),
     ('One dedicated advisor', 'A named contact who knows every case and is always reachable.'),
     ('Full case visibility', 'Track every application and stay ahead of deadlines.')],
  f=[('1', 'Named advisor for every partner'), ('WhatsApp', 'Send a case in one message'), ('Mortgage-only', 'No competition for your listings')]),
 dict(id='brokers', name='Mortgage Brokers', short='Brokers', img='solutions/self-employed-owner.jpg', pos='50% 30%', size=(864, 1080),
  h='More Banks. More Approvals.',
  lead='Access more lenders and expert support for complex mortgage cases.',
  b=[('Access to 20+ UAE banks', 'Submit applications across our full lender panel.'),
     ('Support on complex cases', 'Expert help with self-employed, non-resident and high-value applications.'),
     ('Real-time case tracking', 'Follow every application without chasing updates.'),
     ('Faster case handling', 'Keep applications moving and protect client relationships.')],
  f=[('20+', 'UAE banks on our active panel'), ('1', 'Named advisor per case'), ('Complex cases', 'Self-employed, non-residents, high LTV')]),
 dict(id='developers', name='Real Estate Developers', short='Developers', img='blog/harbour-gold.jpg', pos='50% 50%', size=(800, 600),
  h='Buyers. Ready to Buy.',
  lead='We qualify buyers early to help your property sales progress.',
  b=[('Qualified buyers', 'Screen buyers early, so your team focuses on serious leads.'),
     ('On-site mortgage support', 'Our advisors can support your sales team at show suites and events.'),
     ('Off-plan and ready-unit expertise', 'Support from Oqood registration to completion financing.'),
     ('Flexible partnership', 'A structure tailored to your volume and service needs.')],
  f=[('Early', 'Buyer pre-qualification in your sales cycle'), ('On-site', 'Advisory available at your show suite'), ('Off-plan', 'And ready-unit expertise')]),
]
FAQS = [
 ('Do you work with independent brokers or only agencies?', 'Both. Individual agents and brokers are welcome, and you don’t need to represent a named agency. We look at how we can add value to your clients, not at the size of your firm.'),
 ('Does Lenty compete with my agency for listings or leads?', 'No. We are a mortgage-only advisory firm, not involved in listings, rentals or lead generation. Your client relationships stay yours: we step in for the mortgage and step back out once it’s resolved.'),
 ('How does the referral process work, and what are the commission terms?', 'You refer a client by WhatsApp or email, and we take it from there. Commission is discussed individually during your onboarding call, because it depends on the partnership type and volume. We don’t publish fixed rates.'),
 ('How quickly will my clients get a pre-approval decision?', 'It depends on the client’s profile and the bank. Salaried applicants with all documents ready move fastest. Self-employed, non-resident and high-LTV cases take longer, and we tell you the expected timeline from the start.'),
 ('Is there an exclusivity requirement to partner with Lenty?', 'No, not for standard agent and broker partnerships. You’re free to use other mortgage advisors. For larger developer partnerships exclusivity options may be discussed, but they are never a requirement.'),
]
TITLE = 'Mortgage Referral Program for Agents, Brokers and Developers | Lenty'
DESC = 'Partner with Lenty: one named mortgage advisor across 20+ UAE banks for your clients. For real estate agents, mortgage brokers and developers. No exclusivity required.'

# ---------------------------------------------------------------- 1. hero
HERO = f'''<section class="bl ab-top" aria-labelledby="h-pr">
  <div class="bl-hero">
  <div class="bl-hero__ph" aria-hidden="true"><img src="../images/hero.jpg" alt="" width="2048" height="992" fetchpriority="high"><canvas class="ht" data-ht="top" data-ht-a=".3" aria-hidden="true"></canvas></div>
  <div class="bl-hero__c">
<nav aria-label="Breadcrumb" class="bl__bc">
  <ol>
    <li><a href="../index.html">Home</a></li>
    <li aria-hidden="true" class="bl__sep">/</li>
    <li><span aria-current="page" class="bl__cur">Partners</span></li>
  </ol>
</nav>
  <div class="bl__top">
    <span class="bl__tag wv tag" data-wv-delay="1000">For partners</span>
    <h1 id="h-pr" class="h2 bl__title">{words('Mortgage Referral Program')}</h1>
  </div>
  <div class="bl__mid">
    <span aria-hidden="true" class="bl__line"></span>
    <p class="bl__lead">Your clients deserve faster approvals. Partner with Lenty to close more deals<br class="br-d"> and serve buyers better, without the paperwork.</p>
    <div class="bl__cta pr-acts">{cta(light=True)}</div>
  </div>
  </div>
  </div>
</section>
'''

# ---------------------------------------------------------------- 2. the Lenty advantage + lender panel
# Paper cards with live scenes: the Options component of the solution pages (mortgages/solution.css: nm-oc, sc-*)
def scene(kind, body):
    return f'<div class="sc sc--{kind}" aria-hidden="true"><div class="sc-st">{body}</div></div>'
PICK = 10
S_PANEL = scene('pn', '<span class="sc-tag sc-k">Lender panel</span><span class="pr-dots">' + ''.join(
    f'<i{" class=" + chr(34) + "is-pick" + chr(34) if j == PICK else ""} style="--d: {.4 + (j % 7) * .07 + j // 7 * .12:.2f}s">{CK(16, " class=" + chr(34) + "sc-ck" + chr(34)) if j == PICK else ""}</i>' for j in range(21)) + '</span>')
S_ONE = scene('one', '<i class="pr-bub"></i><span class="pr-msg"><span class="pr-ava"><svg viewBox="0 0 56 56" fill="currentColor"><circle cx="28" cy="22" r="9"></circle><path d="M10 50c1.500-11 8-16 18-16s16.500 5 18 16z"></path></svg></span><span class="pr-msg__t"><span class="sc-k">Your advisor</span><i style="--d: .9s; width: 100%"></i><i style="--d: 1.05s; width: 68%"></i></span><b></b></span>')
S_OPEN = scene('lk', '<i class="pr-disc"></i><svg class="pr-lock" viewBox="0 0 144 168" fill="none"><path class="pr-lock__s" d="M40 64V50a32 32 0 0 1 64 0v50"></path><rect class="pr-lock__b" x="16" y="74" width="112" height="86" rx="16"></rect><g class="pr-lock__k"><circle cx="72" cy="111" r="10"></circle><path d="M72 114v18"></path></g></svg>')
STATS = [('20+ UAE banks', 'Each client’s case goes to the right one.', S_PANEL),
         ('1 named advisor', 'Knows your clients and your deals.', S_ONE),
         ('No exclusivity', 'You’re free to use other mortgage advisors.', S_OPEN)]
RIBBON = re.search(r'<div class="bk__mq">.*?</ul></div></div>', HOME, re.S).group(0).replace('url(images/', 'url(../images/')
ADV = f'''<!-- ===== THE LENTY ADVANTAGE ===== -->
<section class="ab-sec ab-sec--dark pr-adv" aria-labelledby="h-adv">
{head('The Lenty advantage', 'h-adv', 'One named advisor, across 20+ UAE banks', 'One expert-led team handles the bank submissions, the document chase<br class="br-d"> and the follow-up, so you focus on closing.')}  <div class="nm-ocs pr-ocs">
''' + ''.join(f'''    <article class="nm-oc rv">
      {sc}
      <div class="nm-oc__b"><h3>{E(t)}</h3><p>{E(x)}</p></div>
    </article>
''' for t, x, sc in STATS) + f'''  </div>
  <div class="bk pr-bk"><p class="bk__t">Full access to our lender panel</p>{RIBBON}</div>
</section>
'''

# ---------------------------------------------------------------- 3. three ways to partner (tabs)
def panel(w, i):
    b = ''.join(f'<li><h4>{E(t)}</h4><p>{E(x)}</p></li>' for t, x in w['b'])
    f = ''.join(f'<div><dt>{E(x)}</dt><dd>{E(n)}</dd></div>' for n, x in w['f'])
    return f'''  <div class="pr-pn" role="tabpanel" id="{w['id']}" aria-labelledby="tab-{w['id']}" tabindex="-1">
    <div class="pr-pn__g">
      <div class="pr-pn__ph"><img src="../images/{w['img']}" alt="" width="{w['size'][0]}" height="{w['size'][1]}" loading="lazy" style="object-position: {w['pos']}"></div>
      <div class="pr-pn__t">
        <h3>{E(w['h'])}</h3>
        <p class="pr-pn__l">{E(w['lead'])}</p>
        <ul class="pr-bn">{b}</ul>
        {cta(extra=f' data-pr-role="{w["id"]}"')}
      </div>
    </div>
    <dl class="pr-fx">{f}</dl>
  </div>
'''
WAYS_S = f'''<!-- ===== THREE WAYS TO PARTNER: tabs; #agents, #brokers, #developers open their tab ===== -->
<section class="ab-sec ab-sec--cream pr-ways" id="partner" aria-labelledby="h-ways">
{head('Three ways to partner', 'h-ways', 'Built for the professionals who move Dubai property')}  <div class="pr-tabs" role="tablist" aria-label="Three ways to partner"><i class="pr-tabs__p" aria-hidden="true"></i>''' + ''.join(
 f'<button type="button" role="tab" class="pr-tab" id="tab-{w["id"]}" aria-controls="{w["id"]}" aria-selected="{"false" if i else "true"}"{" tabindex=-1" if i else ""}><span class="pr-tab__l">{w["name"]}</span><span class="pr-tab__s" aria-hidden="true">{w["short"]}</span></button>' for i, w in enumerate(WAYS)).replace('tabindex=-1', 'tabindex="-1"') + '</div>\n' + ''.join(panel(w, i) for i, w in enumerate(WAYS)) + '</section>\n'

# ---------------------------------------------------------------- 4. process = How it works with four steps
HOW = ABOUT[ABOUT.index('<section id="how"'):ABOUT.index('</main>')]
arts = re.findall(r'<article class="hw-card".*?</article>', HOW, re.S)
CALL = re.search(r'<div class="hw-sc hw-sc--call">.*?</span></span></div></div>', arts[0], re.S).group(0)
ok = lambda t: f'<span class="hw-ok">{svg("<path d=" + chr(34) + "m5 12 5 5 9-10" + chr(34) + "/>", 12, 3)} {t}</span>'
gl = lambda r, l: f'<span class="hw-gl" style="--r:{r}deg;width:54%;height:70%;left:{l}%;top:13%"></span>'
SC1 = f'<div class="hw-sc pr-sc">{gl(8, 28)}<div class="hw-vp pr-frm"><small>New partner</small><strong>Your inquiry</strong><i style="--k:0">Name</i><i style="--k:1">Role</i><i style="--k:2">Firm</i>{ok("Sent")}</div></div>'
SC3 = f'<div class="hw-sc pr-sc">{gl(-8, 18)}<div class="hw-vp pr-agr"><small>Partnership</small><strong>Agreement</strong><span class="hw-ln" style="width:100%;--k:0"></span><span class="hw-ln" style="width:82%;--k:1"></span><span class="hw-ln" style="width:92%;--k:2"></span><span class="pr-sig"><svg viewBox="0 0 96 32" fill="none" aria-hidden="true"><path pathLength="1" d="M3 24c9-18 16-22 17-15s-9 17-4 16 11-13 15-12-3 11 2 10 8-9 12-8 0 7 5 6 9-6 14-5 8 4 29 1"></path></svg><em>{svg("<path d=" + chr(34) + "m5 12 5 5 9-10" + chr(34) + "/>", 16, 2.6)}</em></span></div></div>'
PERSON = svg('<circle cx="12" cy="8" r="4"/><path d="M4 20c1-4 4-6 8-6s7 2 8 6"/>', 18, 1.6)
SC4 = f'<div class="hw-sc hw-sc--pay">{gl(7, 28)}<div class="hw-tx"><small>WhatsApp or email</small><strong>First client</strong><div class="hw-rt"><span class="hw-nd">{PERSON}</span><span class="hw-pt"><i></i></span><span class="hw-nd hw-nd--s pr-l">L</span><small>You</small><small>Lenty</small></div>{ok("We take it from here")}</div></div>'
STEPS = [('Submit your inquiry', 'Fill in the short form below: who you are, your role and your firm.', SC1),
         ('Introductory call', 'Our partnerships team gets in touch to discuss the right format for your business.', CALL),
         ('Onboarding & agreement', 'We agree the terms, introduce your named advisor and set up how you send us clients.', SC3),
         ('Refer your first client', 'Send a client by WhatsApp or email. We handle documents, banks and status updates.', SC4)]
s = HOW
s = re.sub(r'<h2 id="h-how".*?</h2>', f'<h2 id="h-how" class="h2 wd how__title">{words("From inquiry")}<br>{words("to first deal.")}</h2>', s, flags=re.S)
s = one(s, '>How it works</span>', '>The process</span>')
s = re.sub(r'<li><button type="button" class="hw__st".*</button></li>', lambda m: '\n'.join(
    f'<li><button type="button" class="hw__st" data-hw-go="{i}" aria-label="Step {i+1}: {E(n)}"><span class="hw__dot"></span><span class="hw__name">{E(n)}</span></button></li>' for i, (n, _, _) in enumerate(STEPS)), s, count=1, flags=re.S)
s = one(s, '<ol class="hw__steps">', '<p class="pr-hwl">Most partners go from first contact to first referral within a week.</p>\n        <ol class="hw__steps">')
s = re.sub(r'(<div class="hw__act">).*?(</div>)', lambda m: m.group(1) + cta() + m.group(2), s, count=1, flags=re.S)
phs = re.findall(r'\s*<div class="hw__ph[^>]*><img[^>]*></div>', s)
for x in phs[4:]:
    s = s.replace(x, '', 1)
new = '\n'.join(f'        <article class="hw-card"{" aria-hidden=" + chr(34) + "true" + chr(34) if i else ""} data-i="{i}" style="--hw-z:{i};--hw-r:0deg"><div class="hw-card__s">{sc}<div class="hw-card__b"><h3 class="hw-card__name">{E(n)}</h3><p class="hw-card__text">{E(t)}</p></div></div></article>' for i, (n, t, sc) in enumerate(STEPS))
s = s[:s.index(arts[0])].rstrip() + '\n' + new + s[s.index(arts[-1]) + len(arts[-1]):]
PROCESS = '<!-- ===== THE PROCESS: How it works with four partner steps ===== -->\n<span id="process" class="pr-anchor"></span>\n' + one(s, 'class="hw"', 'class="hw pr-hw"').strip() + '\n'

# ---------------------------------------------------------------- 5. why Lenty: dark cards, scenes from About + two new ones
BANKS = re.search(r'<span class="wy wy--bk".*?</span></span></span>', ABOUT, re.S)
BANKS = ABOUT[ABOUT.index('<span class="wy wy--bk"'):]; BANKS = BANKS[:BANKS.index('<span class="ab-why__ln"')].strip()
pill = lambda t, x, y, r, d: f'<span class="wy-pl" style="--x: {x}px; --y: {y}px; --r: {r}deg; --d: {d}s">{t}</span>'
W1 = '<span class="wy wy--pl" aria-hidden="true"><span class="wy-st">' + pill('Listings', 12, 18, -6, .2) + pill('Rentals', 178, 6, 5, .35) + pill('Investments', 148, 154, -4, .5) + f'<span class="wy-pl wy-pl--w" style="--x: 60px; --y: 82px; --r: -2deg; --d: 0.95s"><i>{CK(14, " class=" + chr(34) + "wy-ck" + chr(34))}</i>Mortgages</span></span></span>'
W2 = '<span class="wy" aria-hidden="true"><span class="wy-st"><span class="wy-sun pr-sun"></span><svg class="pr-clk" viewBox="0 0 168 168" fill="none"><circle class="pr-clk__f" cx="84" cy="84" r="80"></circle><circle class="pr-clk__t" cx="84" cy="84" r="66"></circle><circle class="pr-clk__a" pathLength="1" cx="84" cy="84" r="66" transform="rotate(-90 84 84)"></circle><path class="pr-clk__h" d="M84 84V50"></path><path class="pr-clk__m" d="M84 84V34"></path><circle class="pr-clk__c" cx="84" cy="84" r="5"></circle></svg><span class="wy-bk wy-bk--on pr-clk__ok">' + CK(14, ' class="wy-ck"') + '</span></span></span>'
W4 = '<span class="wy" aria-hidden="true"><span class="wy-st"><span class="wy-sun pr-sun pr-sun--r"></span><span class="pr-adr"><img src="../images/nazar.jpg" alt="" loading="lazy" width="768" height="1376"></span><span class="wy-pl wy-pl--w" style="--x: 28px; --y: 158px; --r: -2deg; --d: 0.95s"><i class="pr-one">1</i>Named advisor per client</span></span></span>'
WHYS = [('Mortgage-only focus', 'No sales, rentals or investments. We never compete with your agency, and your clients remain your clients.', W1),
        ('Speed when deadlines matter', 'We work to your client’s deadline and say upfront how long each bank takes.', W2),
        ('Full panel, the right bank', 'With 20+ UAE banks, we find the one whose rules fit each client’s profile.', BANKS),
        ('Human, expert-led service', 'A qualified mortgage advisor handles every client, not a chatbot or an automated system.', W4)]
WHY = f'''<!-- ===== WHY LENTY ===== -->
<section class="ab-sec ab-sec--dark" aria-labelledby="h-why">
{head('Why Lenty', 'h-why', 'The mortgage partner UAE professionals trust.', 'An independent, licensed mortgage advisory practice that does one thing: mortgages.')}  <div class="ab-why pr-why">
''' + ''.join(f'''    <div class="ab-why__c rv">
      {sc}
      <span class="ab-why__ln" aria-hidden="true"></span>
      <div class="ab-why__b"><h3 class="ab-why__t">{E(t)}</h3><p class="ab-why__x">{E(x)}</p></div>
    </div>
''' for t, x, sc in WHYS) + '  </div>\n</section>\n'

# ---------------------------------------------------------------- 6. FAQ: homepage section
f = re.search(r'<section id="faq".*?</section>', HOME, re.S).group(0).replace('src="images/', 'src="../images/').replace('href="faq/', 'href="../faq/')
f = re.sub(r'<h2 id="h-faq".*?</h2>', f'<h2 id="h-faq" class="h2 wd faq__title">{words("Questions we get asked first")}</h2>', f, flags=re.S)
f = re.sub(r'<p class="rv faq__lead">.*?</p>', '<p class="rv faq__lead">What agents, brokers and developers ask before they apply.</p>', f, flags=re.S)
tpl = re.search(r'(<details class="faq__item" name="faq")[^>]*(><summary class="faq__q"><span>).*?(</span>.*?<p class="faq__a">).*?(</p></details>)', f, re.S)
f = re.sub(r'\s*<details.*</details>', lambda m: '\n' + '\n'.join('      ' + tpl.group(1) + (' open' if i == 0 else '') + tpl.group(2) + E(q) + tpl.group(3) + E(a) + tpl.group(4) for i, (q, a) in enumerate(FAQS)), f, count=1, flags=re.S)
f = re.sub(r'<p class="faq__card-d">.*?</p>', '<p class="faq__card-d">Our team is on WhatsApp during UAE business hours.</p>', f, flags=re.S)
f = re.sub(r'<a href="#book" class="cta".*?</a>', lambda m: cta(), f, count=1, flags=re.S)
FAQ = '<!-- ===== FAQ: homepage section, partner questions ===== -->\n' + f + '\n'

# ---------------------------------------------------------------- 7. apply (final CTA with the form) + 8. footer
WAI = re.search(r'<span class="wai".*?</svg></span>', f, re.S).group(0)
ML = svg('<rect x="3" y="5" width="18" height="14" rx="2"></rect><path d="m4 7 8 6 8-6"></path>', 20, 1.6)
TL = svg('<path d="M5 4h4l1.500 5-2.500 1.500a11 11 0 0 0 5.500 5.500L15 13.500l5 1.500v4a1 1 0 0 1-1 1A15 15 0 0 1 4 5a1 1 0 0 1 1-1z"></path>', 20, 1.6)
def fld(k, lab, typ, ph, ac, err='', opt=False):
    o = ' <span>(optional)</span>' if opt else ''
    e = f'<p class="pr-f__m" id="pr-{k}-e">{err}</p>' if err else ''
    d = f' aria-describedby="pr-{k}-e"' if err else ''
    return f'<div class="pr-f" data-f="{k}"><label for="pr-{k}">{lab}{o}</label><input id="pr-{k}" name="{k}" type="{typ}" placeholder="{ph}" autocomplete="{ac}"{d}>{e}</div>'
roles = ''.join(f'<input type="radio" name="role" id="pr-r-{w["id"]}" value="{w["name"][:-1]}"{" checked" if i == 0 else ""}><label for="pr-r-{w["id"]}">{w["short"][:-1]}</label>' for i, w in enumerate(WAYS))
ct = lambda h, ic, a, b, x='': f'<a href="{h}" class="pr-ct"{x}><span class="pr-ct__i">{ic}</span><span class="pr-ct__t"><span>{a}</span><b>{b}</b></span>{svg("<path d=" + chr(34) + "M7 17 17 7M7 7h10v10" + chr(34) + "></path>", 18, 1.6)}</a>'
APPLY = f'''<section id="apply" aria-labelledby="h-apply" class="lf-cta pr-apply" style="position: relative; z-index: 1; color: #efe3c7">
  <div class="ab-head pr-apply__h">
    <span class="rv wv tag">Apply to partner</span>
    <h2 id="h-apply" class="h2 wd ab-h">{words('Start the conversation today.')}</h2>
  </div>
  <div class="ab-mid"><span aria-hidden="true" class="ln ab-line"></span></div>
  <p class="rv pr-lead">Tell us about your business or message us on WhatsApp or email.<br class="br-d"> No commitment, just a first conversation.</p>
  <div class="pr-box">
    <div class="pr-box__f">
      <form id="prForm" class="pr-form" novalidate>
        <fieldset class="pr-role"><legend>I am a</legend><div>{roles}</div></fieldset>
        <div class="pr-form__g">
          {fld('name', 'Full name', 'text', 'Your name', 'name', 'Enter your full name')}
          {fld('company', 'Company', 'text', 'Your firm', 'organization', opt=True)}
          {fld('phone', 'Phone number', 'tel', '+971 50 123 4567', 'tel', 'Enter a valid phone number')}
          {fld('email', 'Email', 'email', 'you@company.com', 'email', 'Enter a valid email, e.g. name@example.com')}
        </div>
        <div class="pr-f pr-f--ok" data-f="ok"><label><input type="checkbox" id="pr-ok" name="ok" aria-describedby="pr-ok-e"><i aria-hidden="true">{svg('<path d="m5 12 5 5 9-10"></path>', 12, 3)}</i><span>I agree to the <a href="../legal/#terms" target="_blank" rel="noopener">Terms</a> and <a href="../legal/#privacy" target="_blank" rel="noopener">Privacy Policy</a></span></label><p class="pr-f__m" id="pr-ok-e">Please accept the Terms and Privacy Policy</p></div>
        <button type="submit" class="cta pr-send" style="background: #efe3c7; color: #002c1f">Apply to Partner <span class="disc">{UR}</span></button>
        <p class="pr-note">Opens WhatsApp with your details filled in</p>
      </form>
      <div class="pr-done" id="prDone" role="status" tabindex="-1" hidden>
        <h3 id="prDoneT">One step left</h3>
        <p>Your details are ready in WhatsApp. Press send there and our partnerships team will reply.</p>
        <div><a id="prWa" href="{WA}" target="_blank" rel="noopener" class="pr-dk">Open WhatsApp</a><a id="prMl" href="mailto:support@lenty.com" class="pr-dk">Send by email instead</a><button type="button" id="prBack" class="pr-dk">Edit details</button></div>
      </div>
    </div>
    <address class="pr-box__c">
      <div><h3>Prefer to talk directly?</h3><p>A named advisor replies, not a call centre.</p></div>
      <div>{ct(WA, WAI, 'WhatsApp', 'Message us', ' target="_blank" rel="noopener"')}{ct('mailto:support@lenty.com', ML, 'Email', 'support@lenty.com')}{ct('tel:+971542449656', TL, 'Phone', '+971 54 244 9656')}</div>
    </address>
  </div>
</section>
'''
tail = ABOUT[ABOUT.index('</main>'):]
tail = re.sub(r'<section id="book".*?</section>\n', lambda m: APPLY, tail, count=1, flags=re.S)
tail = re.sub(r'<a href="\./" class="lf-nl" aria-current="page">About Lenty', '<a href="../about/" class="lf-nl">About Lenty', tail)
tail = re.sub(r'<a href="[^"]*" class="lf-nl">Partner programme', '<a href="./" class="lf-nl" aria-current="page">Partner programme', tail)
tail = one(tail, "N=6;", "N=4;")
tail = one(tail, " if(n===0){var tm=", " if(n===1){var tm=")
tail = one(tail, '</body>', f'<script src="partners.js?v={ver("partners/partners.js")}"></script>\n</body>')

# ---------------------------------------------------------------- head + assembly
h = ABOUT[:ABOUT.index('</head>')]
h = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)}</title>', h)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(DESC)}">', h)
h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(TITLE), h)
h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), h)
h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + URL, h)
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "name": "Mortgage Referral Program", "url": URL, "description": DESC},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]},
    {"@type": "Organization", "name": "Lenty Mortgage Consultant L.L.C.", "url": "https://lenty.com", "telephone": "+971542449656", "email": "support@lenty.com",
     "address": {"@type": "PostalAddress", "streetAddress": "Tameem House, Office 2803, Barsha Heights", "addressLocality": "Dubai", "addressCountry": "AE"}},
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://lenty.com/"}, {"@type": "ListItem", "position": 2, "name": "Partners", "item": URL}]}]}
h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', h, flags=re.S)
h += f'<script>document.documentElement.classList.add("pr-js","sc-js")</script>\n<link rel="stylesheet" href="../mortgages/solution.css?v={ver("mortgages/solution.css")}">\n<link rel="stylesheet" href="partners.css?v={ver("partners/partners.css")}">\n'
hdr = ABOUT[ABOUT.index('</head>'):ABOUT.index('<main id="top">')]
hdr = re.sub(r'href="[^"]*"( class="(?:nl|mnav__a)"[^>]*>Partners<)', r'href="./" aria-current="page"\1', hdr)
out = h + hdr + '<main id="top">\n' + HERO + ADV + WAYS_S + PROCESS + WHY + FAQ + tail
open(os.path.join(ROOT, 'partners/index.html'), 'w', encoding='utf-8').write(out)
print('partners', len(out))
