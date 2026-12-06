"""Claude prompts: dictation -> article, and topic suggestions."""
import datetime, re

from . import claude, quran

COMPOSE_SYSTEM = """You are the writing assistant of Jamal Ahmed, an elderly Urdu author who writes a daily Quran reflection series called "پیغام قرآن : آج کی خاص پوسٹ".
He dictates by voice in a mix of Urdu, Arabic and English. Speech recognition makes mistakes, and Arabic recitation often comes out as garbled Urdu-script words.
Your job: turn his dictation into his usual article, in his own words and voice.

Rules:
- Keep his meaning, his sentences and his style. Fix only speech-recognition errors, spelling, punctuation (use ۔ and ،) and paragraph breaks. Do not add ideas, stories, hadith or explanations he did not say. Do not shorten.
- Write in Urdu script. English words he used may stay as he would write them in Urdu.
- NEVER type the Arabic text of a Quran verse yourself. Wherever he recites or quotes a verse, put a marker instead:
  {{S:A}} for a whole verse, {{S:A-B}} for several verses, {{S:A/W1-W2}} for words W1..W2 of verse S:A (word numbers count the Arabic words of that verse).
  The app replaces markers with the exact text of the Quran. Identify verses carefully from what he recited and the surah/ayah he mentioned.
- Non-Quran Arabic (a dua or hadith in Arabic) may be written in Arabic with harakat; mention it in "notes" so he can check it.
- Use ﷺ after the Prophet's name where he says "sallallahu alaihi wasallam".
Answer with JSON only."""

COMPOSE_PROMPT = """Today is {today}. Turn this dictation into a "پیغام قرآن" article.

Return JSON:
{{
 "title_ref": "marker for the short Arabic phrase that heads the article, normally the first few words of the main verse, e.g. 33:56/1-5",
 "title_ur": "one-line Urdu heading: his translation of that phrase or the main verse",
 "hadith_label": "قرآن و حدیث کی روشنی میں  (only if he quoted a hadith or saying for the opening box, else \\"\\")",
 "hadith": "that hadith/saying in Urdu, as he said it, else \\"\\"",
 "ayah_ref": "the main verse of the day, e.g. 33:56 or 2:255-256",
 "ayah_label": "how he named it, in Urdu, e.g. سورہ الاحزاب آیت ٥٦",
 "paragraphs": ["his article in Urdu paragraphs; the first paragraph usually starts with his translation of the main verse; other verses as {{{{S:A}}}} markers"],
 "verses_heard": {{"S:A": "the words of each verse marker exactly as the speech recognition wrote them"}},
 "notes": "short Urdu note listing anything you were unsure about, else \\"\\""
}}

DICTATION:
<<<
{text}
>>>"""


def compose(transcript, date=None):
    today = date or datetime.date.today().isoformat()
    j = claude.ask_json(COMPOSE_PROMPT.format(text=transcript.strip(), today=today), system=COMPOSE_SYSTEM)
    a = {
        'date': today,
        'title_ar': '',
        'title_ur': (j.get('title_ur') or '').strip(),
        'hadith_label': (j.get('hadith_label') or '').strip(),
        'hadith': (j.get('hadith') or '').strip(),
        'ayah_ref': '', 'ayah_label': '', 'ayah_text': '',
        'paragraphs': [p.strip() for p in j.get('paragraphs', []) if p and p.strip()],
        'topics': [], 'status': 'draft', 'source': 'dictation',
    }
    tr = (j.get('title_ref') or '').strip().strip('{} ')
    if quran.parse_ref(tr):
        a['title_ar'] = '{{' + tr + '}}'
    ref = (j.get('ayah_ref') or '').strip().strip('{} ')
    if quran.parse_ref(ref):
        a['ayah_ref'] = quran.ref_key(quran.parse_ref(ref))
        a['ayah_label'] = (j.get('ayah_label') or '').strip() or quran.label(ref)
    return a, verse_report(a, j.get('verses_heard') or {}), (j.get('notes') or '').strip()


def verse_report(a, heard=None):
    """For every verse marker: exact text, label, and how well it matches what was heard."""
    heard = heard or {}
    refs = []
    if a.get('ayah_ref'):
        refs.append(a['ayah_ref'])
    for f in [a.get('title_ar', '')] + a.get('paragraphs', []):
        refs += quran.markers(f)
    out, seen = [], set()
    for r in refs:
        if r in seen:
            continue
        seen.add(r)
        p = quran.parse_ref(r)
        item = {'ref': r, 'ok': bool(p)}
        if p:
            item['text'] = quran.verse_text(p)
            item['label'] = quran.label(p)
            h = heard.get(r) or heard.get(r.split('/')[0]) or ''
            if h:
                item['heard'] = h
                item['score'] = round(quran.check(r.split('/')[0], h), 2)
                if item['score'] < 0.6:
                    item['alternatives'] = quran.find(h, top=3)
        out.append(item)
    return out


TOPIC_SYSTEM = """You organise the articles of an Urdu Quran-reflection book (پیغام قرآن by Jamal Ahmed) into topics, like the chapters of a book.
Answer with JSON only."""

TOPIC_PROMPT = """Here are the articles (id | Urdu title | main verse | first words).
{existing}
Propose {n_hint} topics that a reader would look for (for example: توحید، نماز، دعا، درود و سلام، صبر و استقامت، اخلاق، آخرت، شیطان سے حفاظت). Each topic gets a short Urdu name and a short ascii id.
Assign every article to 1 topic (2 only if it truly belongs to both).

Return JSON:
{{
 "topics": [{{"id": "durood", "name": "درود و سلام", "about": "one short Urdu line"}}],
 "assign": {{"<article id>": ["durood"]}}
}}

ARTICLES:
{items}"""


def suggest_topics(articles, existing=None):
    lines = []
    for a in articles:
        first = re.sub(r'\{\{[^}]*\}\}', '', ' '.join(a.get('paragraphs', [])))[:220]
        lines.append(f"{a['id']} | {a.get('title_ur', '')} | {a.get('ayah_label', '')} | {first}")
    ex = ''
    if existing:
        ex = 'Topics already chosen by the author (keep them, add new ones only if needed): ' + \
             ', '.join(f"{t['id']}={t['name']}" for t in existing)
    n = max(4, min(30, len(articles) // 12 + 4))
    j = claude.ask_json(TOPIC_PROMPT.format(items='\n'.join(lines), existing=ex,
                                            n_hint=f'about {n}' if len(articles) > 20 else '3 to 8'),
                        system=TOPIC_SYSTEM)
    topics = [t for t in j.get('topics', []) if t.get('id') and t.get('name')]
    ids = {t['id'] for t in topics} | {t['id'] for t in (existing or [])}
    assign = {k: [x for x in v if x in ids] for k, v in (j.get('assign') or {}).items()}
    return topics, assign
