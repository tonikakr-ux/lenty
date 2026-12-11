#!/usr/bin/env python3
"""Build mortgages/<slug>/index.html for every solution page.
Shell (head CSS, header, How it works, CTA, footer, scripts) = about/index.html.
Reviews, FAQ and Mortgages cards = homepage markup. New sections = mortgages/solution.css.
Run from the repo root: python3 tools/solution-pages/build.py && python3 tools/solution-pages/pdfs.py
Edit page texts in pages.py, never in mortgages/<slug>/index.html (they are overwritten)."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from pages import PAGES, IC, HOW_DEFAULT_4

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ABOUT = open(os.path.join(ROOT, 'about/index.html'), encoding='utf-8').read()
HOME = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
BY = {p['slug']: p for p in PAGES}
E = lambda t: html.escape(t, quote=False)
A = lambda t: html.escape(t, quote=True)

def up(s):
    """about/ is one level deep; solution pages are two."""
    return s.replace('"../', '"../../').replace("'../", "'../../").replace('(../', '(../../')

CK = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"></path></svg>'
ARR = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"></path></svg>'
UR = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M7 7h10v10"></path></svg>'
DL = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v12M6 10l6 6 6-6M5 20h14"></path></svg>'

def words(t):
    return ' '.join(f'<span class="w">{E(w)}</span>' for w in t.split(' '))

def head(tag, hid, title, lead=None, dark=False):
    s = f'''  <div class="ab-head">
    <span class="rv wv tag">{E(tag)}</span>
    <h2 id="{hid}" class="h2 wd ab-h">{words(title)}</h2>
  </div>
  <div class="ab-mid">
    <span aria-hidden="true" class="ln ab-line"></span>
  </div>
'''
    if lead:
        s += f'  <p class="rv sp-lead">{E(lead)}</p>\n'
    return s

# ---------------------------------------------------------------- pieces from about / homepage
HEAD = ABOUT[:ABOUT.index('</head>')]
HEADER = ABOUT[ABOUT.index('<!-- ===== HEADER'):ABOUT.index('<main id="top">')]
WHY = ABOUT[ABOUT.index('<!-- ===== WHY LENTY'):ABOUT.index('<!-- ===== TEAM')]
HOW = ABOUT[ABOUT.index('<!-- ===== HOW IT WORKS'):ABOUT.index('</main>')]
TAIL = ABOUT[ABOUT.index('</main>'):]
HOW_CTA = re.findall(r'<a [^>]*class="cta"[^>]*>.*?</a>', HOW, re.S)[0]

REV = re.search(r'<section id="reviews".*?</section>', HOME, re.S).group(0)
FAQ = re.search(r'<section id="faq".*?</section>', HOME, re.S).group(0)
MORT = re.search(r'<section id="mortgages".*?</section>', HOME, re.S).group(0)
MC4 = {}
for m in re.finditer(r'<a href="[^"]*" class="mc4 rv"[^>]*>.*?</a>', MORT, re.S):
    name = re.search(r'class="mc4-t"[^>]*>([^<]*)<', m.group(0)).group(1)
    MC4[html.unescape(name)] = m.group(0)

def fix_root(s):
    return (s.replace('src="images/', 'src="../../images/').replace('href="faq/', 'href="../../faq/')
             .replace('href="blog/', 'href="../../blog/'))

# ---------------------------------------------------------------- sections
def hero(p):
    cta = up(HOW_CTA).replace('background: #002c1f; color: #efe3c7', 'background: #efe3c7; color: #002c1f')
    return f'''<section class="bl ab-top" aria-labelledby="h-sp">
  <div class="bl-hero">
  <div class="bl-hero__ph" aria-hidden="true"><img src="../../images/hero.jpg" alt="" width="2048" height="992" fetchpriority="high"></div>
  <div class="bl-hero__c">
<nav aria-label="Breadcrumb" class="bl__bc">
  <ol>
    <li><a href="../../index.html">Home</a></li>
    <li aria-hidden="true" class="bl__sep">/</li>
    <li><a href="../../index.html#mortgages">Mortgages</a></li>
    <li aria-hidden="true" class="bl__sep">/</li>
    <li><span aria-current="page" class="bl__cur">{E(p['card'])}</span></li>
  </ol>
</nav>
  <div class="bl__top">
    <span class="bl__tag wv tag" data-wv-delay="1000">{E(p['tag'])}</span>
    <h1 id="h-sp" class="h2 bl__title">{words(p['h1'])}</h1>
  </div>
  <div class="bl__mid">
    <span aria-hidden="true" class="bl__line"></span>
    <p class="bl__lead">{E(p['lead'])}</p>
    <div class="sp-hero-cta">{cta}</div>
  </div>
  </div>
  </div>
</section>
'''

def challenge(p):
    li = ''
    for i, (t, x) in enumerate(p['problems']):
        li += f'''      <li class="cd-i" style="--d: {i*3}s"><span class="cd-n">0{i+1}</span><div><h3 class="cd-t">{E(t)}</h3><p class="cd-x">{E(x)}</p></div><i class="cd-b" aria-hidden="true"></i><label class="cd-hit"><input type="radio" name="cd-pick" aria-label="{A(t)}"></label></li>\n'''
    ss = ''
    for i, (t, x) in enumerate(p['fixes']):
        ss += f'''        <div class="cd-s" style="--d: {i*3}s"><span class="cd-big" aria-hidden="true">0{i+1}</span><h3>{E(t)}</h3><p>{E(x)}</p></div>\n'''
    return f'''<!-- ===== WHY BANKS SAY NO: problem list → live solution panel ===== -->
<section class="ab-sec ab-sec--cream" aria-labelledby="h-ch">
{head('The challenge', 'h-ch', 'Why banks say no, and how we get to yes', p['ch_lead'])}  <div class="cd rv">
    <ol class="cd-l">
{li}    </ol>
    <span class="cd-ar" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"></path></svg></span>
    <div class="cd-p" aria-live="polite">
      <div class="cd-top"><span class="cd-lb">What we do</span><span class="cd-ok">{CK}Approved</span></div>
      <div class="cd-ss">
{ss}      </div>
    </div>
  </div>
</section>
'''

def ico(name, size=None):
    s = f' width="{size}" height="{size}"' if size else ''
    return f'<svg{s} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[name]}</svg>'

def who(p):
    cards = ''
    for t, x, chip, icon, img, alt in p['who']:
        if img:
            media = f'<div class="sp-who__m"><img src="../../images/solutions/{img}" alt="{A(alt)}" width="864" height="1080" loading="lazy" decoding="async">'
        else:
            media = f'<div class="sp-who__m sp-who__m--ic">{ico(icon)}'
        cards += f'''    <article class="sp-who__c rv">
      {media}<span class="sp-chip"><i>{CK}</i>{E(chip)}</span></div>
      <div class="sp-who__t"><h3>{E(t)}</h3><p>{E(x)}</p></div>
    </article>
'''
    return f'''<!-- ===== WHO IT'S FOR ===== -->
<section class="ab-sec ab-sec--paper" aria-labelledby="h-who">
{head('Who it’s for', 'h-who', p['who_h'], p['who_lead'])}  <div class="sp-in sp-who">
{cards}  </div>
</section>
'''

def visual(v):
    kind = v[0]
    if kind == 'rows':
        rows = ''.join(f'<div class="sp-row" style="--k: {i}"><i>{CK}</i>{E(a)}<b>{E(b)}</b></div>' for i, (a, b) in enumerate(v[2]))
        return f'<div class="sp-opt__v" aria-hidden="true"><span class="sp-opt__k">{E(v[1])}</span>{rows}</div>'
    if kind == 'ring':
        pct, label, l1, l2 = v[1], v[2], v[3], v[4]
        off = round(302 * (1 - pct / 100))
        return (f'<div class="sp-ringw" aria-hidden="true"><div class="sp-ring"><svg viewBox="0 0 120 120" width="136" height="136">'
                f'<circle cx="60" cy="60" r="48" fill="none" stroke="#ddd5c2" stroke-width="14"></circle>'
                f'<circle cx="60" cy="60" r="48" fill="none" stroke="#c2a15b" stroke-width="14" stroke-dasharray="302" stroke-dashoffset="{off}" style="--o: {off}"></circle></svg>'
                f'<span>{E(label)}</span></div><div class="sp-leg"><span><i></i>{E(l1)}</span><span><i></i>{E(l2)}</span></div></div>')
    if kind == 'bars':
        bars = ''.join(f'<i class="sp-bar" style="--k: {i}; height: {h}%"></i>' for i, h in enumerate(v[2]))
        return f'<div class="sp-opt__v sp-bars" aria-hidden="true"><span class="sp-opt__k">{E(v[1])}</span><div class="sp-bars__g">{bars}</div></div>'

def options(p):
    cards = ''
    for t, x, fit, v in p['opts']:
        cards += f'''    <article class="sp-opt__c rv">
      {visual(v)}
      <div class="sp-opt__b"><h3>{E(t)}</h3><p>{E(x)}</p></div>
      <p class="sp-opt__fit"><b>Best if</b> {E(fit)}</p>
    </article>
'''
    more = ''
    if p.get('opt_more'):
        lbl, slug = p['opt_more']
        more = f'  <div class="sp-opt__more rv"><a href="../{slug}/" class="sp-th">{E(lbl)} {ARR}</a></div>\n'
    return f'''<!-- ===== OPTIONS ===== -->
<section class="ab-sec ab-sec--cream" aria-labelledby="h-opt">
{head('Options', 'h-opt', p['opt_h'], p['opt_lead'])}  <div class="sp-in sp-opt">
{cards}  </div>
{more}</section>
'''

def docs(p):
    a = p['art']
    s_rows = ''.join(f'<span class="r"><span class="dl-line" style="--k: {i+1}; width: {w}%"></span><b>{E(v)}</b></span>'
                     for i, (v, w) in enumerate(zip(a['s'][1], (100, 80, 90))))
    art = f'''<div class="dl-box"><div class="dl-art" aria-hidden="true">
          <div class="sp-doc sp-doc--a" style="--r: -8deg">
            <span class="sp-tick sp-tick--a dl-pop" style="--k: .2s">{CK}</span>
            <span class="sp-doc__k">{E(a['a'][0])}</span>
            <span class="sp-doc__t">{E(a['a'][1])}</span>
            <span class="dl-line" style="--k: 0; width: 90%"></span><span class="dl-line" style="--k: 1; width: 70%"></span><span class="dl-line" style="--k: 2; width: 80%"></span>
            <div class="sp-doc__bars"><i class="sp-bar" style="--k: 0; height: 40%"></i><i class="sp-bar" style="--k: 1; height: 60%"></i><i class="sp-bar" style="--k: 2; height: 50%"></i><i class="sp-bar" style="--k: 3; height: 80%"></i><i class="sp-bar" style="--k: 4; height: 100%"></i></div>
          </div>
          <div class="sp-doc sp-doc--b" style="--r: 6deg">
            <svg class="sp-clip" width="22" height="44" viewBox="0 0 22 44" fill="none" stroke="#8a6c2c" stroke-width="2" stroke-linecap="round"><path d="M15 14v18a5 5 0 0 1-10 0V9a3.5 3.5 0 0 1 7 0v21a1.5 1.5 0 0 1-3 0V14"></path></svg>
            <span class="sp-doc__k">{E(a['b'])}</span>
            <span class="dl-line" style="--k: 1; width: 80%"></span><span class="dl-line" style="--k: 2; width: 60%"></span>
            <span class="dl-stamp">{E(a['stamp'])}</span>
          </div>
          <div class="sp-doc sp-doc--s" style="--r: 8deg">
            <span class="sp-doc__k">{E(a['s'][0])}</span>
            {s_rows}
          </div>
          <div class="sp-doc sp-doc--id" style="--r: -3deg">
            <span class="sp-doc__ph"><span class="sp-tick sp-tick--id dl-pop" style="--k: 1.2s">{CK}</span></span>
            <span style="display: grid; gap: 10px"><span class="sp-doc__k">{E(a['id'])}</span><span class="dl-line" style="--k: 3; width: 90%"></span><span class="dl-line" style="--k: 4; width: 60%"></span></span>
          </div>
          <span class="sp-ready dl-pop" style="--k: 1.6s"><i>{CK}</i>8 of 8 ready</span>
        </div></div>'''
    tabs, lists = '', ''
    for i, (lbl, items) in enumerate(p['tabs']):
        sel = 'true' if i == 0 else 'false'
        tabs += f'<button type="button" role="tab" class="sp-tab" id="sp-tab-{i}" aria-controls="sp-list-{i}" aria-selected="{sel}"{"" if i == 0 else " tabindex=\"-1\""}>{E(lbl)}</button>'
        li = ''.join(f'<li><button type="button" class="sp-ck__i" aria-pressed="false"><span class="sp-ck__o">{CK}</span><span class="sp-ck__t"><b>{E(t)}</b><small>{E(s)}</small></span></button></li>' for t, s in items)
        lists += f'<ul class="sp-ck__l" role="tabpanel" id="sp-list-{i}" aria-labelledby="sp-tab-{i}"{"" if i == 0 else " hidden"}>{li}</ul>\n          '
    n = sum(len(x[1]) for x in p['tabs'])
    return f'''<!-- ===== DOCUMENTS: papers animation + tick-off checklist ===== -->
<section class="ab-sec ab-sec--paper" aria-labelledby="h-docs">
{head('Documents', 'h-docs', 'What you’ll need to apply', p['docs_lead'])}  <div class="sp-in">
    <div class="dl rv">
      <div class="dg">
        {art}
        <div class="sp-ck">
          <div class="sp-tabs" role="tablist" aria-label="Document groups">{tabs}</div>
          {lists}<div class="sp-ck__dl"><a href="checklist.pdf" download class="cta" style="background: #002c1f; color: #efe3c7">Download checklist <span class="disc">{DL}</span></a><span>PDF · {n} documents</span></div>
        </div>
      </div>
    </div>
  </div>
</section>
'''

def how(p):
    s = up(HOW)
    texts = re.findall(r'<p class="hw-card__text">.*?</p>', s)
    for i, t in enumerate(p['how']):
        if t is None:
            continue
        s = s.replace(texts[i], f'<p class="hw-card__text">{E(t)}</p>', 1)
    if p.get('step4'):
        n = p['step4']
        s = s.replace('aria-label="Step 4: Keys"', f'aria-label="Step 4: {n}"').replace('<span class="hw__name">Keys</span>', f'<span class="hw__name">{n}</span>').replace('<h3 class="hw-card__name">Keys</h3>', f'<h3 class="hw-card__name">{n}</h3>').replace('<b>Welcome home</b>', '<b>All done</b>')
    return s

def reviews(p):
    s = REV
    arts = re.findall(r'<article class="rvw__card">.*?</article>', s, re.S)[:12]
    first = [a for name in p['reviews_first'] for a in arts if name in a]
    rest = [a for a in arts if a not in first]
    arts = first + rest
    dup = [a.replace('<article class="rvw__card">', '<article class="rvw__card" aria-hidden="true">', 1).replace('rel="noopener">', 'rel="noopener" tabindex="-1">') for a in arts]
    start = s[:s.index('<div class="rvw__track">') + len('<div class="rvw__track">')]
    return '<!-- ===== REVIEWS: homepage section ===== -->\n' + fix_root(start) + '\n' + '\n'.join(arts + dup) + '\n    </div>\n  </div>\n</section>\n'

def faq(p):
    s = FAQ
    s = re.sub(r'<h2 id="h-faq".*?</h2>', f'<h2 id="h-faq" class="h2 wd faq__title">{words(p["faq_h"])}</h2>', s, flags=re.S)
    s = re.sub(r'<p class="rv faq__lead">.*?</p>', f'<p class="rv faq__lead">{E(p["faq_lead"])}</p>', s)
    tpl = re.search(r'(<details class="faq__item" name="faq"><summary class="faq__q"><span>)(.*?)(</span>.*?<p class="faq__a">)(.*?)(</p></details>)', s, re.S)
    items = []
    for i, (q, a) in enumerate(p['faq']):
        it = tpl.group(1) + E(q) + tpl.group(3) + E(a) + tpl.group(5)
        if i == 0:
            it = it.replace('name="faq">', 'name="faq" open>', 1)
        items.append('      ' + it)
    s = re.sub(r'\s*<details.*</details>', '\n' + '\n'.join(items), s, count=1, flags=re.S)
    return '<!-- ===== FAQ: homepage section, questions for this situation ===== -->\n' + fix_root(s) + '\n'

def related(p):
    cards = ''
    for slug in p['related']:
        q = BY[slug]
        a = MC4[q['card']]
        a = re.sub(r'^<a href="[^"]*"', f'<a href="../{slug}/"', a, count=1)
        cards += '    ' + a + '\n'
    return f'''<!-- ===== OTHER SITUATIONS: homepage Mortgages cards ===== -->
<section class="ab-sec ab-sec--paper" aria-labelledby="h-more">
{head('More solutions', 'h-more', 'Other situations we handle')}  <div class="sp-in" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px">
{cards}  </div>
</section>
'''

SCRIPT = '''<script>
/* solution page: document checklist — tabs switch the group, each item ticks on and off */
(function () {
  var box = document.querySelector('.sp-ck'); if (!box) return;
  var tabs = box.querySelectorAll('.sp-tab');
  function pick(i) {
    tabs.forEach(function (t, k) {
      var on = k === i; t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1;
      var l = document.getElementById(t.getAttribute('aria-controls')); if (l) l.hidden = !on;
    });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { pick(i); });
    t.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      var n = (i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length; pick(n); tabs[n].focus();
    });
  });
  box.querySelectorAll('.sp-ck__i').forEach(function (b) {
    b.addEventListener('click', function () { b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); });
  });
})();
</script>
'''

def jsonld(p):
    url = f"https://lenty.com/mortgages/{p['slug']}"
    g = [
        {"@type": "WebPage", "name": p['h1'], "url": url, "description": p['desc']},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faq']]},
        {"@type": "Organization", "name": "Lenty Mortgage Consultant L.L.C.", "url": "https://lenty.com", "telephone": "+971542449656",
         "address": {"@type": "PostalAddress", "streetAddress": "Tameem House, Office 2803, Barsha Heights", "addressLocality": "Dubai", "addressCountry": "AE"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://lenty.com/"},
            {"@type": "ListItem", "position": 2, "name": "Mortgages", "item": "https://lenty.com/#mortgages"},
            {"@type": "ListItem", "position": 3, "name": p['card'], "item": url}]}]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False) + '</script>'

def build(p):
    h = up(HEAD)
    h = re.sub(r'<title>.*?</title>', f'<title>{E(p["title"])}</title>', h)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{A(p["desc"])}">', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://lenty.com/mortgages/{p["slug"]}">', h)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: jsonld(p), h, flags=re.S)
    h += '<link rel="stylesheet" href="../solution.css">\n'
    tail = up(TAIL)
    # the about page marks its own footer links as current; solution pages are not about/faq
    tail = tail.replace('<a href="./" class="lf-nl" aria-current="page">FAQ', '<a href="../../faq/" class="lf-nl">FAQ')
    tail = tail.replace('<a href="./" class="lf-nl" aria-current="page">About Lenty', '<a href="../../about/" class="lf-nl">About Lenty')
    tail = tail.replace('</body>', SCRIPT + '</body>')
    body = ''.join([hero(p), challenge(p), who(p), options(p), docs(p), how(p), reviews(p), up(WHY), faq(p), related(p)])
    return h + '</head>' + ABOUT[ABOUT.index('</head>') + 7:ABOUT.index('<!-- ===== HEADER')] + up(HEADER) + '<main id="top">\n' + body + '\n' + tail

if __name__ == '__main__':
    for p in PAGES:
        d = os.path.join(ROOT, 'mortgages', p['slug'])
        os.makedirs(d, exist_ok=True)
        out = build(p)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(out)
        print(p['slug'], len(out))
