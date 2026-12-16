#!/usr/bin/env python3
"""Build mortgages/<slug>/index.html for every solution page.
Shell (head CSS, header, How it works, CTA, footer, scripts) = about/index.html.
Reviews, FAQ and Mortgages cards = homepage markup. New sections = mortgages/solution.css.
Run from the repo root: python3 tools/solution-pages/build.py && python3 tools/solution-pages/pdfs.py
By default only the pages in READY are rebuilt: Self-employed is the pilot, the other nine stay as they are
until it is approved. After approval run: build.py --all
Edit page texts in pages.py, never in mortgages/<slug>/index.html (they are overwritten)."""
import html, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from pages import PAGES, IC, HOW_DEFAULT_4, CASH

READY = ['self-employed']
ARGS = [a for a in sys.argv[1:] if a != '--all']
ALL = '--all' in sys.argv
ROOT = ARGS[0] if ARGS else os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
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
  <div class="bl-hero__ph" aria-hidden="true"><img src="../../images/hero.jpg" alt="" width="2048" height="992" fetchpriority="high"><canvas class="ht" data-ht="top" data-ht-a=".3" aria-hidden="true"></canvas></div>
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

def challenge_rows(p):
    """16.12, variant B: each row is one "no" → "yes" pair. Used when a page has ch_rows."""
    seal = '<span class="ch-seal"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"></path></svg></span>'
    li = ''.join(f'''      <li class="ch-r" style="--d: {i*.35:.2f}s">
        <div class="ch-no"><span class="ch-n" aria-hidden="true">0{i+1}</span><h3>{E(t)}</h3></div>
        <div class="ch-to" aria-hidden="true">{seal}</div>
        <div class="ch-yes"><h4>{E(ft)}</h4><p>{E(fx)}</p></div>
      </li>\n''' for i, ((t, x), (ft, fx)) in enumerate(zip(p['problems'], p['fixes'])))
    return f'''<!-- ===== THE CHALLENGE: no → yes, row by row ===== -->
<section class="ab-sec ab-sec--cream" aria-labelledby="h-ch">
{head('The challenge', 'h-ch', 'Why banks say no — and how we say yes', p['ch_lead'])}  <div class="ch" data-draw>
    <div class="ch-cap" aria-hidden="true"><span>The bank says</span><span>We say</span></div>
    <ol class="ch-l">
{li}    </ol>
    <a href="../../index.html#pre-approval" class="cta ch-cta"><span class="disc"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M7 7h10v10"></path></svg></span>Check my eligibility</a>
  </div>
</section>
'''

