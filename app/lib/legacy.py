"""Import old articles (.txt, .docx, .md) into the article format.

The author's posts follow a fixed pattern, so most are split and labelled
without Claude, word for word. Anything that does not fit the pattern goes to
Claude, which may only cut the text into fields, never rewrite it; every field
Claude returns is checked to be an exact piece of the original.
"""
import datetime, io, re, zipfile
from xml.etree import ElementTree as ET

from . import quran, script, claude

MONTHS = {m: i for i, m in enumerate(
    ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september',
     'october', 'november', 'december'], 1)}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())})
UR_MONTHS = {'جنوری': 1, 'فروری': 2, 'مارچ': 3, 'اپریل': 4, 'مئی': 5, 'جون': 6, 'جولائی': 7,
             'اگست': 8, 'ستمبر': 9, 'اکتوبر': 10, 'نومبر': 11, 'دسمبر': 12}

BYLINE_RE = re.compile(r'^\s*پیغام\s*قرآن\s*:\s*آج\s*کی\s*خاص\s*پوسٹ\s*:\s*جمال\s*احمد\s*:?\s*')
HADITH_RE = re.compile(r'^\s*(قرآن\s*و\s*حدیث\s+کی\s+روشنی\s+میں)\s*[.۔…]*\s*(.*)$')
LABEL_RE = re.compile(r'^(سور[ہۃةه]\s*\S+(?:\s+\S+)?\s+آیت\s*(?:نمبر\s*)?[٠-٩۰-۹0-9]+(?:\s*[-–]\s*[٠-٩۰-۹0-9]+)?)\s*:?\s*(.*)$', re.S)


# --- reading files ---------------------------------------------------------------
def read_bytes(name, raw):
    n = name.lower()
    if n.endswith('.docx'):
        return docx_text(raw)
    for enc in ('utf-8-sig', 'utf-16'):
        try:
            t = raw.decode(enc)
            if enc == 'utf-16' and not raw[:2] in (b'\xff\xfe', b'\xfe\xff'):
                continue
            return t.replace('\r\n', '\n').replace('\r', '\n')
        except UnicodeDecodeError:
            pass
    return raw.decode('cp1256', 'replace').replace('\r\n', '\n')


def docx_text(raw):
    W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    paras = []
    for p in root.iter(W + 'p'):
        t = ''.join((n.text or '') if n.tag == W + 't' else ('\n' if n.tag in (W + 'br', W + 'cr') else '')
                    for n in p.iter() if n.tag in (W + 't', W + 'br', W + 'cr', W + 'tab'))
        paras.append(t)
    return '\n'.join(paras)


