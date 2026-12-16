# Lenty — first four sections

Static page of the Lenty landing: header, hero with repayment calculator, About (animated stats), Mortgages and How it works (ring with four steps that switch on scroll).
Published with GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root).

- `images/hero.jpg` — Dubai skyline, `images/broker.jpg` — advisor portrait
- `fonts/` — Fixel (MacPaw, SIL Open Font License); Prata loads from Google Fonts
- `partners/` — Mortgage Referral Program. `partners/index.html` is generated: edit texts in `tools/partners-page/build.py`, then run it (also after changes in `about/index.html` or `assets/`)
- `pre-approval/` — Mortgage pre-approval. `pre-approval/index.html` is generated: edit texts in `tools/pre-approval-page/build.py`, then run it (also after changes in `about/index.html`, the FAQ or form in `index.html`, or `assets/`)