def challenge(p):
    if p.get('ch_rows'):
        return challenge_rows(p)
    li = ''
    for i, (t, x) in enumerate(p['problems']):
        li += f'''      <li class="cd-i" style="--d: {i*3}s"><span class="cd-n">0{i+1}</span><div><h3 class="cd-t">{E(t)}</h3><p class="cd-x">{E(x)}</p></div><i class="cd-b" aria-hidden="true"></i><label class="cd-hit"><input type="radio" name="cd-pick" aria-label="{A(t)}"></label></li>\n'''
    ss = ''
    for i, (t, x) in enumerate(p['fixes']):
        ss += f'''        <div class="cd-s" style="--d: {i*3}s"><span class="cd-seal" aria-hidden="true"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path pathLength="1" d="m5 12 5 5 9-10"></path></svg></span><h3>{E(t)}</h3><p>{E(x)}</p></div>\n'''
    return f'''<!-- ===== WHY BANKS SAY NO: problem list → live solution panel ===== -->
<section class="ab-sec ab-sec--cream" aria-labelledby="h-ch">
{head('The challenge', 'h-ch', 'Why banks say no — and how we say yes', p['ch_lead'])}  <div class="cd rv">
    <ol class="cd-l">
{li}    </ol>
    <div class="cd-p" aria-live="polite">
      <div class="cd-pr" aria-hidden="true"><i style="--d: 0s"></i><i style="--d: 3s"></i><i style="--d: 6s"></i></div>
      <div class="cd-ss">
{ss}      </div>
      <a class="cd-go" href="../../index.html#pre-approval">Check my eligibility<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"></path></svg></a>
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
      {media}</div>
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

def options_cards(p):
    """Previous Options section (cards with mini illustrations). Not used since 13.12.2026; kept for a quick revert."""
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

import hashlib as _hl
CSS_V = _hl.sha1(open(os.path.join(ROOT, 'mortgages', 'solution.css'), 'rb').read()).hexdigest()[:10]

def aed(n):
    return f'AED {n:,.0f}'

def cash_block(p):
    """Second block of the Options section: a dark 'statement' panel with the upfront cash example."""
    if 'cash' in p and p['cash'] is None:
        return ''
    c = dict(CASH, **(p.get('cash') or {}))
    down = round(c['price'] * c['down'] / 100)
    rows = [('Down payment', f"{c['down']}% of the price", down, 'a'),
            ('Registration fees', '4% DLD transfer fee and admin', c['registration'], 'b'),
            ('Other costs', 'Agent, bank, valuation, mortgage registration', c['other'], 'c')]
    total = sum(r[2] for r in rows)
    bar = ''.join(f'<i class="nm-seg nm-seg--{k}" style="--w: {v / total * 100:.2f}%; --d: {.3 + i * .25:.2f}s"></i>' for i, (_, _, v, k) in enumerate(rows))
    li = ''.join(f'<li class="nm-row"><i class="nm-mk nm-mk--{k}" aria-hidden="true"></i><span class="nm-lb">{E(t)}<small>{E(d)}</small></span><b>{aed(v)}</b></li>' for t, d, v, k in rows)
    return f'''  <div class="sp-in nm-cash rv">
    <div class="nm-st">
      <div class="nm-st__l">
        <h3 class="nm-h">How much cash do you need upfront?</h3>
        <div class="nm-tot">
          <span class="nm-cap">Total upfront cash</span>
          <b class="nm-tot__v" data-to="{total}">{aed(total)}</b>
          <span class="nm-tot__s">For a home worth {aed(c['price'])}</span>
        </div>
      </div>
      <div class="nm-st__r">
        <div class="nm-bar" aria-hidden="true">{bar}</div>
        <ul class="nm-l">{li}</ul>
        <div class="nm-ft">
          <p class="nm-note">An example. We confirm your exact costs before you sign.</p>
          <a href="../../index.html#calculator" class="cd-go">Calculate my costs {ARR}</a>
        </div>
      </div>
    </div>
  </div>
'''

def options_a(p):
    """Options section, version A (14.12): how banks assess income (one panel, three columns) + upfront cash statement."""
    cols = ''
    for (t, x, fit, v), ic in zip(p['opts'], p['opt_ic']):
        cols += f'''      <article class="nm-c rv"><span class="nm-ic">{ico(ic)}</span><h3>{E(t)}</h3><p>{E(x)}</p></article>
'''
    return f'''<!-- ===== OPTIONS: how banks assess income + upfront cash (data: pages.py opts / opt_ic / cash, CASH) ===== -->
<section class="ab-sec ab-sec--cream nm" aria-labelledby="h-opt">
{head('Options', 'h-opt', p['opt_h'], p['opt_lead'])}  <div class="sp-in">
    <div class="nm-inc">
{cols}    </div>
  </div>
{cash_block(p)}</section>
'''

def cash_strip(p):
    """Version B of the upfront-cash block: one row of figures between two full-width lines."""
    if 'cash' in p and p['cash'] is None:
        return ''
    c = dict(CASH, **(p.get('cash') or {}))
    down = round(c['price'] * c['down'] / 100)
    total = down + c['registration'] + c['other']
    cells = [(down, f"Down payment, {c['down']}%", ''), (c['registration'], 'Registration fees', ''),
             (c['other'], 'Other costs', ''), (total, 'Total upfront cash', ' nm-f--total')]
    li = ''.join(f'<li class="nm-f{m}"><b data-to="{v}">{aed(v)}</b><span>{E(t)}</span></li>' for v, t, m in cells)
    return f'''  <div class="sp-in nm-cash nm-cash--b">
    <div class="nm-sh rv">
      <h3 class="nm-sh__h">How much cash do you need upfront?</h3>
      <p class="nm-sh__s">Example for a home worth {aed(c['price'])}</p>
    </div>
    <ul class="nm-fig rv">{li}</ul>
  </div>
