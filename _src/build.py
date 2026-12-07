"""Build one KSTN Digital deck per spec: py build.py specs/<slug>.json -> ../<slug>/index.html

Same engine as the AdVerdict / SharePay / VistaMails decks (reveal.js 1280x720, phone mode), KSTN copy and colours
(charcoal #0d0e0e, gold #d5b268 with dark text on gold, white headlines, gray #9ca3af body, borders #1f2937,
Outfit / DM Sans, taken from kstndigital.com and the KSTN brand zip).
4 slides: Cover (KSTN x lead), How we work (the message 1 offer, decided by Thomas 2026-12-07), Proof (anonymised
UK implant provider, Bradstowe Dental, Smile London), Let's talk (Keshav, Cal.com).

Spec fields (JSON):
  slug          folder name and URL part (required), <company>-<first>-<last> via tools/slug.py
  company       lead company as it reads in text (required)
  first_name, last_name   cover: "Prepared for <first> <last>, <company>"
  sender        the LinkedIn account that sent the message: "Nikhil Kullar", "Keshav Bhopla" or "Sonia Bhopla"
                (default Keshav Bhopla). The last slide always shows Keshav (he takes the calls, Cal.com is his);
                for Nikhil and Sonia leads the contact line says "Or just reply to <first name> on LinkedIn."
  shot          cover screenshot in assets/shots/, made by tools/shot.py (py tools/shot.py <slug> ../assets/shots https://<domain>);
                no shot = the "every enquiry" card
  domain        optional, the lead's site (cover caption, tools/logo.py)
  logo          optional, file in assets/leadlogos/, ALWAYS made by tools/logo.py
                (py tools/logo.py <slug> "<Company>" https://<domain> --bg #0d0e0e --out ../assets/leadlogos --preview ../assets/leadlogos/_preview --spec specs/<slug>.json --badge-key logo_badge --on-none remove)
                No logo = company name in text.
  logo_badge    true = logo on a white badge
  cover_line    optional, default "20% more private treatment revenue for <company> in 90 days. Here is how."
  booking_url   optional, default Keshav's Cal.com with utm tags (utm_content = slug)
"""
import json, sys, os, html, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
BG = '#0d0e0e'
BOOK = 'https://cal.com/keshav-bhopla-pucct2/30min'
PHOTO = 'keshav.jpg'
SENDERS = {'nikhil', 'keshav', 'sonia'}
# message 1 (live LinkedIn copy, 2026-12-07): "If we don't increase your private treatment revenue by 20% in 90 days,
# you don't pay us anything and we'll transfer you £1,000 just for wasting your time." Deck and message never disagree.
O_TARGET = "20% more private treatment revenue for {co} in 90 days."
O_COND = "You run our full setup for the 90 days: the ads, our team calling your enquiries and the free online consultations."
O_MISS = "You pay us nothing, and we transfer you £1,000 for your time."
for path in sys.argv[1:]:
    sp = json.load(open(path, encoding='utf-8'))
    e = html.escape
    for k in ('slug', 'company'):
        assert sp.get(k), f'{path}: missing {k}'
    co = e(sp['company'])
    name = ' '.join(x for x in (sp.get('first_name', '').strip(), sp.get('last_name', '').strip()) if x)
    prep = f"{e(name)}, {co}" if name else co
    mark = f'<span class="co">{co}</span>'
    if sp.get('logo'):
        lp = os.path.join(ROOT, 'assets', 'leadlogos', sp['logo'])
        assert os.path.exists(lp), f'{path}: logo file missing'
        sys.path.insert(0, os.path.join(HERE, 'tools')); from logo import guard
        bad = guard(lp, BG, sp.get('logo_badge'))
        assert not bad, f"{path}: logo {sp['logo']} is {bad}. Run tools/logo.py (see the docstring)."
        fb = "var s=document.createElement('span');s.className='co';s.textContent=this.alt;(this.closest('.llb')||this).replaceWith(s)"
        img = f'<img class="ll" src="../assets/leadlogos/{sp["logo"]}" alt="{co}" onerror="{fb}">'
        mark = f'<span class="llb">{img}</span>' if sp.get('logo_badge') else img
    sender = sp.get('sender') or 'Keshav Bhopla'
    sfirst = sender.split()[0]
    assert sfirst.lower() in SENDERS, f'{path}: unknown sender {sender}'
    reply = 'Or just reply to the message on LinkedIn.' if sfirst.lower() == 'keshav' else f'Or just reply to {e(sfirst)} on LinkedIn.'
    if sp.get('shot'):
        assert os.path.exists(os.path.join(ROOT, 'assets', 'shots', sp['shot'])), f'{path}: shot missing'
        vis = f'<figure class="site in"><img src="../assets/shots/{sp["shot"]}" alt=""><figcaption>{e(sp.get("domain", ""))}</figcaption></figure>'
    else:
        vis = ('<div class="vcard" aria-hidden="true"><div class="h"><span>Every new enquiry</span><span>' + co + '</span></div>'
               '<div class="vrow"><div><b>New enquiry</b><span>implants, from your ads</span></div><span class="vp">In</span></div>'
               '<div class="vrow"><div><b>Our team calls</b><span>a real person, within minutes</span></div><span class="vp">Called</span></div>'
               '<div class="vrow"><div><b>Free online consultation</b><span>booked on the call</span></div><span class="vp">Booked</span></div>'
               '<div class="vrow"><div><b>In your diary</b><span>ready for treatment</span></div><span class="vp on">Patient</span></div></div>')
    q = urllib.parse.urlencode({'utm_source': 'linkedin', 'utm_medium': 'deck', 'utm_campaign': 'kstn', 'utm_content': sp['slug']})
    book = sp.get('booking_url') or f'{BOOK}?{q}'
    out = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    for k, v in {'COMPANY': co, 'PREPARED': prep, 'CO_MARK': mark,
                 'COVER_LINE': e(sp.get('cover_line') or f"20% more private treatment revenue for {sp['company']} in 90 days. Here is how."),
                 'O_TARGET': O_TARGET.format(co=co), 'O_COND': O_COND.format(co=co), 'O_MISS': O_MISS.format(co=co),
                 'REPLY': reply, 'SENDER_PHOTO': PHOTO, 'COVER_VISUAL': vis, 'BOOKING_URL': e(book)}.items():
        out = out.replace('{{' + k + '}}', v)
    assert '{{' not in out, path
    d = os.path.join(ROOT, sp['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(out)
    print('built', sp['slug'])
