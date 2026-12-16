#!/usr/bin/env python3
"""Builds pre-approval/index.html (Mortgage pre-approval).
Shell (head CSS, header, How it works, final CTA, footer, scripts) = about/index.html;
FAQ section and the Get pre-approval form = homepage. New styles live in pre-approval/pre-approval.css.
Edit texts here, never in pre-approval/index.html (it is overwritten). Run after any change in about/index.html,
index.html (FAQ, form), mortgages/solution.css or assets/:  python3 tools/pre-approval-page/build.py"""
import hashlib, html, json, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf-8').read()
ABOUT, HOME = rd('about/index.html'), rd('index.html')
E = lambda t: html.escape(t, quote=False)
ver = lambda f: hashlib.sha1(rd(f).encode()).hexdigest()[:10]
URL = 'https://lenty.com/pre-approval'
WA = 'https://wa.me/971542449656'

def svg(p, s=16, w=1.7):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
UR = svg('<path d="M7 17 17 7M7 7h10v10"></path>')
TICK = svg('<path d="m5 12 5 5 9-10"></path>', 12, 3)
def one(s, a, b):
    assert s.count(a) >= 1, ('missing', a[:90])
    return s.replace(a, b, 1)
def sub1(pat, rep, s):
    s, n = re.subn(pat, rep if callable(rep) else (lambda m: rep), s, count=1, flags=re.S)
    assert n == 1, ('no match', pat[:90])
    return s
def words(t):
    return ' '.join(f'<span class="w">{E(w)}</span>' for w in t.split(' '))
def cta(light=False, cls=''):
    c = 'background: #efe3c7; color: #002c1f' if light else 'background: #002c1f; color: #efe3c7'
    return f'<a href="#pre-approval" data-pa class="cta{cls}" style="{c}">Get Pre-Approval <span class="disc">{UR}</span></a>'

# ---------------------------------------------------------------- texts
TITLE = 'Mortgage Pre-Approval in Dubai | Lenty'
DESC = 'Know your budget before you buy. Get a mortgage pre-approval in Dubai with guidance from a dedicated Lenty advisor.'
WHY = [('Know Your Budget', 'Understand your borrowing capacity before you start viewing properties.'),
       ('Be Ready to Act', 'Make offers with a clearer understanding of your financing options.')]
STEPS = [('Share Your Details', 'Tell us about your income and property plans.'),
         ('We Review Your Profile', 'Your advisor assesses your situation and identifies suitable lenders.'),
         ('Get Your Pre-Approval', 'We prepare and submit your application to the bank.')]
# answers: facts from lenty.com/pre-approval and lenty.com/faq, checked 16.12.2026
FAQS = [('What is mortgage pre-approval?', 'It’s the bank’s conditional confirmation of how much it will lend you, before you choose a property. Final approval follows once you’ve picked a home and the bank has valued it.'),
        ('What documents do I need?', 'Your passport, plus your residence visa and Emirates ID if you live in the UAE. You’ll also need a salary certificate and payslips, or company documents if you own a business, six months of bank statements and consent to an AECB credit report check.'),
        ('How long does pre-approval take?', 'Usually a few working days once your file is complete. The exact time depends on the bank.'),
        ('How long is pre-approval valid?', 'Usually 30 to 60 days, depending on the bank. If you need longer to find a property, it can be renewed with fresh bank statements.')]

# ---------------------------------------------------------------- 1. hero
HERO = f'''<section class="bl ab-top" aria-labelledby="h-pa">
  <div class="bl-hero">
  <div class="bl-hero__ph" aria-hidden="true"><img src="../images/hero.jpg" alt="" width="2048" height="992" fetchpriority="high"><canvas class="ht" data-ht="top" data-ht-a=".3" aria-hidden="true"></canvas></div>
  <div class="bl-hero__c">
<nav aria-label="Breadcrumb" class="bl__bc">
  <ol>
    <li><a href="../index.html">Home</a></li>
    <li aria-hidden="true" class="bl__sep">/</li>
    <li><span aria-current="page" class="bl__cur">Pre-approval</span></li>
  </ol>
</nav>
  <div class="bl__top">
    <span class="bl__tag wv tag" data-wv-delay="1000">Pre-approval</span>
    <h1 id="h-pa" class="h2 bl__title">{words('Know Your Budget')}<br class="pv-br"> {words('Before You Buy.')}</h1>
  </div>
  <div class="bl__mid">
    <span aria-hidden="true" class="bl__line"></span>
    <p class="bl__lead">Get a mortgage pre-approval with guidance from a dedicated Lenty advisor.</p>
    <div class="bl__cta pv-act">{cta(light=True)}</div>
  </div>
  </div>
  </div>
</section>
'''