# --- dates -------------------------------------------------------------------------
def parse_date(line):
    t = quran.to_ascii_digits(line).strip().lower()
    m = re.match(r'^([a-z]+)\.?\s*(\d{1,2})(?:st|nd|rd|th)?\s*,?\s*(\d{4})\s*$', t)
    if m and m.group(1) in MONTHS:
        return _iso(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
    m = re.match(r'^(\d{1,2})(?:st|nd|rd|th)?\s+([a-z]+)\.?\s*,?\s*(\d{4})\s*$', t)
    if m and m.group(2) in MONTHS:
        return _iso(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    m = re.match(r'^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$', t)
    if m:
        return _iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.match(r'^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$', t)
    if m:  # Pakistani order: day/month/year
        return _iso(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.match(r'^(\d{1,2})\s+(\S+)\s*،?\s*(\d{4})$', line.strip())
    if m and m.group(2) in UR_MONTHS:
        return _iso(int(quran.to_ascii_digits(m.group(3))), UR_MONTHS[m.group(2)], int(quran.to_ascii_digits(m.group(1))))
    return None


def _iso(y, mo, d):
    try:
        return datetime.date(y, mo, d).isoformat()
    except ValueError:
        return None


# --- splitting a file into articles ----------------------------------------------------
def split_articles(text):
    """An article starts on the line just before its date line."""
    lines = text.replace('\r\n', '\n').split('\n')
    idx = [i for i, l in enumerate(lines) if l.strip() and parse_date(l)]
    if not idx:
        return [text.strip()] if text.strip() else []
    starts = []
    for i in idx:
        j = i - 1
        while j >= 0 and not lines[j].strip():
            j -= 1
        starts.append(max(j, 0))
    starts[0] = 0 if all(not l.strip() for l in lines[:starts[0]]) else starts[0]
    blocks = []
    if starts[0] > 0 and '\n'.join(lines[:starts[0]]).strip():
        blocks.append('\n'.join(lines[:starts[0]]).strip())
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(lines)
        b = '\n'.join(lines[s:e]).strip()
        if b:
            blocks.append(b)
    return blocks


def letters(t):
    return re.sub(r'[^؀-ۿA-Za-z0-9]', '', quran.to_ascii_digits(t))


# --- the standard pattern ------------------------------------------------------------------
def parse_standard(block):
    L = [l.strip() for l in block.split('\n') if l.strip()]
    if len(L) < 3:
        return None
    date = parse_date(L[1])
    if not date:
        return None
    title_ar, title_ur = script.lead_ar(L[0])
    a = {'date': date, 'title_ar': title_ar, 'title_ur': title_ur, 'topics': [],
         'hadith_label': '', 'hadith': '', 'ayah_ref': '', 'ayah_label': '', 'ayah_text': '',
         'paragraphs': []}
    rest = L[2:]
    if rest and HADITH_RE.match(rest[0]):
        m = HADITH_RE.match(rest[0])
        a['hadith_label'] = re.sub(r'\s+', ' ', m.group(1))
        a['hadith'] = m.group(2).strip()
        rest = rest[1:]
    if not rest or not BYLINE_RE.match(rest[0]):
        return None
    line = BYLINE_RE.sub('', rest[0])
    m = LABEL_RE.match(line)
    if m:
        lab = re.sub(r'\s+', ' ', m.group(1))
        a['ayah_label'] = re.sub(r'آیت(?=[٠-٩۰-۹0-9])', 'آیت ', lab)
        ayah, after = script.lead_ar(m.group(2))
        a['ayah_text'] = ayah
        first = after
    else:
        first = line
    a['paragraphs'] = [p for p in [first] + rest[1:] if p.strip()]
    # which verse is it? trust the label, confirm with the text
    ref = quran.parse_label(a['ayah_label']) if a['ayah_label'] else None
    if a['ayah_text']:
        if not ref or quran.check(ref, a['ayah_text']) < 0.75:
            hits = quran.find(a['ayah_text'], top=1)
            if hits and hits[0]['score'] >= 0.75:
                ref = hits[0]['ref']
    a['ayah_ref'] = ref or ''
    # word-for-word check: nothing may be lost
    recon = ' '.join([L[0], L[1], a['hadith_label'], a['hadith'], 'پیغام قرآن آج کی خاص پوسٹ جمال احمد',
                      a['ayah_label'], a['ayah_text']] + a['paragraphs'])
    if letters(recon) != letters(block):
        return None
    return a


SPLIT_SYSTEM = """You split one old article by the Urdu author Jamal Ahmed (series "پیغام قرآن") into fields.
You never rewrite, translate, correct or shorten anything: every value you return is copied exactly, character for character, from the text.
Answer with JSON only."""

SPLIT_PROMPT = """Split this article into fields. Copy every value exactly from the text (same letters, same harakat). Leave a field "" if the article has no such part.

{{
 "date": "YYYY-MM-DD if a date is written, else \\"\\"",
 "title_ar": "the short Arabic phrase that opens the title line, if any",
 "title_ur": "the Urdu title / heading text",
 "hadith_label": "a label such as قرآن و حدیث کی روشنی میں, if present",
 "hadith": "the hadith or quote that follows that label",
 "ayah_label": "the verse reference as written, e.g. سورہ البقرہ آیت ١٥٣",
 "ayah_ref": "that verse as surah:ayah numbers, e.g. 2:153 (this one field you may work out yourself)",
 "ayah_text": "the main Quran verse in Arabic as written",
 "paragraphs": ["the rest of the article, in order, split where the author started a new paragraph"]
}}

ARTICLE:
<<<
{text}
>>>"""


def parse_with_claude(block):
    j = claude.ask_json(SPLIT_PROMPT.format(text=block), system=SPLIT_SYSTEM)
    norm = lambda s: re.sub(r'\s+', ' ', s or '').strip()
    src = norm(block)
    a = {k: norm(j.get(k, '')) for k in ('title_ar', 'title_ur', 'hadith_label', 'hadith', 'ayah_label', 'ayah_text')}
    a['paragraphs'] = [norm(p) for p in j.get('paragraphs', []) if norm(p)]
    bad = [k for k, v in a.items() if k != 'paragraphs' and v and v not in src]
    bad += ['paragraph'] * sum(1 for p in a['paragraphs'] if p not in src)
    a['date'] = j.get('date') if re.match(r'^\d{4}-\d{2}-\d{2}$', j.get('date') or '') else ''
    a['topics'] = []
    ref = j.get('ayah_ref', '')
    a['ayah_ref'] = ref if quran.parse_ref(ref) else ''
    if a['ayah_ref'] and a['ayah_text'] and quran.check(a['ayah_ref'], a['ayah_text']) < 0.75:
        hits = quran.find(a['ayah_text'], top=1)
        a['ayah_ref'] = hits[0]['ref'] if hits and hits[0]['score'] >= 0.75 else ''
    covered = len(letters(' '.join(v for k, v in a.items() if isinstance(v, str)) + ' '.join(a['paragraphs'])))
    if bad or covered < 0.9 * len(letters(block)):
        # Claude changed or dropped text: keep the original untouched instead
        return {'date': a['date'], 'title_ar': '', 'title_ur': a['title_ur'] if a['title_ur'] in src else '',
                'topics': [], 'hadith_label': '', 'hadith': '', 'ayah_ref': a['ayah_ref'], 'ayah_label': '',
                'ayah_text': '', 'paragraphs': [p.strip() for p in re.split(r'\n\s*\n|\n', block) if p.strip()],
                '_note': 'خودکار تقسیم مکمل نہیں ہوئی، اصل متن جوں کا توں رکھا گیا ہے۔ براہِ کرم دیکھ لیں۔'}
    return a


def import_text(name, text, use_claude=True):
    """-> list of (article dict, method) where method is 'pattern' | 'claude' | 'raw'"""
    out = []
    for block in split_articles(text):
        a = parse_standard(block)
        method = 'pattern'
        if not a:
            if use_claude:
                a = parse_with_claude(block)
                method = 'raw' if a.get('_note') else 'claude'
            else:
                a = {'date': '', 'title_ar': '', 'title_ur': '', 'topics': [], 'hadith_label': '', 'hadith': '',
                     'ayah_ref': '', 'ayah_label': '', 'ayah_text': '',
                     'paragraphs': [p.strip() for p in block.split('\n') if p.strip()],
                     '_note': 'یہ مضمون معمول کے انداز میں نہیں، براہِ کرم دیکھ لیں۔'}
                method = 'raw'
        if not a.get('title_ur') and a.get('paragraphs') and len(a['paragraphs'][0]) < 160:
            a['title_ur'] = a['paragraphs'].pop(0)
        a['source'] = name
        out.append((a, method))
    return out
