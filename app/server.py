"""Paigam-e-Quran writing desk: a small local web app.

    python app/server.py        then open http://localhost:8765

Runs only on this computer (127.0.0.1). Uses Python's standard library only.
"""
import base64, json, os, subprocess, sys, threading, time, traceback, uuid, webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import ai, claude, filetext, legacy, quran, store  # noqa: E402
import build_book  # noqa: E402

PORT = int(os.environ.get('PAIGAM_PORT', '8765'))
UI = os.path.join(HERE, 'ui')
PREVIEW = os.path.join(store.ROOT, '.preview')
JOBS = {}
LOCK = threading.Lock()
BUILD_LOCK = threading.Lock()
BOOT = uuid.uuid4().hex[:8]   # changes on every start, so the page can tell the app restarted


# --- background jobs (import, topic suggestions, publish) ------------------------------------------
def start_job(kind, fn, *args):
    jid = uuid.uuid4().hex[:10]
    job = {'id': jid, 'kind': kind, 'state': 'running', 'done': 0, 'total': 0, 'log': [], 'result': None,
           'error': None, 'started': time.time()}
    JOBS[jid] = job

    def run():
        try:
            job['result'] = fn(job, *args)
            job['state'] = 'done'
        except Exception as ex:  # noqa: BLE001
            job['state'] = 'error'
            job['error'] = str(ex)
            traceback.print_exc()
    threading.Thread(target=run, daemon=True).start()
    return job


def job_import(job, files, use_claude):
    texts = []
    for f in files:
        raw = base64.b64decode(f['data'])
        try:
            texts.append((f['name'], legacy.read_bytes(f['name'], raw)))
        except Exception as ex:  # noqa: BLE001
            job['log'].append(f'✗ {f["name"]}: پڑھا نہیں جا سکا ({ex})')
    blocks = [(n, b) for n, t in texts for b in legacy.split_articles(t)]
    job['total'] = len(blocks)
    existing = {(a.get('date'), legacy.letters(' '.join(a.get('paragraphs', [])))[:200]) for a in store.all_articles()}
    every = store.all_articles()
    saved = []
    for name, block in blocks:
        try:
            [(a, method)] = legacy.import_text(name, block, use_claude=use_claude)
        except claude.ClaudeError as ex:
            a = {'date': '', 'title_ur': '', 'topics': [], 'paragraphs': [p for p in block.split('\n') if p.strip()],
                 '_note': f'Claude دستیاب نہیں: {ex}'}
            method = 'raw'
        key = (a.get('date'), legacy.letters(' '.join(a.get('paragraphs', [])))[:200])
        if key in existing or store.find_duplicate(a, every):
            job['log'].append(f'• پہلے سے موجود، چھوڑ دیا: {a.get("title_ur", "")[:60]}')
        else:
            existing.add(key)
            every.append(a)
            note = a.pop('_note', '')
            a['status'] = 'review'
            with LOCK:
                aid = store.save(a)
            saved.append({'id': aid, 'method': method, 'note': note, 'title': a.get('title_ur', ''),
                          'date': a.get('date', ''), 'ref': a.get('ayah_ref', '')})
            mark = {'pattern': '✓', 'claude': '✓', 'raw': '⚠'}[method]
            job['log'].append(f'{mark} {a.get("date", "")} {a.get("title_ur", "")[:70]}')
        job['done'] += 1
    return {'saved': saved}