# ---------------------------------------------------------------- 2. why: two paper cards (nm-oc, sc-* of mortgages/solution.css)
# budget: a white dial, the green arc is what the bank may lend, the gold point is where your budget sits
S_DIAL = '''<div class="sc" aria-hidden="true"><div class="sc-st pv-st"><i class="pv-gl pv-gl--l"></i><svg class="pv-dial" viewBox="0 0 240 132" fill="none"><path class="pv-dial__w" d="M12 120a108 108 0 0 1 216 0a12 12 0 0 1-12 12H24a12 12 0 0 1-12-12z"></path><path class="pv-dial__t" pathLength="100" d="M40 112a80 80 0 0 1 160 0"></path><path class="pv-dial__a" pathLength="100" d="M40 112a80 80 0 0 1 160 0"></path><g class="pv-dial__p"><circle cx="40" cy="112" r="12"></circle></g></svg></div></div>'''
# ready: a white home on a glass disc, the gold seal lands on it
S_HOME = f'''<div class="sc" aria-hidden="true"><div class="sc-st pv-st"><i class="pv-gl pv-gl--r"></i><svg class="pv-home" viewBox="0 0 176 160" fill="none"><path class="pv-home__w" d="M80.500 7.500a12 12 0 0 1 15 0l66 53a12 12 0 0 1 4.500 9.400V146a12 12 0 0 1-12 12H22a12 12 0 0 1-12-12V69.900a12 12 0 0 1 4.500-9.400z"></path><path class="pv-home__d" d="M68 158v-46a20 20 0 0 1 40 0v46z"></path></svg><span class="sc-seal pv-seal">{svg('<path class="sc-ck" pathLength="1" d="m5 12 5 5 9-10"></path>', 24, 2.4)}</span></div></div>'''
WHY_S = f'''<!-- ===== WHY GET PRE-APPROVED ===== -->
<section class="ab-sec ab-sec--cream pv-why" aria-labelledby="h-why">
  <div class="ab-head">
    <span class="rv wv tag">Why get pre-approved</span>
    <h2 id="h-why" class="h2 wd ab-h">{words('Buy with Clarity.')}<br class="pv-br"> {words('Negotiate with Confidence.')}</h2>
  </div>
  <div class="ab-mid">
    <span aria-hidden="true" class="ln ab-line"></span>
  </div>
  <div class="nm-ocs pv-ocs">
''' + ''.join(f'''    <article class="nm-oc rv">
      {sc}
      <div class="nm-oc__b"><h3>{E(t)}</h3><p>{E(x)}</p></div>
    </article>
''' for (t, x), sc in zip(WHY, (S_DIAL, S_HOME))) + '  </div>\n</section>\n'

# ---------------------------------------------------------------- 3. How it works with three steps
HOW = ABOUT[ABOUT.index('<section id="how"'):ABOUT.index('</main>')]
arts = re.findall(r'<article class="hw-card".*?</article>', HOW, re.S)
SC3 = re.search(r'<div class="hw-sc hw-sc--appr">.*?</div></div>', arts[2], re.S).group(0)
SC1 = f'<div class="hw-sc pv-sc"><span class="hw-gl" style="--r:8deg;width:54%;height:70%;left:28%;top:13%"></span><div class="hw-vp pv-frm"><small>New enquiry</small><strong>Your details</strong><i style="--k:0">Income</i><i style="--k:1">Property plans</i><span class="hw-ok">{TICK} Shared</span></div></div>'
# the bank matching scene without rates: this page quotes no numbers it cannot back up
SC2 = re.search(r'<div class="hw-sc hw-sc--bank">.*?</div></div>(?=<div class="hw-card__b">)', arts[1], re.S).group(0)
SC2, n = re.subn(r'<span>\d\.\d\d%</span>', '<span class="pv-ln"></span>', SC2)
assert n == 3
s = HOW
s = sub1(r'<h2 id="h-how".*?</h2>', f'<h2 id="h-how" class="h2 wd how__title">{words("From Enquiry")}<br>{words("to Pre-Approval.")}</h2>', s)
s = sub1(r'<li><button type="button" class="hw__st".*</button></li>', '\n'.join(
    f'<li><button type="button" class="hw__st" data-hw-go="{i}" aria-label="Step {i+1}: {E(n)}"><span class="hw__dot"></span><span class="hw__name"><span class="pv-n">0{i+1}</span>{E(n)}</span></button></li>' for i, (n, _) in enumerate(STEPS)), s)
