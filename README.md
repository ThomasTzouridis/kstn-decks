# KSTN Digital decks

Built 2026-12-07 for KSTN Digital's LinkedIn campaign (senders Nikhil Kullar, Keshav Bhopla, Sonia Bhopla; offer from message 1: +20% private treatment revenue in 90 days, or the practice pays nothing and KSTN transfers £1,000).
Same engine as AdVerdict / SharePay / Vistamails (reveal.js 1280x720 + phone mode). KSTN look from kstndigital.com: bg #0d0e0e, gold #d5b268, white headlines, gray #9ca3af body, Outfit / DM Sans, mark in `assets/logos/kstn_mark.png`.

4 slides: Cover (KSTN x lead, site screenshot or the "every new enquiry" card) · How we work (3 steps + the message 1 offer) · What it did for other practices (anonymised UK implant provider, Bradstowe Dental, Smile London) · Let's talk (Keshav, Cal.com keshav-bhopla-pucct2/30min).
Only the lead slots change: company, first and last name, optional logo, optional screenshot, sender.

## Building a deck (from `_src`)
1. `py tools/slug.py "<Company>" <First> <Last>` -> slug
2. `specs/<slug>.json` with slug, company, first_name, last_name, sender (fields documented in `build.py`)
3. Optional screenshot and logo need Playwright Chromium, which is on automation-hub-01, not the PC:
   `python3 tools/shot.py <slug> ../assets/shots https://<domain>` and
   `python3 tools/logo.py <slug> "<Company>" https://<domain> --bg #0d0e0e --out ../assets/leadlogos --preview ../assets/leadlogos/_preview --spec specs/<slug>.json --badge-key logo_badge --on-none remove`
4. `py build.py specs/<slug>.json` -> `../<slug>/index.html`

Visual check: also on the server (screenshot desktop 1280x720 and phones 390x844, 360x640), never on the PC.

## Hosting
Repo `ThomasTzouridis/kstn-decks` (public), GitHub Pages on `main` /. Deck URL: `https://thomastzouridis.github.io/kstn-decks/<slug>/` until the custom domain `kstn-cases.com` is live. Push = live in about a minute. No tracking beacon yet.
