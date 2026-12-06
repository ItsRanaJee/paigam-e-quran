"""Exact Quran text lookup and verse matching.

Verses are never trusted from speech recognition or typing. Articles store
references like {{33:56}}, and this module fills in the exact Indo-Pak text
(King Fahd Quran Complex) at build time.
"""
import json, os, re, difflib

_DATA = None
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(HERE, '..', 'data', 'quran.json')

U_DIGITS = '٠١٢٣٤٥٦٧٨٩'
P_DIGITS = '۰۱۲۳۴۵۶۷۸۹'


def data():
    global _DATA
    if _DATA is None:
        with open(DATA_FILE, encoding='utf-8') as f:
            _DATA = json.load(f)
        _DATA['_skel'] = [[skeleton(a) for a in s] for s in _DATA['simple']]
    return _DATA


def to_ascii_digits(s):
    for i, ch in enumerate(U_DIGITS):
        s = s.replace(ch, str(i))
    for i, ch in enumerate(P_DIGITS):
        s = s.replace(ch, str(i))
    return s


def urdu_digits(n):
    return ''.join(U_DIGITS[int(d)] for d in str(n))


# --- normalisation: reduce Arabic/Urdu script to a bare letter skeleton -----
_MARKS = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ࣓-ࣿ]')
_MAP = str.maketrans({
    'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ٲ': 'ا', 'ٳ': 'ا',
    'ى': 'ي', 'ی': 'ي', 'ے': 'ي', 'ئ': 'ي', 'ې': 'ي', 'ۓ': 'ي',
    'ة': 'ه', 'ۃ': 'ه', 'ہ': 'ه', 'ھ': 'ه', 'ۂ': 'ه',
    'ک': 'ك', 'گ': 'ك',
    'ؤ': 'و', 'ۄ': 'و',
    'ء': '', 'ٹ': 'ت', 'ڈ': 'د', 'ڑ': 'ر', 'ں': 'ن', 'پ': 'ب', 'چ': 'ج', 'ژ': 'ز',
})