s = sub1(r'(<div class="hw__act">).*?(</div>)', lambda m: m.group(1) + cta() + m.group(2), s)
phs = re.findall(r'\s*<div class="hw__ph[^>]*><img[^>]*></div>', s)
assert len(phs) == 6
for x in (phs[0], phs[2], phs[5]):
    s = s.replace(x, '', 1)
s = one(s, '<div class="hw__ph">', '<div class="hw__ph is-on">')
NB = '<span class="pv-nb">Pre-Approval</span>'
new = '\n'.join(f'        <article class="hw-card"{" aria-hidden=" + chr(34) + "true" + chr(34) if i else ""} data-i="{i}" style="--hw-z:{i};--hw-r:0deg"><div class="hw-card__s">{sc}<div class="hw-card__b"><h3 class="hw-card__name"><span class="pv-cn" aria-hidden="true">0{i+1}</span>{E(n).replace("Pre-Approval", NB)}</h3><p class="hw-card__text">{E(t)}</p></div></div></article>' for i, ((n, t), sc) in enumerate(zip(STEPS, (SC1, SC2, SC3))))
s = s[:s.index(arts[0])].rstrip() + '\n' + new + s[s.index(arts[-1]) + len(arts[-1]):]
HOW_S = '<!-- ===== HOW IT WORKS: three steps ===== -->\n' + one(s, 'class="hw"', 'class="hw pv-hw"').strip() + '\n'

# ---------------------------------------------------------------- 4. FAQ: homepage section, four questions
f = re.search(r'<section id="faq".*?</section>', HOME, re.S).group(0).replace('src="images/', 'src="../images/').replace('href="faq/', 'href="../faq/')
f = sub1(r'<h2 id="h-faq".*?</h2>', f'<h2 id="h-faq" class="h2 wd faq__title">{words('Clear answers')}<br class="pv-br"> {words('before you apply')}</h2>', f)
f = sub1(r'\s*<p class="rv faq__lead">.*?</p>', '', f)
tpl = re.search(r'(<details class="faq__item" name="faq")[^>]*(><summary class="faq__q"><span>).*?(</span>.*?<p class="faq__a">).*?(</p></details>)', f, re.S)
f = sub1(r'\s*<details.*</details>', '\n' + '\n'.join('      ' + tpl.group(1) + (' open' if i == 0 else '') + tpl.group(2) + E(q) + tpl.group(3) + E(a) + tpl.group(4) for i, (q, a) in enumerate(FAQS)), f)
f = sub1(r'<p class="faq__card-d">.*?</p>', '<p class="faq__card-d">Our team is on WhatsApp during UAE business hours.</p>', f)
f = sub1(r'<div class="faq__acts">.*?</div>', f'<div class="faq__acts"><a href="{WA}" target="_blank" rel="noopener" class="cta" style="background: #002c1f; color: #efe3c7">Message an advisor <span class="disc">{UR}</span></a></div>', f)
FAQ = '<!-- ===== FAQ ===== -->\n' + one(f, 'class="faq"', 'class="faq pv-faq"') + '\n'