'''

def scene(v):
    """Card illustration in the 'Audited report' style (design-preferences 14.12, rules 1–6): light gradient plate,
    glass decor, one white main object, gold and green accents; slow reveal, then a gentle drift.
    Each kind has its own shape so neighbouring cards differ (not a stack of rectangles):
    rows = glass disc + paper statement + gold seal; ring = glass disc + white disc with a gold arc + glass pill with a green dot;
    bars = glass capsule columns, the last one white, a green dot on top, kicker on a glass pill."""
    kind = v[0]
    if kind == 'rows':
        k = v[1]
        rows = ''.join(f'<span class="sc-row" style="--d: {.9 + i * .12:.2f}s; --w: {w}%"><i></i><i></i></span>' for i, w in enumerate((86, 64, 76)))
        body = ('<i class="sc-sq"></i>'
                f'<div class="sc-pp"><span class="sc-k">{E(k)}</span><span class="sc-rows">{rows}</span>'
                '<span class="sc-ft"><i class="sc-sig"></i><span class="sc-seal"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path class="sc-ck" pathLength="1" d="m5 12 5 5 9-10"></path></svg></span></span></div>')
    elif kind == 'ring':
        # pie (14.12, 11:17): white pie; your share = green slice that slides out and back;
        # one partner slice pulled out the other way as glass; kicker on a glass pill
        k, pct = v[3], v[1]
        def sec(a0, a1, r=64, c=72):
            p = lambda a: (c + r * math.cos(math.radians(a - 90)), c + r * math.sin(math.radians(a - 90)))
            (x0, y0), (x1, y1) = p(a0), p(a1)
            return f'M{c} {c}L{x0:.1f} {y0:.1f}A{r} {r} 0 {1 if a1 - a0 > 180 else 0} 1 {x1:.1f} {y1:.1f}Z'
        def mid(a0, a1, d=10):
            m = math.radians((a0 + a1) / 2 - 90)
            return f'{d * math.cos(m):.1f}px', f'{d * math.sin(m):.1f}px'
        you = pct * 3.6
        rest = 360 - you
        g0, g1 = you + rest * .55, 360
        yx, yy = mid(0, you); gx, gy = mid(g0, g1)
        body = (f'<span class="sc-tag sc-k">{E(k)}</span>'
                f'<svg class="sc-pie" viewBox="0 0 144 144" overflow="visible">'
                f'<path class="sc-pie__w" d="{sec(you, g0)}"></path>'
                f'<path class="sc-pie__g" style="--x: {gx}; --y: {gy}" d="{sec(g0, g1)}"></path>'
                f'<path class="sc-pie__y" style="--x: {yx}; --y: {yy}" d="{sec(0, you)}"></path></svg>')
    else:
        k = v[1]
        hs = v[2]; top = max(hs)
        cols = ''.join(f'<i style="--d: {.5 + i * .1:.2f}s; --h: {max(18, h / top * 100):.0f}%"></i>' for i, h in enumerate(hs))
        body = (f'<span class="sc-tag sc-k">{E(k)}</span>'
                f'<span class="sc-cols">{cols}</span>')
    return (f'<div class="sc sc--{kind}" aria-hidden="true"><div class="sc-st">{body}</div></div>')

def options(p):
    """Options section, version B (14.12): three cards with live mini illustrations + one strip of cash figures."""
    cards = ''
    for t, x, fit, v in p['opts']:
        cards += f'''    <article class="nm-oc rv">
      {scene(v)}
      <div class="nm-oc__b"><h3>{E(t)}</h3><p>{E(x)}</p></div>
    </article>
'''
    return f'''<!-- ===== OPTIONS (version B): income options with live illustrations + upfront cash strip (data: pages.py opts / cash, CASH) ===== -->
