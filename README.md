# KSTN Digital decks

Built 2026-12-07 for KSTN Digital's LinkedIn campaign (senders Nikhil Kullar, Keshav Bhopla, Sonia Bhopla; offer since 2026-12-08, Keshav's own wording: 15 booked consultations in the first 30 days of ads, or the first month's fee back. The 20% in 90 days / pay nothing / £1,000 offer was never KSTN's and must not appear anywhere).
Layout (Thomas 2026-12-07): the Craze & Friends person deck one to one, light blue `#9ED6FF` instead of the C&F yellow. White paper, ink `#131410`, Big Shoulders Display / Chivo / Chivo Mono, KSTN wordmark `assets/logos/kstn_ink.png`. No "reply on LinkedIn" line anywhere.

4 slides: Cover (KSTN x lead logo, Prepared for <full name>, team strip Keshav, Jess, Lea, Leiken) · The offer (Keshav 2026-12-08: headline "15 booked consultations in your first 30 days of ads", 3 process steps We run your ads / We call every enquiry, usually within 15 minutes / You treat the patients, one dark bar "If we don't book you 15: you get your first month's fee back", no condition line) · Results for dental practices (Thomas 2026-12-08: no dark tiles. Each case is a white card with the clinic's own website as the picture, name, light blue KPI, one line. Keshav 2026-12-08: only two cases, Safe Smile Implants (19 patients booking implant treatment from £1,650 of Meta ads) and Smile London (their own clinic on Harley Street, 450 to 3,745 website visitors a month). Bradstowe Dental and the old Smile London numbers are out. Phone: picture left, text right) · Let's talk (Book a call to Keshav's Cal.com keshav-bhopla-pucct2/growth-call (the campaign-only link, Keshav 2026-12-08) with utm tags, the person the lead is talking to on LinkedIn: name, title and photo per sender from SENDERS in build.py, Thomas 2026-12-08. Sonia Bhopla's leads show Keshav (SHOW_AS): her only photo is 100px).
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
Repo `ThomasTzouridis/kstn-decks` (public), GitHub Pages on `main` /. Deck URL: `https://kstn-cases.com/<slug>/` (GitHub Pages custom domain since 2026-12-08, registered on the Spaceship ActiScale account, 4 A records to GitHub Pages + www CNAME, file `CNAME` in the repo root). Push = live in about a minute. No tracking beacon yet.