# ---------------------------------------------------------------- 5. final CTA + footer + form
tail = ABOUT[ABOUT.index('</main>'):]
book = re.search(r'<section id="book".*?</section>', tail, re.S).group(0)
b = sub1(r'(<span class="rv lf-tag wv tag">).*?(</span>)', lambda m: m.group(1) + 'Get started' + m.group(2), book)
b = sub1(r'(<h2 id="h-book"[^>]*>).*?(</h2>)', lambda m: m.group(1) + words('Ready to Know Your Buying Power?') + m.group(2), b)
b = sub1(r'(<p class="rv"[^>]*>).*?(</p>)', lambda m: m.group(1) + 'Take the first step towards your property purchase with Lenty.' + m.group(2), b)
b = sub1(r'<a href="#" class="cta rv".*?</a>', cta(light=True, cls=' rv'), b)
tail = tail.replace(book, b, 1)
tail = sub1(r'<a href="\./" class="lf-nl" aria-current="page">About Lenty', '<a href="../about/" class="lf-nl">About Lenty', tail)
tail = one(tail, 'N=6;', 'N=3;')
tail = sub1(r"\n if\(n===0\)\{var tm=.*?\},RM\?0:1700\)\}", '', tail)      # the call timer: no call scene here
FORM = HOME[HOME.index('<!-- ===== Get pre-approval form ===== -->'):]
FORM = FORM[:FORM.index('</script>') + 9].replace('href="legal/', 'href="../legal/')
assert 'id="pa"' in FORM and 'lentyPreApproval' in FORM
SCENES = '''<script>
/* Why get pre-approved: each scene starts when its card is on screen */
(function () {
  var cards = [].slice.call(document.querySelectorAll('.pv-ocs .nm-oc'));
  if (!('IntersectionObserver' in window)) { cards.forEach(function (c) { c.classList.add('is-in'); }); return; }
  var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }); }, { threshold: .4 });
  cards.forEach(function (c) { io.observe(c); });
})();
</script>'''
tail = one(tail, '</body>', FORM + '\n' + SCENES + '\n</body>')

# ---------------------------------------------------------------- head + assembly
h = ABOUT[:ABOUT.index('</head>')]
h = sub1(r'<title>.*?</title>', f'<title>{E(TITLE)}</title>', h)
h = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(DESC)}">', h)
h = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', h)
for p, v in (('title', html.escape(TITLE)), ('description', html.escape(DESC)), ('url', URL)):
    h = re.sub(rf'(<meta property="og:{p}" content=")[^"]*', lambda m: m.group(1) + v, h)
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "name": "Mortgage pre-approval", "url": URL, "description": DESC},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]},
    {"@type": "Organization", "name": "Lenty Mortgage Consultant L.L.C.", "url": "https://lenty.com", "telephone": "+971542449656", "email": "support@lenty.com",
     "address": {"@type": "PostalAddress", "streetAddress": "Tameem House, Office 2803, Barsha Heights", "addressLocality": "Dubai", "addressCountry": "AE"}},
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://lenty.com/"}, {"@type": "ListItem", "position": 2, "name": "Pre-approval", "item": URL}]}]}
h = sub1(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', h)
h += f'<script>document.documentElement.classList.add("sc-js")</script>\n<link rel="stylesheet" href="../mortgages/solution.css?v={ver("mortgages/solution.css")}">\n<link rel="stylesheet" href="pre-approval.css?v={ver("pre-approval/pre-approval.css")}">\n'
hdr = ABOUT[ABOUT.index('</head>'):ABOUT.index('<main id="top">')]
page = hdr + '<main id="top">\n' + HERO + WHY_S + HOW_S + FAQ + tail
# this page carries the form itself: header button opens it here, menu and footer links point to this page
page = page.replace('<a href="../index.html#pre-approval" class="cta hcta"', '<a href="#pre-approval" data-pa class="cta hcta"')
page = re.sub(r'<a href="\.\./index\.html#pre-approval" class="(nl|mnav__a|lf-nl)"', r'<a href="./" aria-current="page" class="\1"', page)
page = page.replace('href="../about/" aria-current="page"', 'href="../about/"')
assert '../index.html#pre-approval' not in page
open(os.path.join(ROOT, 'pre-approval/index.html'), 'w', encoding='utf-8').write(h + page)
print('pre-approval', len(h + page))