<section class="ab-sec ab-sec--dark nm nm--b" aria-labelledby="h-opt">
{head('Options', 'h-opt', p['opt_h'], p['opt_lead'])}  <div class="sp-in nm-ocs">
{cards}  </div>
{cash_strip(p)}</section>
'''

def docs(p):
    a = p['art']
    lines = ''.join(f'<i class="dx-ln" style="--d: {1.1 + i * .1:.1f}s; width: {w}%"></i>' for i, w in enumerate((92, 78, 86, 54)))
    art = f'''<div class="dx-art" aria-hidden="true">
        <div class="dx-st">
          <div class="dx-sh dx-sh--l"><span class="dx-k">{E(a['b'])}</span></div>
          <div class="dx-sh dx-sh--r"><span class="dx-k">{E(a['s'][0])}</span></div>
          <div class="dx-fr">
            <span class="dx-k">{E(a['a'][0])}</span>
            <span class="dx-t">{E(a['a'][1])}</span>
            <span class="dx-lns">{lines}</span>
            <span class="dx-ft"><i class="dx-sig"></i><span class="dx-seal"><svg class="dx-ring" viewBox="0 0 64 64" fill="none"><circle pathLength="1" cx="32" cy="32" r="27" stroke="#fffdf8" stroke-width="1"></circle></svg><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path class="dx-ck" pathLength="1" d="m5 12 5 5 9-10"></path></svg></span></span>
          </div>
        </div>
      </div>'''
    groups, k = '', 0
    for lbl, items in p['tabs']:
        li = ''
        for t, s in items:
            li += (f'<li class="dx-i" style="--d: {0.4 + k * .08:.2f}s"><svg class="dx-o" width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">'
                   f'<circle cx="10" cy="10" r="9.5" stroke="#d8cdb4"></circle><path class="dx-ck" pathLength="1" d="m6 10.4 2.6 2.6L14 7.6" stroke="#8a6c2c" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="--d: {2.0 + k * .15:.2f}s"></path></svg>'
                   f'<span class="dx-n">{E(t)}</span><span class="dx-s">{E(s)}</span></li>')
            k += 1
        groups += f'<div class="dx-g"><h3 class="dx-gh">{E(lbl)}</h3><ul class="dx-l">{li}</ul></div>\n        '
    return f'''<!-- ===== DOCUMENTS: three papers + checklist (ticks draw on scroll, not clickable) ===== -->
<section class="ab-sec ab-sec--cream" aria-labelledby="h-docs">
{head('Documents', 'h-docs', 'What you’ll need to apply', p['docs_lead'])}  <div class="sp-in">
    <div class="dx">
      {art}
      <div class="dx-ck-w">
        {groups}<div class="dx-dl"><a href="checklist.pdf" download class="cta" style="background: #002c1f; color: #efe3c7">Download PDF checklist <span class="disc">{DL}</span></a></div>
      </div>
    </div>
  </div>
</section>
'''

def how(p):
    s = up(HOW)
    texts = re.findall(r'<p class="hw-card__text">.*?</p>', s)
    # 14.12: 6 steps — the page's 4 texts go to Discovery call, Bank matching, Pre-approval and the last step
    slots = [0, 1, 2, len(texts) - 1]
    for i, t in zip(slots, p['how']):
        if t is None:
            continue
        s = s.replace(texts[i], f'<p class="hw-card__text">{E(t)}</p>', 1)
    if p.get('how_pay'):
        s = s.replace(texts[4], f'<p class="hw-card__text">{E(p["how_pay"])}</p>', 1)
    if p.get('step4'):
        n = p['step4']
        s = s.replace('aria-label="Step 6: Keys"', f'aria-label="Step 6: {n}"').replace('<span class="hw__name">Keys</span>', f'<span class="hw__name">{n}</span>').replace('<h3 class="hw-card__name">Keys</h3>', f'<h3 class="hw-card__name">{n}</h3>').replace('<b>Welcome home</b>', '<b>All done</b>')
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
    # 14.12: six cards — the page's own picks first, then the other situations in site order
    order = p['related'] + [q['slug'] for q in PAGES if q['slug'] != p['slug'] and q['slug'] not in p['related']]
    for slug in order[:6]:
        q = BY[slug]
        a = MC4[q['card']]
        a = re.sub(r'^<a href="[^"]*"', f'<a href="../{slug}/"', a, count=1)
        cards += '    ' + a + '\n'
    return f'''<!-- ===== OTHER SITUATIONS: homepage Mortgages cards ===== -->