def skeleton(text):
    t = _MARKS.sub('', text).translate(_MAP)
    t = re.sub(r'[^ء-ي ]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


# --- references ---------------------------------------------------------------
REF_RE = re.compile(r'^\s*(\d{1,3})\s*:\s*(\d{1,3})(?:\s*-\s*(\d{1,3}))?(?:\s*/\s*(\d{1,3})(?:\s*-\s*(\d{1,3}))?)?\s*$')


def parse_ref(ref):
    """'33:56' | '2:255-257' | '94:4/1-3' (word range) -> dict or None"""
    m = REF_RE.match(to_ascii_digits(ref or ''))
    if not m:
        return None
    s, a, b, w1, w2 = m.groups()
    s, a = int(s), int(a)
    b = int(b) if b else a
    d = data()
    if not (1 <= s <= 114) or not (1 <= a <= b <= d['surahs'][s - 1]['count']):
        return None
    r = {'surah': s, 'from': a, 'to': b}
    if w1:
        r['w1'] = int(w1)
        r['w2'] = int(w2) if w2 else int(w1)
    return r


def ref_key(r):
    k = f"{r['surah']}:{r['from']}" + (f"-{r['to']}" if r['to'] != r['from'] else '')
    if 'w1' in r:
        k += f"/{r['w1']}" + (f"-{r['w2']}" if r['w2'] != r['w1'] else '')
    return k


def verse_text(ref, numbered=None):
    """Exact Indo-Pak text for a reference string. Raises ValueError if invalid."""
    r = parse_ref(ref) if isinstance(ref, str) else ref
    if not r:
        raise ValueError(f'غلط حوالہ: {ref}')
    d = data()
    ayat = d['indopak'][r['surah'] - 1][r['from'] - 1:r['to']]
    if 'w1' in r:
        words = ' '.join(ayat).split()
        return ' '.join(words[r['w1'] - 1:r['w2']])
    multi = len(ayat) > 1 if numbered is None else numbered
    if multi:
        return ' '.join(f'{t} ﴿{urdu_digits(r["from"] + i)}﴾' for i, t in enumerate(ayat))
    return ayat[0]


def verse_en(ref):
    """Saheeh International English translation for a reference (word ranges -> whole verse)."""
    r = parse_ref(ref) if isinstance(ref, str) else ref
    if not r:
        raise ValueError(f'bad reference: {ref}')
    ayat = data()['en'][r['surah'] - 1][r['from'] - 1:r['to']]
    if len(ayat) > 1:
        return ' '.join(f'{t} ({r["from"] + i})' for i, t in enumerate(ayat))
    return ayat[0]


def label_en(ref):
    """'33:56' -> 'Surah Al-Ahzaab 33:56'"""
    r = parse_ref(ref) if isinstance(ref, str) else ref
    if not r:
        return ''
    s = data()['surahs'][r['surah'] - 1]
    a = f"{r['from']}" + (f"-{r['to']}" if r['to'] != r['from'] else '')
    return f"Surah {s['en']} {r['surah']}:{a}"


def surah_name(n):
    return data()['surahs'][n - 1]['ur']


def label(ref):
    """'33:56' -> 'سورہ الاحزاب آیت ٥٦'"""
    r = parse_ref(ref) if isinstance(ref, str) else ref
    if not r:
        return ''
    a = urdu_digits(r['from']) + ('–' + urdu_digits(r['to']) if r['to'] != r['from'] else '')
    return f"سورہ {surah_name(r['surah'])} آیت {a}"


def find_surah(name):
    """Match an Urdu/Arabic surah name as people write it ('الاحزاب', 'الم نشرح')."""
    n = skeleton(name).replace(' ', '')
    if not n:
        return None
    alias = {'المنشرح': 94, 'المنشرح': 94, 'انشراح': 94, 'الدهر': 76, 'بنياسراييل': 17, 'غافر': 40, 'المومن': 40}
    for k, v in alias.items():
        if n == k:
            return v
    best, score = None, 0.0
    for s in data()['surahs']:
        c = skeleton(s['ur']).replace(' ', '')
        if c == n or c.lstrip('ال') == n.lstrip('ال'):
            return s['n']
        sc = difflib.SequenceMatcher(None, n, c).ratio()
        if sc > score:
            best, score = s['n'], sc
    return best if score >= 0.75 else None


def parse_label(text):
    """'سورہ الاحزاب آیت ٥٦' -> '33:56' (or None)"""
    t = to_ascii_digits(text)
    m = re.search(r'سور[ہةۃه]\s*(.+?)\s*(?:،|,)?\s*آیت\s*(?:نمبر\s*)?(\d+)(?:\s*[-–تا]+\s*(\d+))?', t)
    if not m:
        return None
    s = find_surah(m.group(1))
    if not s:
        return None
    ref = f'{s}:{m.group(2)}' + (f'-{m.group(3)}' if m.group(3) else '')
    return ref if parse_ref(ref) else None


# --- fuzzy matching: what verse is this text? ----------------------------------
def similarity(a, b):
    a, b = skeleton(a), skeleton(b)
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def check(ref, heard):
    """How well does heard/typed text agree with the verse at ref (0..1).
    Partial quotes are compared against the best window of the verse."""
    r = parse_ref(ref)
    if not r or not heard.strip():
        return 0.0
    d = data()
    full = ' '.join(d['_skel'][r['surah'] - 1][r['from'] - 1:r['to']])
    h = skeleton(heard)
    if not h:
        return 0.0
    if len(h) >= len(full) * 0.8:
        return difflib.SequenceMatcher(None, h, full, autojunk=False).ratio()
    fw, n = full.split(), max(1, len(h.split()))
    best = 0.0
    for i in range(0, max(1, len(fw) - n + 1)):
        win = ' '.join(fw[i:i + n])
        best = max(best, difflib.SequenceMatcher(None, h, win, autojunk=False).ratio())
    return best


def find(text, top=3):
    """Find the verses that best match a piece of Arabic (or Urdu-script) text."""
    h = skeleton(text)
    if len(h) < 6:
        return []
    d = data()
    grams = {h[i:i + 3] for i in range(len(h) - 2)}
    cands = []
    for si, sur in enumerate(d['_skel']):
        for ai, sk in enumerate(sur):
            hit = sum(1 for g in grams if g in sk)
            if hit:
                cands.append((hit, si, ai))
    cands.sort(reverse=True)
    out = []
    for _, si, ai in cands[:60]:
        ref = f'{si + 1}:{ai + 1}'
        out.append((round(check(ref, text), 3), ref))
    out.sort(reverse=True)
    return [{'ref': r, 'score': s, 'label': label(r)} for s, r in out[:top]]


MARKER_RE = re.compile(r'\{\{\s*([0-9٠-٩۰-۹:/\-\s]+?)\s*\}\}')


def markers(text):
    return [m.group(1).strip() for m in MARKER_RE.finditer(text or '')]
