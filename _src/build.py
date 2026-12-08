"""Build one KSTN Digital deck per spec: py build.py specs/<slug>.json -> ../<slug>/index.html

Layout (Thomas 2026-12-07): the Craze & Friends person deck one to one, light blue #9ED6FF instead of the yellow.
4 slides: Cover (KSTN x lead logo, Prepared for <full name>, team strip), The offer (Keshav 2026-12-08: 15 booked consultations in the
first 30 days of ads or the first month's fee back; 3 process steps + the guarantee bar), Our results (Keshav 2026-12-08: only Safe Smile Implants, 19 implant patients from £1,650 of Meta ads, and Smile London, 450 to 3,745 visitors a month; Bradstowe is out,
each with its website as the picture, assets/cases/<slug>.jpg), Let's talk (Book a call to Keshav's Cal.com, kstndigital.com, Keshav Bhopla, CEO). No "reply on
LinkedIn" line anywhere.
The last slide shows the sender the lead is talking to on LinkedIn (Thomas 2026-12-08), photos from HeyReach / the team set.

Spec fields (JSON):
  slug        folder name and URL part (required), <company>-<first>-<last> via tools/slug.py
  company     lead company as it reads in text (required)
  first_name, last_name   cover: "Prepared for <first> <last>" (or full_name)
  logo        file in assets/clients/, ALWAYS written by tools/logo.py (required):
              py tools/logo.py <slug> "<Company>" https://<domain> --bg #ffffff --out ../assets/clients --on-none text --spec specs/<slug>.json
              No usable logo = the tool writes the company name as text.
  sender      the HeyReach sender (required): name, title and photo on the last slide come from SENDERS
  booking_url optional, default Keshav's Cal.com with utm tags (utm_content = slug)
"""
import json, sys, os, html, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
BG = '#ffffff'   # the slide paper, the logo tool checks against it
BOOK = 'https://cal.com/keshav-bhopla-pucct2/growth-call'  # Keshav 2026-12-08: campaign-only link, separate from his normal one
SENDERS = {  # HeyReach sender -> (title, photo in assets/team, focus). Keshav = CEO (Thomas 2026-12-08), Nikhil = partner.
    'Keshav Bhopla': ('CEO', 'keshav.jpg', '50% 15%'),
    'Nikhil Kullar': ('Partner', 'nikhil.jpg', '50% 30%'),
    'Lea Fernando': ('KSTN Digital', 'lea.jpg', '50% 20%'),
    'Jessica Cabrera': ('KSTN Digital', 'jess.jpg', '50% 20%'),
    'Leiken Whitehead': ('KSTN Digital', 'leiken.jpg', '50% 15%'),
}
SHOW_AS = {'Sonia Bhopla': 'Keshav Bhopla'}  # Thomas 2026-12-08: her only photo is 100px, the calendar owner (Keshav) fronts her leads


def logo_tag(f, company):
    """Lead logo next to the KSTN wordmark, sized by aspect ratio so it can never stretch (same as Craze & Friends)."""
    p = os.path.join(ROOT, 'assets', 'clients', f)
    # HARD GATE (Thomas 2026-11-16): only a png written by tools/logo.py after its identity check and untouched since.
    sys.path.insert(0, os.path.join(HERE, 'tools')); from logo import guard, checked
    stem = os.path.splitext(f)[0]
    if not os.path.exists(p): sys.exit(f"{f}: logo file missing in assets/clients")
    meta, bad = checked(p)
    if not bad: bad = guard(p, BG)
    if bad: sys.exit(f"{f}: logo is {bad}. Run: py tools/logo.py {stem} \"{company}\" <website> --bg {BG} --out ../assets/clients --on-none text --spec specs/{stem}.json")
    from PIL import Image
    w, h = Image.open(p).size
    r = w / h
    lh = min(.8, (1.5 / r) ** .5)
    if lh * r > 3.6: lh = 3.6 / r
    return f'<img class="clogo" src="../assets/clients/{f}" alt="{html.escape(company)}" style="height:{lh:.3f}em;width:{lh*r:.3f}em">'


def case_pics(tpl):
    """Case pictures on the results slide: each clinic's own website (tools/shot.py on the hub), must exist."""
    import re
    for f in sorted(set(re.findall(r'\.\./assets/cases/([\w.-]+\.jpg)', tpl))):
        if not os.path.exists(os.path.join(ROOT, 'assets', 'cases', f)): sys.exit(f'{f}: case picture missing in assets/cases')


case_pics(open(os.path.join(HERE, 'template.html'), encoding='utf-8').read())
for path in sys.argv[1:]:
    sp = json.load(open(path, encoding='utf-8'))
    e = html.escape
    for k in ('slug', 'company'):
        if not sp.get(k): sys.exit(f'{path}: {k} missing')
    full = sp.get('full_name') or ' '.join(x for x in (sp.get('first_name', '').strip(), sp.get('last_name', '').strip()) if x)
    if not full: sys.exit(f"{path}: full_name missing (cover says Prepared for <full name>)")
    if not sp.get('logo'): sys.exit(f"{path}: logo missing (assets/clients/<file>, made by tools/logo.py)")
    co = e(sp['company'])
    sn = sp.get('sender', '').strip()
    sn = SHOW_AS.get(sn, sn)
    if sn not in SENDERS: sys.exit(f"{path}: sender {sn!r} unknown, add it to SENDERS")
    sr, sf, spos = SENDERS[sn]
    if not os.path.exists(os.path.join(ROOT, 'assets', 'team', sf)): sys.exit(f'sender photo missing: assets/team/{sf}')
    q = urllib.parse.urlencode({'utm_source': 'linkedin', 'utm_medium': 'deck', 'utm_campaign': 'kstn', 'utm_content': sp['slug']})
    book = sp.get('booking_url') or f'{BOOK}?{q}'
    out = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    for k, v in {'COMPANY': co, 'PREPARED': e(full), 'LOGO': logo_tag(sp['logo'], sp['company']), 'BOOKING_URL': e(book),
                 'SENDER_NAME': sn, 'SENDER_ROLE': sr, 'SENDER_PHOTO': sf, 'SENDER_POS': spos}.items():
        out = out.replace('{{' + k + '}}', v)
    if '{{' in out: sys.exit(f'{path}: placeholder left: ' + out[out.index('{{'):out.index('{{') + 30])
    d = os.path.join(ROOT, sp['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(out)
    print('built', sp['slug'])
