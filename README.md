# KSTN Digital decks

Built 2026-12-07 for KSTN Digital's LinkedIn campaign (senders Nikhil Kullar, Keshav Bhopla, Sonia Bhopla; offer from message 1: +20% private treatment revenue in 90 days, or the practice pays nothing and KSTN transfers £1,000).
Layout (Thomas 2026-12-07): the Craze & Friends person deck one to one, light blue `#9ED6FF` instead of the C&F yellow. White paper, ink `#131410`, Big Shoulders Display / Chivo / Chivo Mono, KSTN wordmark `assets/logos/kstn_ink.png`. No "reply on LinkedIn" line anywhere.

4 slides: Cover (KSTN x lead logo, Prepared for <full name>, team strip Keshav, Jess, Lea, Leiken) · The offer (Thomas 2026-12-08: plain, little reading, no marketing headline. Outcome headline "20% more private treatment revenue in 90 days", 3 process steps We run your ads / We call every enquiry / You treat the patients, one dark bar "If we miss the 20%: you pay nothing and we send you £1,000", condition: full setup for the 90 days) · Results for dental practices (Thomas 2026-12-08: no dark tiles. Each case is a white card with the clinic's own website as the picture, name, light blue KPI, one line: Safe Smile Implants £5.22 per enquiry, Bradstowe Dental 20x organic traffic, Smile London 10x organic traffic. Phone: picture left, text right) · Let's talk (Book a call to Keshav's Cal.com keshav-bhopla-pucct2/30min with utm tags, the person the lead is talking to on LinkedIn: name, title and photo per sender from SENDERS in build.py, Thomas 2026-12-08. Sonia Bhopla's leads show Keshav (SHOW_AS): her only photo is 100px).
Case pictures live in `assets/cases/<slug>.jpg`: the clinic's homepage, `python3 tools/shot.py <slug> <outdir> https://<domain>` on the hub, resized to 960x600. build.py stops if one is missing.
Only the lead slots change: company, full name, logo. Template made by porting `../Craze & Friends/_src/template.html` (port script kept out of the repo, every KSTN change lives in `_src/template.html`).

## Building a deck (from `_src`)
1. `py tools/slug.py "<Company>" <First> <Last>` -> slug
2. `specs/<slug>.json` with slug, company, first_name, last_name, sender (fields documented in `build.py`)
3. Lead logo, ALWAYS via the tool (SOP Lead Logo), needs Playwright Chromium, which is on automation-hub-01, not the PC:
   `python3 tools/logo.py <slug> "<Company>" https://<domain> --bg #ffffff --out ../assets/clients --on-none text --spec specs/<slug>.json`
   No usable logo = the tool writes the company name as text. build.py refuses any other file.
4. `py build.py specs/<slug>.json` -> `../<slug>/index.html`

Visual check: also on the server (screenshot desktop 1280x720 and phones 390x844, 360x640), never on the PC.

## Hosting
Repo `ThomasTzouridis/kstn-decks` (public), GitHub Pages on `main` /. Deck URL: `https://thomastzouridis.github.io/kstn-decks/<slug>/` until the custom domain `kstn-cases.com` is live. Push = live in about a minute. No tracking beacon yet.