def job_topics(job, only_new):
    arts = store.all_articles()
    if only_new:
        arts = [a for a in arts if not a.get('topics')]
    existing = store.topics()
    job['total'] = max(1, (len(arts) + 79) // 80)
    topics, assign = list(existing), {}
    for i in range(0, len(arts), 80):
        new, asg = ai.suggest_topics(arts[i:i + 80], topics or None)
        for t in new:
            if t['id'] not in {x['id'] for x in topics}:
                topics.append({'id': t['id'], 'name': t['name'], 'about': t.get('about', ''),
                               'name_en': t.get('name_en', ''), 'about_en': t.get('about_en', '')})
        assign.update(asg)
        job['done'] += 1
        job['log'].append(f'✓ {min(i + 80, len(arts))} / {len(arts)} مضامین')
    titles = {a['id']: a.get('title_ur', '') for a in arts}
    return {'topics': topics, 'assign': assign, 'titles': titles}


def git(*args, check=True):
    r = subprocess.run(['git', *args], cwd=store.ROOT, capture_output=True,
                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    out = (r.stdout + r.stderr).decode('utf-8', 'replace').strip()
    if check and r.returncode != 0:
        raise RuntimeError(f'git {args[0]}: {out[-600:]}')
    return out


def job_publish(job, message):
    job['total'] = 4
    with BUILD_LOCK:  # make sure the book builds before sending
        build_book.build(include_drafts=True, out=PREVIEW)
    job['done'] = 1
    job['log'].append('✓ کتاب تیار ہو گئی')
    git('add', '-A', 'content')
    status = git('status', '--porcelain', 'content')
    if status:
        git('commit', '-m', message or 'مضامین کی تازہ کاری')
        job['log'].append('✓ تبدیلیاں محفوظ ہو گئیں')
    else:
        job['log'].append('• کوئی نئی تبدیلی نہیں')
    job['done'] = 2
    try:
        git('pull', '--rebase', '--autostash')
    except RuntimeError as ex:
        job['log'].append(f'⚠ {ex}')
    job['done'] = 3
    git('push')
    job['done'] = 4
    job['log'].append('✓ GitHub پر بھیج دیا۔ چند منٹ میں ویب سائٹ پر نظر آئے گا۔')
    return {'pushed': True}


# --- update the app from GitHub -------------------------------------------------------------------
def job_update(job):
    job['total'] = 3
    if not os.path.isdir(os.path.join(store.ROOT, '.git')):
        raise RuntimeError('یہ ایپ GitHub سے نہیں لی گئی، اس لیے خود اپ ڈیٹ نہیں ہو سکتی۔')
    before = git('rev-parse', 'HEAD')
    job['log'].append('• GitHub سے نئی چیزیں لا رہا ہے…')
    git('pull', '--rebase', '--autostash')
    after = git('rev-parse', 'HEAD')
    job['done'] = 1
    if before == after:
        job['log'].append('✓ ایپ پہلے سے تازہ ہے، کوئی نئی چیز نہیں۔')
        job['done'] = 3
        return {'changed': False, 'restart': False}
    news = [l for l in git('log', '--format=%s', f'{before}..{after}', '--', 'app', '*.bat', '*.ps1').splitlines() if l.strip()]
    job['log'].append(f'✓ نئی تبدیلیاں آ گئیں ({len(news)})')
    for l in news[:8]:
        job['log'].append('   – ' + l)
    if not claude.sdk_installed():
        job['log'].append('• Claude کی لائبریری انسٹال ہو رہی ہے…')
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', 'anthropic'],
                       capture_output=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    job['done'] = 2
    restart = bool(news)
    if restart:
        job['log'].append('• ایپ دوبارہ شروع ہو رہی ہے…')
        threading.Timer(1.5, restart_app).start()
    else:
        job['log'].append('✓ صرف مضامین نئے تھے، دوبارہ شروع کرنے کی ضرورت نہیں۔')
        refresh_preview()
    job['done'] = 3
    return {'changed': True, 'restart': restart}


def restart_app():
    """Start again with the new code. Start-Paigam.bat restarts us on exit code 3."""
    try:
        SERVER['srv'].server_close()
    except Exception:  # noqa: BLE001
        pass
    if os.environ.get('PAIGAM_LAUNCHER') == 'bat':
        os._exit(3)
    args = [a for a in sys.argv if a != '--no-browser'] + ['--no-browser']
    subprocess.Popen([sys.executable] + args, cwd=os.getcwd())
    os._exit(0)


SERVER = {}


def update_check():
    """How many new versions are waiting on GitHub (0 if none or offline)."""
    if not os.path.isdir(os.path.join(store.ROOT, '.git')):
        return 0
    try:
        git('fetch', '-q')
        return int(git('rev-list', '--count', 'HEAD..@{u}', '--', 'app', '*.bat', '*.ps1') or 0)
    except Exception:  # noqa: BLE001
        return 0


# --- articles pasted complete: no Claude, kept exactly as written --------------------------------------
def as_is(text, date):
    text = (text or '').replace('\r\n', '\n').strip()
    if not text:
        raise RuntimeError('پہلے مضمون یہاں چسپاں کریں۔')
    a = legacy.parse_standard(text)
    if not a:
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        d = legacy.parse_date(lines[1]) if len(lines) > 1 else None
        a = {'date': '', 'title_ar': '', 'title_ur': '', 'hadith_label': '', 'hadith': '',
             'ayah_ref': '', 'ayah_label': '', 'ayah_text': '', 'paragraphs': lines}
        if d:   # first line = title, second = date (his usual start)
            a['date'] = d
            a['title_ar'], a['title_ur'] = script_lead_ar(lines[0])
            a['paragraphs'] = lines[2:]
        elif lines and len(lines[0]) < 160 and len(lines) > 1:
            a['title_ar'], a['title_ur'] = script_lead_ar(lines[0])
            a['paragraphs'] = lines[1:]
    a['date'] = a.get('date') or date or time.strftime('%Y-%m-%d')
    a['topics'] = []
    a['status'] = 'draft'
    a['source'] = 'as-written'   # the book shows it exactly, without splitting paragraphs
    return a


def script_lead_ar(line):
    from lib import script
    return script.lead_ar(line)


# --- sharing (copy text + link) -------------------------------------------------------------------------------
def book_url():
    try:
        return site_url(git('remote', 'get-url', 'origin'))
    except Exception:  # noqa: BLE001
        return ''


def _resolve(text, en=False):
    def rep(m):
        ref = m.group(1).strip()
        try:
            ar = quran.verse_text(ref)
            return f'﴿{ar}﴾ ({quran.label_en(ref)}: “{quran.verse_en(ref)}”)' if en else f'﴿{ar}﴾'
        except ValueError:
            return m.group(0)
    return quran.MARKER_RE.sub(rep, text or '')


def _short(text, n=280):
    t = ' '.join(quran.MARKER_RE.sub(' ', text or '').split())
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'


def share_texts(a):
    bk, base = store.book(), book_url()
    out = {'book_url': base, 'live': bool(base)}
    first = (a.get('paragraphs') or [''])[0]
    label = a.get('ayah_label') or (quran.label(a['ayah_ref']) if a.get('ayah_ref') else '')
    ayah = a.get('ayah_text') or (quran.verse_text(a['ayah_ref']) if a.get('ayah_ref') else '')
    url = f"{base}a/{a['id']}.html" if base else ''
    head = f"📖 *{bk.get('title', 'پیغام قرآن')}* — {bk.get('author', '')}"
    out['url_ur'] = url
    out['short_ur'] = f"{head}\n\n*{a.get('title_ur', '')}*\n{label}\n\n{_short(first)}\n\n👇 پورا مضمون پڑھیں:\n{url}".strip()
    # same shape as his old WhatsApp posts
    hl = a.get('hadith_label') or 'قرآن و حدیث کی روشنی میں'
    parts = [f"{_resolve(a.get('title_ar', ''))}\n*{a.get('title_ur', '')}*".strip(), a.get('date', ''),
             f"{hl}....\n{a['hadith']}" if a.get('hadith') else '',
             f"پیغام قرآن : آج کی خاص پوسٹ :{bk.get('author', '')}: {label} : {ayah}" if ayah else '']
    parts += [_resolve(p) for p in a.get('paragraphs', [])]
    parts += [f"— {bk.get('author', '')}", f"👇 پوری کتاب: {base}" if base else '']
    out['full_ur'] = '\n\n'.join(x for x in parts if x and x.strip())
    # whole article + its online page: what the one-click copy puts on the clipboard
    out['copy_ur'] = '\n\n'.join(x for x in parts[:-1] + [f"👇 آن لائن پڑھیں:\n{url}" if url else '']
                                  if x and x.strip())
    e = store.get_en(a['id'])
    if e and e.get('status') == 'published' and e.get('paragraphs'):
        url_en = f"{base}en/a/{a['id']}.html" if base else ''
        lab = quran.label_en(a['ayah_ref']) if a.get('ayah_ref') else ''
        mean = f'“{quran.verse_en(a["ayah_ref"])}”' if a.get('ayah_ref') else ''
        head_en = f"📖 *{bk.get('title_en') or 'Paigam-e-Quran'}* — {bk.get('author_en') or bk.get('author', '')}"
        out['url_en'] = url_en
        out['short_en'] = f"{head_en}\n\n*{e.get('title', '')}*\n{lab}\n\n{_short(e['paragraphs'][0])}\n\n👇 Read the full article:\n{url_en}".strip()
        parts = [_resolve(a.get('title_ar', '')), f"*{e.get('title', '')}*", a.get('date', ''), e.get('hadith', ''),
                 f"{lab}\n{ayah}\n{mean}" if ayah else '']
        parts += [_resolve(p, en=True) for p in e['paragraphs']]
        parts += [f"— {bk.get('author_en') or bk.get('author', '')}", f"👇 The whole book: {base}en/" if base else '']
        out['full_en'] = '\n\n'.join(x for x in parts if x and x.strip())
    return out


def is_online(url):
    """True when the page answers on the live website (GitHub Pages)."""
    import urllib.request
    try:
        req = urllib.request.Request(url + ('&' if '?' in url else '?') + 't=' + str(int(time.time())),
                                     headers={'User-Agent': 'Paigam-e-Quran desk', 'Cache-Control': 'no-cache'})
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200
    except Exception:  # noqa: BLE001
        return False


def share_today():
    """The newest published article: its whole text with its online links, ready to copy."""
    arts = [a for a in store.all_articles(include_drafts=False) if a.get('status') == 'published']
    if not arts:
        return {'error': 'ابھی کوئی شائع شدہ مضمون نہیں۔'}
    return share_one(max(arts, key=lambda x: (x.get('date') or '', x['id'])))


def share_one(a):
    if a.get('status') != 'published':
        return {'error': 'یہ مضمون ابھی شائع نہیں ہوا۔'}
    s = share_texts(a)
    text = s['copy_ur']
    if s.get('url_en'):
        text += f"\n\n🇬🇧 Read in English:\n{s['url_en']}"
    # the link also goes first, alone on its line: WhatsApp folds long posts ("Read more"),
    # and a link at the very top is always visible, tappable and gives the preview card
    if s.get('url_ur'):
        text = f"{s['url_ur']}\n\n{text}"
    return {'id': a['id'], 'date': a.get('date', ''), 'title': a.get('title_ur', ''), 'text': text,
            'url': s.get('url_ur', ''), 'url_en': s.get('url_en', ''), 'live': s['live']}


# --- HTTP --------------------------------------------------------------------------------------------
def en_state(a, e=None):
    e = e if e is not None else store.get_en(a['id'])
    if not e or not e.get('paragraphs'):
        return 'none'
    if e.get('urdu_hash') and e['urdu_hash'] != store.urdu_hash(a):
        return 'outdated'
    return e.get('status') or 'review'


def summary(a):
    d = {k: a.get(k, '') for k in ('id', 'date', 'title_ur', 'topics', 'status', 'ayah_label', 'ayah_ref', 'source')}
    e = store.get_en(a['id'])
    d['en'] = en_state(a, e)
    d['title_en'] = (e or {}).get('title', '')
    try:
        d['ayah_ar'] = quran.verse_text(a['ayah_ref']) if a.get('ayah_ref') else ''
    except Exception:  # noqa: BLE001
        d['ayah_ar'] = ''
    return d


def translate_one(aid):
    a = store.get(aid)
    if not a:
        return None
    e = ai.translate(a)
    notes = e.pop('_notes', '')
    missing = e.pop('_missing', False)
    # Claude nearly always adds a remark, so a remark alone must not hold the English back.
    # Only a translation that lost a Quran verse waits for review.
    if store.book().get('auto_publish_english') and not missing:
        e['status'] = 'published'
    with LOCK:
        store.save_en(aid, e)
    return notes


def job_translate(job, ids):
    job['total'] = len(ids)
    failed = 0
    for aid in ids:
        a = store.get(aid)
        try:
            notes = translate_one(aid)
            job['log'].append(f'✓ {a.get("date", "")} {(a.get("title_ur") or "")[:60]}' + (f'  ⚠ {notes}' if notes else ''))
        except claude.ClaudeError as ex:
            failed += 1
            job['log'].append(f'✗ {a.get("date", "")} {(a.get("title_ur") or "")[:60]}: {ex}')
            if failed >= 3 and failed == job['done'] + 1:
                raise
        job['done'] += 1
    refresh_preview()
    return {'translated': job['done'] - failed, 'failed': failed}


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # keep the console window quiet: only real problems are shown
        try:
            sys.stderr.write('  ' + (fmt % args) + '\n')
        except Exception:  # noqa: BLE001
            pass

    def log_error(self, fmt, *args):
        if args and args[0] == 404:
            return
        self.log_message(fmt, *args)

    def log_request(self, code='-', size='-'):
        if isinstance(code, int) and code >= 400 and code != 404:
            self.log_message('"%s" %s', self.requestline, code)

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get('Content-Length') or 0)
        return json.loads(self.rfile.read(n).decode('utf-8')) if n else {}

    def translate_path(self, path):
        p = urlparse(path).path
        if p.startswith('/book/'):
            base, rel = PREVIEW, p[len('/book/'):]
        else:
            base, rel = UI, p.lstrip('/')
        rel = rel or 'index.html'
        if rel == 'favicon.ico':
            base, rel = UI, 'favicon.svg'
        full = os.path.normpath(os.path.join(base, *[x for x in rel.split('/') if x not in ('', '..')]))
        if os.path.isdir(full):
            full = os.path.join(full, 'index.html')
        return full

    def end_headers(self):
        if not self.path.startswith('/api/'):
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def guard(self):
        # only pages served by this app may call the API
        origin = self.headers.get('Origin')
        if origin and urlparse(origin).hostname not in ('localhost', '127.0.0.1'):
            self.send_json({'error': 'forbidden'}, 403)
            return False
        return True

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == '/book' :
            self.send_response(302); self.send_header('Location', '/book/'); self.end_headers(); return
        if not u.path.startswith('/api/'):
            if not os.path.isfile(self.translate_path(self.path)):
                return self.send_error(404)  # quietly, no traceback in the window
            try:
                return super().do_GET()
            except (ConnectionError, OSError):
                return  # the browser closed the page mid-way: nothing to do
        try:
            if u.path == '/api/status':
                remote = ''
                try:
                    remote = git('remote', 'get-url', 'origin')
                except Exception:  # noqa: BLE001
                    pass
                arts = store.all_articles()
                return self.send_json({'claude': claude.status(), 'git_remote': remote, 'book': store.book(),
                                       'counts': {s: sum(1 for a in arts if a.get('status') == s)
                                                  for s in ('published', 'review', 'draft')},
                                       'en_counts': {s: sum(1 for a in arts if en_state(a) == s)
                                                     for s in ('none', 'review', 'outdated', 'published')},
                                       'site_url': site_url(remote), 'boot': BOOT})
            if u.path == '/api/articles':
                return self.send_json([summary(a) for a in reversed(store.all_articles())])
            if u.path == '/api/article':
                a = store.get(q.get('id', ''))
                if not a:
                    return self.send_json({'error': 'نہیں ملا'}, 404)
                e = store.get_en(a['id'])
                return self.send_json({'article': a, 'verses': ai.verse_report(a), 'en': e, 'en_state': en_state(a, e)})
            if u.path == '/api/topics':
                return self.send_json(store.topics())
            if u.path == '/api/settings':
                return self.send_json(claude.status())
            if u.path == '/api/update/check':
                return self.send_json({'behind': update_check()})
            if u.path == '/api/share/today':
                return self.send_json(share_today())
            if u.path == '/api/online':
                url, base = q.get('url', ''), book_url()
                if not base or not url.startswith(base):
                    return self.send_json({'live': False})
                return self.send_json({'live': is_online(url)})
            if u.path == '/api/share':
                a = store.get(q.get('id', ''))
                if not a:
                    return self.send_json({'error': 'نہیں ملا'}, 404)
                return self.send_json(share_texts(a))
            if u.path == '/api/share/one':
                a = store.get(q.get('id', ''))
                if not a:
                    return self.send_json({'error': 'نہیں ملا'}, 404)
                return self.send_json(share_one(a))
            if u.path == '/api/job':
                j = JOBS.get(q.get('id', ''))
                return self.send_json(j or {'error': 'نہیں ملا'}, 200 if j else 404)
            if u.path == '/api/verse':
                ref = q.get('ref', '')
                p = quran.parse_ref(ref)
                if not p:
                    return self.send_json({'error': 'غلط حوالہ'}, 400)
                return self.send_json({'ref': quran.ref_key(p), 'text': quran.verse_text(p), 'label': quran.label(p)})
            if u.path == '/api/find-verse':
                return self.send_json(quran.find(q.get('text', ''), top=5))
            if u.path == '/api/surahs':
                return self.send_json([{'n': s['n'], 'name': s['ur'], 'count': s['count']} for s in quran.data()['surahs']])
            self.send_json({'error': 'not found'}, 404)
        except Exception as ex:  # noqa: BLE001
            traceback.print_exc()
            self.send_json({'error': str(ex)}, 500)

    def do_POST(self):
        if not self.guard():
            return
        u = urlparse(self.path)
        try:
            b = self.body()
            if u.path == '/api/settings':
                key = b.get('api_key')
                claude.save_settings(mode=b.get('mode'), api_key=key if key else None,
                                     api_model=b.get('api_model'), cli_model=b.get('cli_model'))
                return self.send_json(claude.status())
            if u.path == '/api/settings/test':
                try:
                    name = claude.test_api(b.get('api_key') or None)
                    return self.send_json({'ok': True, 'model': name})
                except claude.ClaudeError as ex:
                    return self.send_json({'ok': False, 'error': str(ex)})
            if u.path == '/api/update':
                return self.send_json({'job': start_job('update', job_update)['id']})
            if u.path == '/api/read-file':
                try:
                    text, warn = filetext.read_any(b.get('name', ''), base64.b64decode(b.get('data', '')))
                except filetext.FileError as ex:
                    return self.send_json({'error': str(ex)}, 400)
                if not text.strip():
                    return self.send_json({'error': 'اس فائل میں کوئی متن نہیں ملا۔ (No text found)'}, 400)
                return self.send_json({'text': text, 'warning': warn})
            if u.path == '/api/grammar':
                return self.send_json({'issues': ai.grammar_issues(b.get('text', ''))})
            if u.path == '/api/asis':
                a = as_is(b.get('text', ''), b.get('date'))
                return self.send_json({'article': a, 'verses': ai.verse_report(a)})
            if u.path == '/api/compose':
                a, verses, notes = ai.compose(b.get('text', ''), b.get('date'))
                return self.send_json({'article': a, 'verses': verses, 'notes': notes})
            if u.path == '/api/check':
                a = b.get('article') or {}
                return self.send_json({'verses': ai.verse_report(a, b.get('heard'))})
            if u.path == '/api/save':
                a = b.get('article') or {}
                d = store.find_duplicate(a)
                if d and not b.get('allow_duplicate'):
                    return self.send_json({'duplicate': {'id': d['id'], 'date': d.get('date', ''),
                                                         'title': d.get('title_ur', ''), 'status': d.get('status', '')}})
                old = a.get('id')
                carry = None
                if old and store.get(old) and old[:10] != a.get('date', old[:10]):
                    carry = store.get_en(old)
                    with LOCK:
                        store.delete(old)
                    a['id'] = ''
                a['paragraphs'] = [p.strip() for p in a.get('paragraphs', []) if p and p.strip()]
                with LOCK:
                    aid = store.save(a)
                    if carry:
                        store.save_en(aid, carry)
                job = None
                if a.get('status') == 'published' and en_state(a) in ('none', 'outdated') and claude.status()['found']:
                    job = start_job('translate', job_translate, [aid])['id']  # English waits for review
                refresh_preview()
                return self.send_json({'id': aid, 'translate_job': job})
            if u.path == '/api/translate':
                ids = b.get('ids')
                if ids is None:  # every published article without a current English version
                    ids = [a['id'] for a in store.all_articles()
                           if a.get('status') == 'published' and en_state(a) in ('none', 'outdated')]
                job = start_job('translate', job_translate, ids)
                return self.send_json({'job': job['id'], 'count': len(ids)})
            if u.path == '/api/save-en':
                aid, e = b.get('id', ''), b.get('en') or {}
                a = store.get(aid)
                if not a:
                    return self.send_json({'error': 'not found'}, 404)
                old = store.get_en(aid) or {}
                e = {'title': e.get('title', '').strip(), 'hadith': e.get('hadith', '').strip(),
                     'paragraphs': [p.strip() for p in e.get('paragraphs', []) if p and p.strip()],
                     'status': e.get('status') or old.get('status') or 'review',
                     'translated_by': old.get('translated_by', 'human') if e.get('paragraphs') else 'human',
                     'urdu_hash': store.urdu_hash(a) if e.get('status') == 'published' else old.get('urdu_hash', store.urdu_hash(a))}
                with LOCK:
                    store.save_en(aid, e)
                refresh_preview()
                return self.send_json({'ok': True, 'en_state': en_state(a)})
            if u.path == '/api/approve-en':
                n = 0
                with LOCK:
                    for aid in b.get('ids', []):
                        e, a = store.get_en(aid), store.get(aid)
                        if e and a:
                            e['status'] = 'published'
                            e['urdu_hash'] = store.urdu_hash(a)
                            store.save_en(aid, e)
                            n += 1
                refresh_preview()
                return self.send_json({'approved': n})
            if u.path == '/api/delete':
                with LOCK:
                    store.delete(b.get('id', ''))
                return self.send_json({'ok': True})
            if u.path == '/api/approve':
                n = 0
                with LOCK:
                    for aid in b.get('ids', []):
                        a = store.get(aid)
                        if a:
                            a['status'] = 'published'
                            store.save(a)
                            n += 1
                refresh_preview()
                return self.send_json({'approved': n})
            if u.path == '/api/import':
                job = start_job('import', job_import, b.get('files', []), b.get('use_claude', True))
                return self.send_json({'job': job['id']})
            if u.path == '/api/topics/suggest':
                job = start_job('topics', job_topics, b.get('only_new', False))
                return self.send_json({'job': job['id']})
            if u.path == '/api/topics/save':
                topics = [t for t in b.get('topics', []) if t.get('id') and t.get('name')]
                with LOCK:
                    store.save_topics(topics)
                    for aid, ts in (b.get('assign') or {}).items():
                        a = store.get(aid)
                        if a and a.get('topics') != ts:
                            a['topics'] = ts
                            store.save(a)
                    for aid, ref in (b.get('refs') or {}).items():  # the surah and ayah the article is about
                        a, r = store.get(aid), quran.parse_ref(ref or '')
                        if not a or not r or r['from'] > quran.data()['surahs'][r['surah'] - 1]['count']:
                            continue
                        if a.get('ayah_ref') != ref:
                            a['ayah_ref'], a['ayah_label'] = ref, quran.label(ref)
                            store.save(a)
                refresh_preview()
                return self.send_json({'ok': True})
            if u.path == '/api/preview':
                with BUILD_LOCK:
                    r = build_book.build(include_drafts=b.get('drafts', True), out=PREVIEW)
                return self.send_json(r)
            if u.path == '/api/publish':
                job = start_job('publish', job_publish, b.get('message', ''))
                return self.send_json({'job': job['id']})
            self.send_json({'error': 'not found'}, 404)
        except claude.ClaudeError as ex:
            self.send_json({'error': str(ex)}, 502)
        except Exception as ex:  # noqa: BLE001
            traceback.print_exc()
            self.send_json({'error': str(ex)}, 500)


def refresh_preview():
    def run():
        try:
            with BUILD_LOCK:
                build_book.build(include_drafts=True, out=PREVIEW)
        except Exception:  # noqa: BLE001
            traceback.print_exc()
    threading.Thread(target=run, daemon=True).start()


def site_url(remote):
    import re
    m = re.search(r'github\.com[:/]([^/]+)/([^/.]+)', remote or '')
    return f'https://{m.group(1).lower()}.github.io/{m.group(2)}/' if m else ''


def open_browser(url):
    """Prefer Google Chrome in a clean app window (voice typing works best there)."""
    for base in (os.environ.get('PROGRAMFILES', ''), os.environ.get('PROGRAMFILES(X86)', ''), os.environ.get('LOCALAPPDATA', '')):
        chrome = os.path.join(base, 'Google', 'Chrome', 'Application', 'chrome.exe')
        if base and os.path.exists(chrome):
            subprocess.Popen([chrome, f'--app={url}', '--start-maximized'])
            return
    webbrowser.open(url)


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    try:
        build_book.build(include_drafts=True, out=PREVIEW)
    except Exception:  # noqa: BLE001
        traceback.print_exc()
    url = f'http://localhost:{PORT}/'
    try:
        srv = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
        SERVER['srv'] = srv
    except OSError:
        # already running (e.g. the shortcut was clicked twice): just show it
        print(f'  Paigam-e-Quran is already running at {url}')
        open_browser(url)
        return
    # English only: the Windows console font cannot show Urdu letters
    print('\n  Paigam-e-Quran writing desk')
    print(f'  Running at {url}')
    print('  Keep this window open. Closing it stops the app.\n')
    if '--no-browser' not in sys.argv:
        threading.Timer(1.0, lambda: open_browser(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
