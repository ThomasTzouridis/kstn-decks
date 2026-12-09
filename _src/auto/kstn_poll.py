# -*- coding: utf-8 -*-
"""KSTN Digital deck poller. Runs on the hub server automation-hub-01 (mac-hub job kstn_decks, every 30 min), checkout ~/kstn-decks.
Same model as the VistaMails poller (vm_poll.py), no model call except the logo judge inside tools/logo.py.

Every HeyReach campaign "KSTN Digital | <Sender>" (workspace key HEYREACH_KSTNDIGITAL_API_KEY, DRAFT and CANCELED skipped):
1. FIELDS, every lead of the campaign's list: custom field Presentation = https://kstn-cases.com/<slug>/ (the link message 1
   sends) and Calendar = the growth-call link (message 4). Written only when the value differs. slug = tools/slug.py
   (normalizedCompanyName, person_first_name, last name), fixed per LinkedIn profile in the state file.
2. DECKS: one deck per lead who is connected or has a connection request out (message 1 goes 3 h after the accept, so the
   deck is there first). Lead logo only via tools/logo.py (company name as text when no logo passes), then build.py,
   one commit per deck, git push -> live on GitHub Pages. 404.html is the fallback for a slug not built yet.
3. CONTROL: every connected lead's deck must answer 200, else one Slack DM to Thomas per lead and problem.
The poller never edits template.html or build.py, never deletes anything, never starts or pauses a campaign.
  python3 _src/auto/kstn_poll.py              real run
  python3 _src/auto/kstn_poll.py --dry        show what would be written and built, change nothing
  python3 _src/auto/kstn_poll.py --all        build for every lead of the lists, not only connected / requested
  python3 _src/auto/kstn_poll.py --max 200    decks per run (default 40)
"""
import os, sys, re, json, time, subprocess, urllib.request, urllib.error, datetime, argparse, signal
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); ROOT = os.path.dirname(SRC)
sys.path.insert(0, os.path.join(SRC, 'tools'))
from slug import slug as mkslug
AIOS = os.path.join(os.path.expanduser('~'), 'Desktop', 'AIOS')
B = 'https://api.heyreach.io/api/public'
PRIV = os.path.join(ROOT, '_private')
STATE = os.path.join(PRIV, 'kstn_poll_state.json')
LOCK = os.path.join(PRIV, 'kstn_poll.lock')
CAMP_RE = re.compile(r'^\s*KSTN Digital\s*\|\s*(.+?)\s*$', re.I)
SKIP_STATUS = {'DRAFT', 'CANCELED', 'CANCELLED'}
CONNECTED = re.compile(r'(?i)accept|^connected|already')
REQUESTED = re.compile(r'(?i)sent|requested|pending')
MAX_ATTEMPTS = 3
SITE = 'https://kstn-cases.com/'
BOOK = 'https://cal.com/keshav-bhopla-pucct2/growth-call'
BG = '#ffffff'
KEY = ''
PY = sys.executable


def now(): return datetime.datetime.now().isoformat(timespec='seconds')


def say(*a): print(now(), *a, flush=True)


def env(k):
    kv = dict(re.findall(r'^([A-Z0-9_]+)=(.*)$', open(os.path.join(AIOS, '.env'), encoding='utf-8').read(), re.M))
    return kv.get(k, '').strip().strip('"').strip("'")


def alert(text):
    say('ALERT', text)
    try:
        r = urllib.request.Request('https://slack.com/api/chat.postMessage', json.dumps({'channel': 'U09HBPS205B', 'text': 'KSTN decks: ' + text}).encode(),
                                   {'Content-Type': 'application/json; charset=utf-8', 'Authorization': 'Bearer ' + env('SLACK_USER_TOKEN')})
        urllib.request.urlopen(r, timeout=20).read()
    except Exception as e:
        say('slack failed', e)


