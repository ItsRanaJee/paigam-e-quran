"""Articles live as plain text files in content/articles/<year>/<id>.md.

    ---
    id: 2026-12-04-01
    date: 2026-12-04
    title_ar: ...            (short Arabic heading, verbatim, or a {{ref}} marker)
    title_ur: ...
    topics: durood, akhlaq
    ayah_ref: 33:56
    ayah_label: سورہ الاحزاب آیت ٥٦
    ayah_text: ...           (left empty: exact text is filled from the Quran data)
    hadith_label: قرآن و حدیث کی روشنی میں
    hadith: ...
    status: published        (published | review | draft)
    source: ...
    ---
    First paragraph.

    Second paragraph, may contain {{94:4}} verse markers.

Every value is one line, so the files stay easy to read and edit by hand.
"""
import hashlib, json, os, re, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CONTENT = os.path.join(ROOT, 'content')
ARTICLES = os.path.join(CONTENT, 'articles')
TOPICS = os.path.join(CONTENT, 'topics.json')
BOOK = os.path.join(CONTENT, 'book.json')

FIELDS = ['id', 'date', 'title_ar', 'title_ur', 'topics', 'ayah_ref', 'ayah_label', 'ayah_text',
          'hadith_label', 'hadith', 'status', 'source']


def _clean(v):
    return re.sub(r'\s*\n\s*', ' ', str(v or '')).strip()


def parse(text):
    text = text.replace('\r\n', '\n').lstrip('﻿')
    meta, body = {}, text
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', text, re.S)
    if m:
        for line in m.group(1).split('\n'):
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip()
        body = m.group(2)
    meta['topics'] = [t.strip() for t in meta.get('topics', '').split(',') if t.strip()]
    meta['paragraphs'] = [p.strip() for p in re.split(r'\n\s*\n', body) if p.strip()]
    return meta


def dump(a):
    lines = ['---']
    for k in FIELDS:
        v = a.get(k, '')
        if k == 'topics':
            v = ', '.join(a.get('topics') or [])
        lines.append(f'{k}: {_clean(v)}')
    lines.append('---')
    body = '\n\n'.join(p.strip() for p in a.get('paragraphs', []) if p.strip())
    return '\n'.join(lines) + '\n' + body + '\n'


def path_for(aid):
    return os.path.join(ARTICLES, aid[:4], aid + '.md')


def all_articles(include_drafts=True):
    out = []
    if not os.path.isdir(ARTICLES):
        return out
    for dp, _, files in os.walk(ARTICLES):
        for f in files:
            if f.endswith('.md') and not f.endswith('.en.md'):
                with open(os.path.join(dp, f), encoding='utf-8') as fh:
                    a = parse(fh.read())
                a.setdefault('id', f[:-3])
                a.setdefault('status', 'published')
                if include_drafts or a['status'] == 'published':
                    out.append(a)
    out.sort(key=lambda a: (a.get('date', ''), a['id']))
    return out


def get(aid):
    p = path_for(aid)
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as fh:
        a = parse(fh.read())
    a['id'] = aid
    return a


def new_id(date):
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', date or ''):
        date = datetime.date.today().isoformat()
    n = 1
    while os.path.exists(path_for(f'{date}-{n:02d}')):
        n += 1
    return f'{date}-{n:02d}'


def save(a):
    if not a.get('id') or not re.match(r'^\d{4}-\d{2}-\d{2}-\d{2,3}$', a['id']):
        a['id'] = new_id(a.get('date'))
    p = path_for(a['id'])
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(dump(a))
    return a['id']


def delete(aid):
    for p in (path_for(aid), en_path(aid)):
        if os.path.exists(p):
            os.remove(p)


# --- English translations: <id>.en.md next to the Urdu file ----------------------------------
EN_FIELDS = ['id', 'title', 'hadith', 'status', 'translated_by', 'urdu_hash']


def en_path(aid):
    return path_for(aid)[:-3] + '.en.md'


def urdu_hash(a):
    keys = ('title_ur', 'hadith', 'ayah_ref', 'ayah_text', 'title_ar')
    raw = '\n'.join(str(a.get(k, '')) for k in keys) + '\n' + '\n'.join(a.get('paragraphs', []))
    return hashlib.sha1(raw.encode('utf-8')).hexdigest()[:12]


def get_en(aid):
    p = en_path(aid)
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as fh:
        e = parse(fh.read())
    e['id'] = aid
    e.pop('topics', None)
    return e


def save_en(aid, e):
    lines = ['---']
    for k in EN_FIELDS:
        v = aid if k == 'id' else e.get(k, '')
        lines.append(f'{k}: {_clean(v)}')
    lines.append('---')
    body = '\n\n'.join(p.strip() for p in e.get('paragraphs', []) if p.strip())
    p = en_path(aid)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(lines) + '\n' + body + '\n')


def read_json(path, default):
    try:
        with open(path, encoding='utf-8') as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write('\n')


def topics():
    return read_json(TOPICS, {'topics': []})['topics']


def save_topics(lst):
    write_json(TOPICS, {'topics': lst})


def book():
    return read_json(BOOK, {'title': 'پیغام قرآن', 'author': 'جمال احمد',
                            'subtitle': 'قرآن و حدیث کی روشنی میں — آج کی خاص پوسٹ'})