<section class="ab-sec ab-sec--paper" aria-labelledby="h-more">
{head('More solutions', 'h-more', 'Other situations we handle')}  <div class="sp-in sp-more">
{cards}  </div>
</section>
'''

SCRIPT = '''<script>
/* solution page: documents — papers fan out and ticks draw once the block is on screen */
(function () {
  var box = document.querySelector('.dx'); if (!box) return;
  box.classList.add('dx--js');
  if (!('IntersectionObserver' in window)) { box.classList.add('is-in'); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { box.classList.add('is-in'); io.disconnect(); } });
  }, { threshold: .3 });
  io.observe(box);
})();
/* solution page: option card scenes start when the card is on screen */
(function () {
  var cards = [].slice.call(document.querySelectorAll('.nm-oc')); if (!cards.length) return;
  if (!('IntersectionObserver' in window)) return;
  document.documentElement.classList.add('sc-js');
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
  }, { threshold: .4 });
  cards.forEach(function (c) { io.observe(c); });
})();
/* solution page: upfront cash — rings draw as on the homepage About stats, figures count up, the total ring fills */
(function () {
  var box = document.querySelector('.nm-cash'); if (!box) return;
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still || !('IntersectionObserver' in window)) return;
  box.classList.add('nm--js');
  var els = [].slice.call(box.querySelectorAll('[data-to]'));
  var pre = 'AED ';
  var fmt = function (n) { return pre + Math.round(n).toLocaleString('en-US'); };
  els.forEach(function (el) { el.textContent = fmt(0); });
  var run = function () {
    box.classList.add('is-in');
    var t0 = performance.now(), dur = 2400, end = 0;
    els.forEach(function (el) { end = Math.max(end, +(el.getAttribute('data-d') || 0) + dur); });
    (function tick(t) {
      els.forEach(function (el) {
        var k = Math.max(0, Math.min(1, (t - t0 - (+el.getAttribute('data-d') || 0)) / dur));
        el.textContent = fmt(+el.getAttribute('data-to') * (1 - Math.pow(1 - k, 4)));
      });
      if (t - t0 < end) requestAnimationFrame(tick);
      else box.classList.add('is-filled');
    })(t0);
  };
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { run(); io.disconnect(); } });
  }, { threshold: .35 });
  io.observe(box);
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
    # cache-busting: the URL changes whenever solution.css changes, so a browser or the Pages CDN
    # never pairs new page markup with an old cached stylesheet
    h += f'<link rel="stylesheet" href="../solution.css?v={CSS_V}">\n'
    tail = up(TAIL)
    # the about page marks its own footer links as current; solution pages are not about/faq
    tail = tail.replace('<a href="./" class="lf-nl" aria-current="page">FAQ', '<a href="../../faq/" class="lf-nl">FAQ')
    tail = tail.replace('<a href="./" class="lf-nl" aria-current="page">About Lenty', '<a href="../../about/" class="lf-nl">About Lenty')
    tail = tail.replace('</body>', SCRIPT + '</body>')
    body = ''.join([hero(p), challenge(p), who(p), options(p), docs(p), how(p), reviews(p), up(WHY), faq(p), related(p)])
    return h + '</head>' + ABOUT[ABOUT.index('</head>') + 7:ABOUT.index('<!-- ===== HEADER')] + up(HEADER) + '<main id="top">\n' + body + '\n' + tail

if __name__ == '__main__':
    for p in PAGES:
        if not ALL and p['slug'] not in READY:
            continue
        d = os.path.join(ROOT, 'mortgages', p['slug'])
        os.makedirs(d, exist_ok=True)
        out = build(p)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(out)
        print(p['slug'], len(out))