def hr(path, body=None, method='POST'):
    for a in range(6):
        try:
            r = urllib.request.Request(B + path, json.dumps(body).encode() if body is not None else None,
                                       {'X-API-KEY': KEY, 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method=method)
            t = urllib.request.urlopen(r, timeout=60).read().decode()
            return json.loads(t) if t.strip() else {}
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and a < 5: time.sleep(20 * (a + 1)); continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if a < 5: time.sleep(10 * (a + 1)); continue
            raise


def pages(path, body):
    off = 0
    while True:
        d = hr(path, dict(body, offset=off, limit=100))
        items = d.get('items') or []
        for i in items: yield i
        if len(items) < 100: return
        off += 100


def git(*args, check=True):
    r = subprocess.run(['git'] + list(args), cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
    if check and r.returncode: raise RuntimeError('git %s: %s' % (' '.join(args), (r.stderr or r.stdout)[-400:]))
    return r.stdout


def run(cmd, timeout, cwd=SRC):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout,
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return p.returncode, (p.stdout + p.stderr)


def lid_of(url):
    m = re.search(r'linkedin\.com/in/([^/?#]+)', url or '', re.I)
    return urllib.request.unquote(m.group(1)).lower() if m else ''


def cap(s):
    return s[:1].upper() + s[1:] if s and s == s.lower() else s


def name(s):
    return ' '.join(w[:1].upper() + w[1:] for w in s.split(' ')) if s and s == s.lower() else s


CRED = re.compile(r"^(dds|dmd|bds|mds|ms|msc|mba|phd|md|bsc|ba|rdh|fagd|magd|faaid|ficoi|daboi|dicoi|mclindent|mfds|mjdf|rcs|pa|pc|pllc|jr|sr|ii|iii|esq|cda|rda|ccd|drph|ma|macsd|mph|dip|pgdip|fds|ffgdp|mfgdp)\.?$", re.I)


def clean_last(s):
    """'Gillespie, DMD, MBA' -> 'Gillespie': the deck says Prepared for <first> <last>, titles and degrees do not belong there."""
    w = s.split(',')[0].split()
    while len(w) > 1 and CRED.match(w[-1].replace('.', '')): w.pop()
    return ' '.join(w)


def live_code(slug):
    try:
        r = urllib.request.urlopen(urllib.request.Request(SITE + slug + '/', headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'}), timeout=15)
        return 200 if r.status == 200 and 'kstn' in r.read().decode('utf-8', 'replace').lower() else r.status
    except urllib.error.HTTPError as e: return e.code
    except Exception: return 0


def campaigns():
    out = {}
    for c in pages('/campaign/GetAll', {}):
        m = CAMP_RE.match(c.get('name') or '')
        if not m or (c.get('status') or '').upper() in SKIP_STATUS: continue
        out[c['id']] = {'name': c['name'], 'sender': m.group(1), 'list': c.get('linkedInUserListId'), 'status': c.get('status') or ''}
    return out


def leads_of(camps, slugs):
    """{linkedin handle: lead} for every lead in the campaign lists, with the connection status from the campaign."""
    out, used = {}, {v: k for k, v in slugs.items()}
    for cid, c in camps.items():
        if not c['list']: continue
        for i in pages('/list/GetLeadsFromList', {'listId': c['list']}):
            lid = lid_of(i.get('profileUrl'))
            if not lid or lid in out: continue
            cf = {(f.get('name') or ''): (f.get('value') or '').strip() for f in (i.get('customFields') or [])}
            low = {k.lower(): v for k, v in cf.items()}
            first = name(low.get('person_first_name') or re.sub(r'^dr\.?\s+', '', (i.get('firstName') or '').strip(), flags=re.I))
            last = name(clean_last((i.get('lastName') or '').strip()))
            company = cap((low.get('normalizedcompanyname') or i.get('companyName') or '').strip())
            if not company: continue
            s = slugs.get(lid)
            if not s:
                s = base = mkslug(company, first, last); n = 2
                while s in used and used[s] != lid: s = '%s-%d' % (base, n); n += 1
                slugs[lid] = s
            used[s] = lid
            out[lid] = {'lid': lid, 'url': i.get('profileUrl') or '', 'first': first, 'last': last, 'company': company, 'slug': s,
                        'domain': re.sub(r'^https?://(www\.)?', '', low.get('company_domain', '')).strip('/ '),
                        'presentation': cf.get('Presentation', ''), 'calendar': cf.get('Calendar', ''),
                        'campaign': cid, 'list': c['list'], 'sender': c['sender'], 'conn': '', 'in_campaign': False}
        for i in pages('/campaign/GetLeadsFromCampaign', {'campaignId': cid}):
            lid = lid_of((i.get('linkedInUserProfile') or {}).get('profileUrl'))
            if lid in out and out[lid]['campaign'] == cid:
                out[lid].update(conn=i.get('leadConnectionStatus') or '', in_campaign=True)
    return out


def set_fields(lead):
    body = {'leadMemberIdOrUrl': lead['url'], 'customFields': {'Presentation': SITE + lead['slug'] + '/', 'Calendar': BOOK}}
    hr('/list/UpdateLeadCustomFields/lists/%d/leads/custom-fields' % lead['list'], body, 'PATCH')
    if lead['in_campaign']:
        hr('/campaign/UpdateLeadCustomFields/campaigns/%d/leads/custom-fields' % lead['campaign'], body, 'PATCH')


def build(lead, state):
    slug = lead['slug']
    st = state.setdefault(slug, {'status': 'new', 'attempts': 0}); st['attempts'] += 1
    spec_path = os.path.join(SRC, 'specs', slug + '.json')
    spec = {'slug': slug, 'company': lead['company'], 'first_name': lead['first'], 'last_name': lead['last'], 'sender': lead['sender'], 'auto': True}
    if lead['domain']: spec['domain'] = lead['domain']
    json.dump(spec, open(spec_path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    note = ''
    if lead['domain']:
        try:
            rc, out = run([PY, os.path.join(SRC, 'tools', 'logo.py'), slug, lead['company'], 'https://' + lead['domain'], '--bg', BG,
                           '--out', '../assets/clients', '--on-none', 'text', '--spec', spec_path], 420)
            note = next((l for l in out.splitlines() if l.startswith('RESULT')), 'no RESULT line: ' + out[-150:])
        except Exception as e:
            note = 'logo tool crashed: %s' % str(e)[-150:]
    if not json.load(open(spec_path, encoding='utf-8')).get('logo'):
        import logo
        logo.write_text(lead['company'], os.path.join(ROOT, 'assets', 'clients', slug + '.png'), why=note[:80] or 'no website')
        spec['logo'] = slug + '.png'
        json.dump(spec, open(spec_path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        note += ' | company name as text'
    rc, out = run([PY, os.path.join(SRC, 'build.py'), spec_path], 120)
    if rc == 0 and os.path.exists(os.path.join(ROOT, slug, 'index.html')):
        git('add', '--', slug + '/index.html', '_src/specs/' + slug + '.json', 'assets/clients/' + slug + '.png')
        git('commit', '-q', '-m', 'deck %s (auto)\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>' % slug)
        st.update(status='built', at=now(), built_ts=time.time(), note=note[:300], company=lead['company'])
        say('built', slug, '|', note[:120]); return True
    st.update(status='retry' if st['attempts'] < MAX_ATTEMPTS else 'failed', error=out[-300:], at=now())
    say('build failed', slug, out[-200:])
    if st['status'] == 'failed': alert('deck for %s (/%s/) failed %d times: %s' % (lead['company'], slug, st['attempts'], out[-200:]))
    return False


def push():
    for a in range(3):
        try:
            git('pull', '--rebase', '--autostash', '-q'); git('push', '-q'); return True
        except RuntimeError as e:
            say('push failed', a, e); time.sleep(15)
    return False


def lock_held():
    if not os.path.exists(LOCK): return False
    try: pid = int(open(LOCK).read().split()[0])
    except Exception: pid = 0
    if pid:
        try: os.kill(pid, 0); return True
        except OSError: return False
    return time.time() - os.path.getmtime(LOCK) < 4 * 3600


def main():
    global KEY
    ap = argparse.ArgumentParser(); ap.add_argument('--dry', action='store_true'); ap.add_argument('--all', action='store_true')
    ap.add_argument('--max', type=int, default=40)
    a = ap.parse_args()
    if lock_held(): say('locked, previous run active'); return
    os.makedirs(PRIV, exist_ok=True)
    open(LOCK, 'w').write('%d %s' % (os.getpid(), now()))
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        KEY = env('HEYREACH_KSTNDIGITAL_API_KEY')
        if not KEY: raise RuntimeError('HEYREACH_KSTNDIGITAL_API_KEY missing in ~/Desktop/AIOS/.env')
        git('pull', '--rebase', '--autostash', '-q')
        state = json.load(open(STATE, encoding='utf-8')) if os.path.exists(STATE) else {}
        slugs = state.setdefault('_slugs', {})
        camps = campaigns()
        say('KSTN campaigns:', {k: '%s (%s)' % (v['name'], v['status']) for k, v in camps.items()} or 'none')
        leads = leads_of(camps, slugs)
        conn = [l for l in leads.values() if CONNECTED.search(l['conn'])]
        req = [l for l in leads.values() if not CONNECTED.search(l['conn']) and REQUESTED.search(l['conn'])]
        rest = [l for l in leads.values() if l not in conn and l not in req] if a.all else []
        # 1. fields
        want = [l for l in leads.values() if l['presentation'] != SITE + l['slug'] + '/' or l['calendar'] != BOOK]
        say('leads:', len(leads), 'connected:', len(conn), 'requested:', len(req), 'fields to write:', len(want))
        # 2. decks
        exists = lambda l: os.path.exists(os.path.join(ROOT, l['slug'], 'index.html'))
        pending = [l for l in conn + req + rest if not exists(l) and state.get(l['slug'], {}).get('status') != 'failed']
        say('decks to build:', len(pending), [l['slug'] for l in pending[:10]])
        if a.dry:
            for l in want[:10]: print('FIELD', l['url'], '->', SITE + l['slug'] + '/')
            return
        nf = 0
        for l in want:
            try: set_fields(l); nf += 1; time.sleep(0.45)
            except Exception as e: say('field write failed', l['url'], e)
            if nf and nf % 200 == 0: say('fields written', nf)
        if want: say('fields written:', nf, 'of', len(want))
        built = 0
        for l in pending[:a.max]:
            try:
                if build(l, state): built += 1
            except Exception as e:
                st = state.setdefault(l['slug'], {'attempts': 0})
                st.update(status='retry' if st.get('attempts', 0) < MAX_ATTEMPTS else 'failed', error=str(e)[-200:])
                say('error', l['slug'], e); git('reset', '-q', check=False)
            json.dump(state, open(STATE, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
            if built and built % 25 == 0 and not push(): say('interim push failed')
        ahead = git('rev-list', '--count', '@{u}..HEAD', check=False).strip()
        if ahead not in ('', '0') and not push():
            alert('git push FAILED after building %d decks, they are committed on the server and go out on the next run' % built)
        # 3. control: connected leads must have a live deck
        for l in conn:
            st = state.get(l['slug'], {})
            if not exists(l): chk = 'NO DECK for a connected lead'
            elif time.time() - st.get('built_ts', 0) < 1800: continue
            else:
                code = live_code(l['slug']); chk = '' if code == 200 else 'DECK NOT LIVE (%s)' % code
            kf = l['lid'] + '|' + chk[:16]
            if chk and kf not in state.setdefault('_flagged', []):
                state['_flagged'].append(kf); alert('%s %s (%s, /%s/): %s' % (l['first'], l['last'], l['company'], l['slug'], chk))
        json.dump(state, open(STATE, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        say('built this run: %d, still waiting: %d' % (built, max(0, len(pending) - a.max)))
    finally:
        try: os.remove(LOCK)
        except OSError: pass


if __name__ == '__main__':
    try: main()
    except Exception as e:
        alert('poller crashed: %s' % str(e)[-300:]); raise
