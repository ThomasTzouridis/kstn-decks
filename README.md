# KSTN Digital decks

Built 2026-12-07 for KSTN Digital's LinkedIn campaign (senders Nikhil Kullar, Keshav Bhopla, Sonia Bhopla; offer from message 1: +20% private treatment revenue in 90 days, or the practice pays nothing and KSTN transfers £1,000).
Layout (Thomas 2026-12-07): the Craze & Friends person deck one to one, light blue `#9ED6FF` instead of the C&F yellow. White paper, ink `#131410`, Big Shoulders Display / Chivo / Chivo Mono, KSTN wordmark `assets/logos/kstn_ink.png`. No "reply on LinkedIn" line anywhere.

4 slides: Cover (KSTN x lead logo, Prepared for <full name>, team strip Keshav, Jess, Lea, Leiken) · The offer (message 1 guarantee + Call, Audit & assessment, Proposal) · Results for dental practices (anonymised UK implant provider, Bradstowe Dental, Smile London x2) · Let's talk (Book a call to Keshav's Cal.com keshav-bhopla-pucct2/30min with utm tags, Keshav's photo for every sender, the brief keeps Nikhil out of the deck).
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
