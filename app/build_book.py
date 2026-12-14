"""Build the public book (static website) from content/ into site/.

    python app/build_book.py            -> site/ (Urdu) and site/en/ (English edition)
    python app/build_book.py --drafts   -> also include drafts and unreviewed translations (local preview)
"""
import datetime, html, json, math, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import quran, script, store

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(store.ROOT, 'site')
COLOURS = ['em', 'la', 'ro', 'sa', 'te', 'pl', 'ol', 'ma']
E = html.escape
MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
             'October', 'November', 'December']
MONTHS_UR = ['جنوری', 'فروری', 'مارچ', 'اپریل', 'مئی', 'جون', 'جولائی', 'اگست', 'ستمبر', 'اکتوبر', 'نومبر', 'دسمبر']

# interface text of the two editions
L = {
    'ur': dict(lang='ur', dir='rtl', topic='موضوع', topics='موضوعات', by_date='تاریخ وار', contents='فہرست',
               toc_aria='اس موضوع کے مضامین', all_topics='← تمام موضوعات', prev='→ پچھلا مضمون', next='اگلا مضمون ←',
               to_toc_prev='→ فہرست', to_toc_next='فہرست ←', n_articles='مضامین', none='ابھی کوئی مضمون شائع نہیں ہوا۔',
               search='تلاش کریں… (مثلاً: درود، صبر، البقرہ ٢٠٨)', search_aria='تلاش', no_hits='کچھ نہیں ملا',
               draft='— مسودہ (ابھی شائع نہیں ہوا) —', hadith_label='قرآن و حدیث کی روشنی میں',
               by=('پیغام قرآن', 'آج کی خاص پوسٹ'), about='مصنف کے بارے میں', undated='بغیر تاریخ',
               theme='روشنی / اندھیرا', smaller='حروف چھوٹے کریں', bigger='حروف بڑے کریں',
               paper='صفحے کا پس منظر', papers=('سادہ', 'لکیریں', 'خانے'), misc='متفرق',
               source='قرآنی آیات کا متن: شاہ فہد قرآن کمپلیکس (انڈو پاک رسم الخط)',
               switch='English', switch_aria='Read in English', other='en',
               copy_art='مضمون اور لنک کاپی کریں', copied_art='✓ مضمون اور لنک کاپی ہو گئے', copy_link='لنک کاپی کریں', copied='✓ لنک کاپی ہو گیا',
               read_full='👇 پورا مضمون پڑھیں:', read_book='👇 پوری کتاب پڑھیں:'),
    'en': dict(lang='en', dir='ltr', topic='Topic', topics='Topics', by_date='By date', contents='Contents',
               toc_aria='Articles in this topic', all_topics='← All topics', prev='← Previous', next='Next →',
               to_toc_prev='← Contents', to_toc_next='Contents →', n_articles='articles', n_article='article',
               copy_art='Copy article and link', copied_art='✓ Article and link copied', copy_link='Copy link', copied='✓ Link copied',
               read_full='👇 Read the full article:', read_book='👇 Read the whole book:',
               none='No articles have been published in English yet.',
               search='Search… (e.g. patience, prayer, Al-Baqarah 208, 2:208)', search_aria='Search', no_hits='Nothing found',
               draft='— Draft translation (not published yet) —', hadith_label='In the light of the Quran and Hadith',
               by=('Paigam-e-Quran', "Today's special post"), about='About the author', undated='Undated',
               theme='Light / dark', smaller='Smaller text', bigger='Larger text',
               paper='Page background', papers=('Plain', 'Lines', 'Grid'), misc='Miscellaneous',
               source='Quran: Arabic text from the King Fahd Quran Complex (Indo-Pak script); '
                      'English meanings: Saheeh International.',
               switch='اردو', switch_aria='اردو میں پڑھیں', other='ur'),
}


def en_date(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return f'{MONTHS_EN[d.month - 1]} {d.day}, {d.year}'
    except (ValueError, TypeError):
        return ''


def ur(t):
    return E(t).replace('ﷺ', '<span class="saw">ﷺ</span>')


def num(n, lang):
    return quran.urdu_digits(n) if lang == 'ur' else str(n)


def verse_html(ref, inline=True, lang='ur'):
    try:
        txt = quran.verse_text(ref)
    except ValueError:
        return f'<mark title="invalid reference">{{{{{E(ref)}}}}}</mark>'
    if lang == 'en':
        lab = quran.label_en(ref)
        if not inline:
            return E(txt)
        return (f'<span class="ar q" dir="rtl" title="{E(lab)}">{E(txt)}</span> '
                f'<span class="qen">“{E(quran.verse_en(ref))}”</span> <small class="vref">({E(lab)})</small>')
    lab = quran.label(ref)
    if inline:
        return f'<span class="ar q" title="{E(lab)}">{E(txt)}</span> <small class="vref">({E(lab)})</small>'
    return E(txt)


def inline(text, lang='ur'):
    """Text with {{ref}} markers and verbatim Arabic runs."""
    out, pos = [], 0
    for m in quran.MARKER_RE.finditer(text):
        out.append(_plain(text[pos:m.start()], lang))
        out.append(verse_html(m.group(1).strip(), lang=lang))
        pos = m.end()
    out.append(_plain(text[pos:], lang))
    return ''.join(out)


def _plain(t, lang='ur'):
    dirattr = ' dir="rtl"' if lang == 'en' else ''
    return ''.join(f'<span class="ar"{dirattr}>{E(c)}</span>' if is_ar else ur(c) for is_ar, c in script.split_arabic(t))


def arabic_field(t):
    """A field that is either verbatim Arabic or a lone {{ref}} marker."""
    m = quran.MARKER_RE.fullmatch((t or '').strip())
    if m:
        try:
            return E(quran.verse_text(m.group(1).strip()))
        except ValueError:
            return E(t)
    return E(t or '')


def chunks(p, target=520):
    if quran.MARKER_RE.search(p):
        return [p]
    sents = re.findall(r'[^۔]+۔?', p)
    out, cur = [], ''
    for s in sents:
        if cur and len(cur) + len(s) > target:
            out.append(cur.strip())
            cur = ''
        cur += s
    if cur.strip():
        out.append(cur.strip())
    return out or [p]


def share_box(t, article=False):
    """Copy buttons only (nothing opens WhatsApp): the whole article + its link, or the link alone."""
    art = (f'<button class="pri" data-copy="art" data-done="{t["copied_art"]}">📋 <span>{t["copy_art"]}</span></button>'
           if article else '')
    return f'<div class="share">{art}<button class="cp" data-copy="link" data-done="{t["copied"]}">🔗 <span>{t["copy_link"]}</span></button></div>'


def excerpt(text, n=280):
    text = re.sub(r'\s+', ' ', quran.MARKER_RE.sub(' ', text or '')).strip()
    return text if len(text) <= n else text[:n].rsplit(' ', 1)[0] + '…'


def ref_terms(a):
    """Words that let a reader find the article by its verse: 'البقرہ 208', '2:208', 'Al-Baqarah'."""
    r = quran.parse_ref(a.get('ayah_ref') or '')
    if not r:
        return ''
    s = quran.data()['surahs'][r['surah'] - 1]
    return f"{quran.label(a['ayah_ref'])} سورہ {s['ur']} آیت {r['from']} {r['surah']}:{r['from']} {quran.label_en(a['ayah_ref'])} {s['en']}"


def plain_text(a):
    parts = [a.get('title_ur', ''), a.get('hadith', ''), a.get('ayah_label', ''), ref_terms(a)] + a.get('paragraphs', [])
    return quran.MARKER_RE.sub(' ', ' '.join(parts))


# --- svg rosette (from the first edition) ------------------------------------------------
def rosette(word='قرآن'):
    def star(r, rot=0):
        pts = []
        for k in range(16):
            ang = math.radians(rot + k * 22.5)
            rr = r if k % 2 == 0 else r * 0.7654
            pts.append(f'{200 + rr * math.sin(ang):.1f},{200 - rr * math.cos(ang):.1f}')
        return ' '.join(pts)
    pet = ''.join(f'<ellipse cx="200" cy="58" rx="16" ry="40" transform="rotate({k * 22.5} 200 200)" '
                  f'fill="var(--{COLOURS[k % 8]})" opacity=".9"/>' for k in range(16))
    return (f'<svg viewBox="0 0 400 400" aria-hidden="true"><circle cx="200" cy="200" r="196" fill="none" stroke="var(--gold)" '
            f'stroke-width="2" stroke-dasharray="2 6"/>{pet}<polygon points="{star(150)}" fill="var(--la)"/>'
            f'<polygon points="{star(150, 22.5)}" fill="var(--em)" opacity=".85"/>'
            f'<circle cx="200" cy="200" r="112" fill="var(--paper)" stroke="var(--gold)" stroke-width="3"/>'
            f'<polygon points="{star(100)}" fill="none" stroke="var(--ro)" stroke-width="3"/>'
            f'<polygon points="{star(100, 22.5)}" fill="none" stroke="var(--sa)" stroke-width="3"/>'
            f'<circle cx="200" cy="200" r="58" fill="var(--gold)" opacity=".18"/>'
            f'<text x="200" y="222" text-anchor="middle" class="svt">{word}</text></svg>')


HEAD = '''<!DOCTYPE html>
<html lang="{lang}" dir="{dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="alternate" hreflang="{other}" href="{alt}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Amiri:wght@400;700&family=Noto+Nastaliq+Urdu:wght@400;700&family=Lora:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<link rel="preload" href="{r}fonts/jameel-noori-nastaleeq.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}book.css">
<script>try{{var t=localStorage.getItem('pq-theme');if(t)document.documentElement.dataset.theme=t;var p=localStorage.getItem('pq-paper');if(p)document.documentElement.dataset.paper=p;var z=localStorage.getItem('pq-zoom');if(z)document.documentElement.style.setProperty('--z',z)}}catch(e){{}}</script>
</head>
<body data-papers="{papers}" data-paper-label="{paper}">
<header class="bar"><a class="bt" href="{home}">{book} <b>·</b> {author}</a>
<a class="lang" href="{alt}" hreflang="{other}" aria-label="{switch_aria}" lang="{other}">{switch}</a>
<button id="paper" aria-label="{paper}" title="{paper}">▢</button><button id="theme" aria-label="{theme}">◐</button><button id="dn" aria-label="{smaller}">A−</button><button id="up" aria-label="{bigger}">A+</button>{tocbtn}
<span class="prog" id="prog"></span></header>
'''

SCRIPT = '''<script>
{
const R=document.documentElement,B=document.body;
// A+ / A- enlarge the whole reading area (text, verses, headings, cards, lines) together
let z=parseFloat(getComputedStyle(R).getPropertyValue('--z'))||1;
const setZ=v=>{z=Math.round(Math.max(.8,Math.min(1.8,v))*10)/10;R.style.setProperty('--z',z);try{localStorage.setItem('pq-zoom',z)}catch(e){}};
document.getElementById('up').onclick=()=>setZ(z+.1);
document.getElementById('dn').onclick=()=>setZ(z-.1);
document.getElementById('theme').onclick=()=>{const dark=R.dataset.theme?R.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;R.dataset.theme=dark?'light':'dark';try{localStorage.setItem('pq-theme',R.dataset.theme)}catch(e){}};
const names=B.dataset.papers.split('|'),PAPERS=[['plain','▢',names[0]],['lines','☰',names[1]],['grid','▦',names[2]]],pb=document.getElementById('paper'),pl=B.dataset.paperLabel;
const setPaper=k=>{const p=PAPERS.find(x=>x[0]===k)||PAPERS[0];if(p[0]==='plain')delete R.dataset.paper;else R.dataset.paper=p[0];pb.textContent=p[1];pb.setAttribute('aria-label',pl+': '+p[2]);pb.title=pl+': '+p[2];try{localStorage.setItem('pq-paper',p[0])}catch(e){}};
setPaper(R.dataset.paper||'plain');
pb.onclick=()=>{const i=PAPERS.findIndex(x=>x[0]===(R.dataset.paper||'plain'));setPaper(PAPERS[(i+1)%3][0])};
const tb=document.getElementById('tocbtn');
if(tb){const setOpen=o=>{B.classList.toggle('open',o);tb.setAttribute('aria-expanded',o)};
tb.onclick=()=>setOpen(!B.classList.contains('open'));
document.getElementById('scrim').onclick=()=>setOpen(false);
document.addEventListener('keydown',e=>{if(e.key==='Escape')setOpen(false)});}
const url=()=>location.href.split('#')[0].replace(/index\\.html$/,'');
const artText=()=>{const a=document.getElementById('art').cloneNode(true);a.querySelectorAll('footer,.chm').forEach(x=>x.remove());const d=document.createElement('div');d.style.cssText='position:fixed;left:-9999px;white-space:pre-wrap';d.appendChild(a);document.body.appendChild(d);const t=d.innerText.replace(/\\n{3,}/g,'\\n\\n').trim();d.remove();return url()+'\\n\\n'+t+'\\n\\n👇 '+url()};
document.querySelectorAll('[data-copy]').forEach(b=>b.onclick=async()=>{const v=b.dataset.copy==='art'?artText():url();try{await navigator.clipboard.writeText(v);const s=b.querySelector('span'),o=s.textContent;s.textContent=b.dataset.done;setTimeout(()=>s.textContent=o,2500)}catch(e){prompt('',url())}});
const pg=document.getElementById('prog');
const onS=()=>{const h=R.scrollHeight-innerHeight;pg.style.setProperty('--p',h>0?scrollY/h:0)};
addEventListener('scroll',onS,{passive:true});onS();
}
</script>'''

INDEX_SCRIPT = '''<script>
{
const tabs=[...document.querySelectorAll('.tab')],panes={topics:document.getElementById('v-topics'),dates:document.getElementById('v-dates'),search:document.getElementById('v-search')};
const show=v=>{tabs.forEach(t=>t.setAttribute('aria-selected',t.dataset.v===v));Object.entries(panes).forEach(([k,p])=>p.hidden=k!==v)};
tabs.forEach(t=>t.onclick=()=>show(t.dataset.v));
const q=document.getElementById('q'),res=document.getElementById('v-search');let idx=null;
const norm=s=>s.normalize('NFC').replace(/[\\u064B-\\u065F\\u0670\\u06D6-\\u06ED\\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/[يى]/g,'ی').replace(/ك/g,'ک').replace(/[ةۃه]/g,'ہ').replace(/[٠-٩]/g,d=>d.charCodeAt(0)-1632).replace(/[۰-۹]/g,d=>d.charCodeAt(0)-1776).toLowerCase();
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
q.addEventListener('input',async()=>{
 const v=norm(q.value.trim());if(!v){show('topics');return}
 show('search');
 if(!idx){idx=await (await fetch('search.json')).json();idx.forEach(a=>a.n=norm(a.t+' '+a.x))}
 const words=v.split(/\\s+/);const hits=idx.filter(a=>words.every(w=>a.n.includes(w)));
 res.innerHTML=hits.length?'<div class="cards">'+hits.slice(0,200).map(a=>`<a class="card c-${a.c}" href="a/${a.id}.html"><b dir="rtl">${esc(a.ar)}</b>${a.v?`<em class="cref">${esc(a.v)}</em>`:''}<span>${esc(a.t)}</span><small><i>${esc(a.tp)}</i><span dir="ltr">${a.d}</span></small></a>`).join('')+'</div>':'<p class="empty">'+res.dataset.none+'</p>';
});
document.querySelectorAll('.chip[data-t]').forEach(c=>c.onclick=e=>{e.preventDefault();show('topics');document.getElementById('t-'+c.dataset.t).scrollIntoView({block:'start'})});
}
</script>'''


def copy_assets(out, bk):
    os.makedirs(os.path.join(out, 'fonts'), exist_ok=True)
    shutil.copy(os.path.join(HERE, 'book', 'fonts', 'jameel-noori-nastaleeq.woff2'), os.path.join(out, 'fonts'))
    with open(os.path.join(out, 'book.css'), 'w', encoding='utf-8') as f:
        for n in ('base.css', 'extra.css', 'en.css'):
            f.write(open(os.path.join(HERE, 'book', n), encoding='utf-8').read() + '\n')
    open(os.path.join(out, '.nojekyll'), 'w').close()
    shutil.copy(os.path.join(HERE, 'ui', 'favicon.svg'), out)
    photo = bk.get('author_photo') or ''
    if photo and os.path.exists(os.path.join(store.CONTENT, photo)):
        name = 'author' + os.path.splitext(photo)[1].lower()
        shutil.copy(os.path.join(store.CONTENT, photo), os.path.join(out, name))
        return name
    return ''


def build(include_drafts=False, out=SITE):
    bk = store.book()
    photo = copy_assets(out, bk)
    urdu, redirects = [], dict(bk.get('redirects') or {})
    for a in sorted(store.all_articles(), key=lambda x: x['id']):
        if not (a.get('status') == 'published' or include_drafts):
            continue
        d = store.find_duplicate(a, urdu)  # safety net: a second copy is left out of the book
        if d:
            redirects[a['id']] = d['id']
        else:
            urdu.append(a)
    english = []
    for a in urdu:
        e = store.get_en(a['id'])
        if e and e.get('paragraphs') and (e.get('status') == 'published' or include_drafts):
            english.append((a, e))
    en_ids = {a['id'] for a, _ in english}
    r1 = build_edition('ur', [(a, None) for a in urdu], bk, photo, out, en_ids)
    r2 = build_edition('en', english, bk, photo, os.path.join(out, 'en'), {a['id'] for a in urdu})
    for old, new in redirects.items():  # links already shared for a removed copy go to the kept one
        for sub_ in ('a', os.path.join('en', 'a')):
            if os.path.isdir(os.path.join(out, sub_)):
                with open(os.path.join(out, sub_, old + '.html'), 'w', encoding='utf-8') as f:
                    f.write(f'<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={new}.html">'
                            f'<link rel="canonical" href="{new}.html"><a href="{new}.html">{new}</a>')
    return {'articles': r1['articles'], 'english': r2['articles'], 'topics': r1['topics'], 'out': out}


def build_edition(lang, pairs, bk, photo, out, other_ids):
    t = L[lang]
    en = lang == 'en'
    r = '../' if en else ''           # from an edition's index to the site root
    alt_root = '../' if en else 'en/'  # from an edition's index to the other edition's index
    arts = [a for a, _ in pairs]
    trans = {a['id']: e for a, e in pairs if e}
    tl = store.topics()
    used = {x for a in arts for x in a.get('topics', [])}
    tlist = [dict(x) for x in tl if x['id'] in used]
    misc = {'id': 'misc', 'name': L['ur']['misc'], 'name_en': L['en']['misc'], 'about': ''}
    if any(not a.get('topics') or not set(a['topics']) & {x['id'] for x in tlist} for a in arts):
        tlist.append(misc)
    colour = {x['id']: COLOURS[i % len(COLOURS)] for i, x in enumerate(tl + [misc])}
    tname = {x['id']: (x.get('name_en') or x['name']) if en else x['name'] for x in tlist}
    tabout = {x['id']: (x.get('about_en', '') if en else x.get('about', '')) for x in tlist}
    known = set(tname)

    def topics_of(a):
        ts = [x for x in a.get('topics', []) if x in known and x != 'misc']
        return ts or ['misc']

    by_topic = {x['id']: [a for a in arts if x['id'] in topics_of(a)] for x in tlist}
    os.makedirs(os.path.join(out, 'a'), exist_ok=True)
    keep = {a['id'] + '.html' for a in arts}
    for f in os.listdir(os.path.join(out, 'a')):
        if f not in keep:
            os.remove(os.path.join(out, 'a', f))

    book = (bk.get('title_en') or 'Paigam-e-Quran') if en else bk['title']
    author = (bk.get('author_en') or 'Jamal Ahmed') if en else bk['author']
    subtitle = (bk.get('subtitle_en') or '') if en else bk.get('subtitle', '')
    bio_text = bk.get('author_bio_en', '') if en else bk.get('author_bio', '')

    def title_ar(a):
        return arabic_field(a.get('title_ar')) or (verse_html(a['ayah_ref'], False) if a.get('ayah_ref') else '')

    def title_of(a):
        return trans[a['id']].get('title', '') if en else a.get('title_ur', '')

    def ref_of(a):  # 'سورہ البقرہ آیت ٢٠٨' / 'Surah Al-Baqarah 2:208'
        if not a.get('ayah_ref'):
            return ''
        return quran.label_en(a['ayah_ref']) if en else (a.get('ayah_label') or quran.label(a['ayah_ref']))

    def card(a, tid=None):
        tid = tid or topics_of(a)[0]
        rf = ref_of(a)
        return (f'<a class="card c-{colour[tid]}" href="a/{a["id"]}.html"><b dir="rtl">{title_ar(a)}</b>'
                + (f'<em class="cref">{E(rf)}</em>' if rf else '') +
                f'<span>{ur(title_of(a))}</span><small><i>{E(tname[tid])}</i>'
                f'<span dir="ltr">{en_date(a.get("date"))}</span></small></a>')

    def head(title, desc, rr, home, alt, tocbtn=''):
        return HEAD.format(lang=t['lang'], dir=t['dir'], title=E(title), desc=E(desc), r=rr, home=home, alt=alt,
                           other=t['other'], switch=t['switch'], switch_aria=t['switch_aria'],
                           book=E(book), author=E(author), tocbtn=tocbtn, paper=t['paper'],
                           papers='|'.join(t['papers']), theme=t['theme'], smaller=t['smaller'], bigger=t['bigger'])

    # ---- article pages
    for a in arts:
        tid = topics_of(a)[0]
        c = colour[tid]
        sib = by_topic[tid]
        i = sib.index(a)
        e = trans.get(a['id'])
        toc = ''.join(
            f'<a class="ti c-{c}{" on" if s is a else ""}" href="{s["id"]}.html"{" aria-current=page" if s is a else ""}>'
            f'<span class="tn">{num(k + 1, lang)}</span><span class="tt"><b class="ar" dir="rtl">{title_ar(s)}</b>'
            f'<span>{ur(title_of(s))}</span><small dir="ltr">{en_date(s.get("date"))}</small></span></a>'
            for k, s in enumerate(sib))
        if a.get('ayah_text'):
            ayah = E(a['ayah_text'])
        else:
            ayah = verse_html(a['ayah_ref'], False) if a.get('ayah_ref') else ''
        if en:
            label = quran.label_en(a['ayah_ref']) if a.get('ayah_ref') else ''
            meaning = f'<p class="ayen">“{E(quran.verse_en(a["ayah_ref"]))}”</p>' if a.get('ayah_ref') else ''
            body_src, hadith_txt = e.get('paragraphs', []), e.get('hadith', '')
            body = ''.join(f'<p>{inline(p, "en")}</p>' for p in body_src)
            draft = '' if e.get('status') == 'published' else f'<p class="empty">{t["draft"]}</p>'
        else:
            label = a.get('ayah_label') or (quran.label(a['ayah_ref']) if a.get('ayah_ref') else '')
            meaning = ''
            body_src = []
            hadith_txt = a.get('hadith', '')
            body = ''.join(f'<p>{inline(ch)}</p>' for p in a.get('paragraphs', []) for ch in (chunks(p) if a.get('source') != 'as-written' else [p]))
            draft = '' if a.get('status') == 'published' else f'<p class="empty">{t["draft"]}</p>'
        prev = f'<a class="nv" href="{sib[i - 1]["id"]}.html">{t["prev"]}</a>' if i > 0 else f'<a class="nv" href="../index.html">{t["to_toc_prev"]}</a>'
        nxt = f'<a class="nv" href="{sib[i + 1]["id"]}.html">{t["next"]}</a>' if i + 1 < len(sib) else f'<a class="nv" href="../index.html">{t["to_toc_next"]}</a>'
        hl = t['hadith_label'] if en else (a.get('hadith_label') or t['hadith_label'])
        hadith = (f'<aside class="qh"><span class="ql">{E(hl)}</span><p>{inline(hadith_txt, lang)}</p></aside>'
                  if hadith_txt else '')
        ayah_html = (f'<figure class="ayah"><span class="ref">{E(label)}</span><blockquote class="ar" dir="rtl">{ayah}</blockquote>{meaning}</figure>'
                     if ayah else '')
        tchips = ' '.join(f'<a class="chip c-{colour[x]}" href="../index.html#t-{x}">{E(tname[x])}</a>' for x in topics_of(a))
        alt = (f'../../a/{a["id"]}.html' if en else f'../en/a/{a["id"]}.html') if a['id'] in other_ids else f'../{alt_root}index.html'
        page = head(f'{title_of(a)} — {book}', (' '.join(body_src) if en else plain_text(a))[:160],
                    '../' + r, '../index.html', alt,
                    f'<button id="tocbtn" aria-expanded="false" aria-controls="toc">{t["contents"]}</button>')
        av = f'<img src="../{r}{photo}" alt="" width="34" height="34">' if photo else ''
        first = (body_src[0] if body_src else '') if en else (a.get('paragraphs') or [''])[0]
        share = share_box(t, article=True)
        page += f'''<div class="scrim" id="scrim"></div>
<div class="wrap">
<nav class="toc c-{c}" id="toc" aria-label="{t["toc_aria"]}"><h3>{t["topic"]}</h3><a class="tth" href="../index.html#t-{tid}">{E(tname[tid])}</a>{toc}
<a class="cv" href="../index.html">{t["all_topics"]}</a></nav>
<main>{draft}
<article class="ch c-{c}" id="art">
<header class="chh"><div class="chm"><span class="bab">{E(tname[tid])}</span><time dir="ltr" datetime="{E(a.get("date", ""))}">{en_date(a.get("date"))}</time></div>
<h2><span class="ar big" dir="rtl">{title_ar(a)}</span><span class="tr">{ur(title_of(a))}</span></h2></header>
{hadith}
<div class="by"><span>{t["by"][0]}</span><i>۞</i><span>{t["by"][1]}</span><i>۞</i><span class="byau">{av}{E(author)}</span></div>
{ayah_html}
<div class="txt">{body}</div>
<footer class="chf"><span class="orn">۞ ۞ ۞</span>{share}<div class="chips" style="justify-content:center;margin-bottom:14px">{tchips}</div><nav class="pn">{prev}{nxt}</nav></footer>
</article>
</main></div>
{SCRIPT}
</body></html>'''
        with open(os.path.join(out, 'a', a['id'] + '.html'), 'w', encoding='utf-8') as f:
            f.write(page)

    # ---- index
    newest = sorted(arts, key=lambda a: a.get('date', ''), reverse=True)
    sections = ''.join(
        f'<section class="tsec c-{colour[x["id"]]}" id="t-{x["id"]}"><div class="tsh"><h2>{E(tname[x["id"]])}</h2>'
        f'<span>{num(len(by_topic[x["id"]]), lang)} {t.get("n_article", t["n_articles"]) if len(by_topic[x["id"]]) == 1 else t["n_articles"]}</span><p>{E(tabout[x["id"]])}</p></div>'
        f'<div class="cards">{"".join(card(a, x["id"]) for a in by_topic[x["id"]])}</div></section>'
        for x in tlist if by_topic[x['id']])
    months, cur = [], None
    for a in newest:
        key = (a.get('date') or '')[:7]
        if key != cur:
            if cur is not None:
                months.append('</div></div>')
            cur = key
            try:
                y, m = key.split('-')
                lab = f'{MONTHS_EN[int(m) - 1]} {y}' if en else f'{MONTHS_UR[int(m) - 1]} {quran.urdu_digits(int(y))}'
            except ValueError:
                lab = t['undated']
            months.append(f'<div class="month"><h3>{lab}</h3><div class="cards">')
        months.append(card(a))
    if cur is not None:
        months.append('</div></div>')
    chips = ''.join(f'<a class="chip c-{colour[x["id"]]}" href="#t-{x["id"]}" data-t="{x["id"]}">{E(tname[x["id"]])}</a>'
                    for x in tlist if by_topic[x['id']])
    years = sorted({(a.get('date') or '')[:4] for a in arts if a.get('date')})
    span = (num(int(years[0]), lang) + (' – ' + num(int(years[-1]), lang) if years[-1] != years[0] else '')) if years else ''
    count = f'{num(len(arts), lang)} {t.get("n_article", t["n_articles"]) if len(arts) == 1 else t["n_articles"]}'
    bio = ''.join(f'<p>{ur(x)}</p>' for x in re.split(r'\n\s*\n|\n', bio_text or '') if x.strip())
    img = f'<img src="{r}{photo}" alt="{E(author)}" width="200" height="200">' if photo else ''
    about = (f'<section class="about" id="about">{img}'
             f'<div><span class="ab">{t["about"]}</span><h2>{E(author)}</h2>'
             f'{bio or "<p>" + E(subtitle) + "</p>"}'
             f'<p class="abn">{count}{(" · " + span) if span else ""}</p></div></section>')
    page = head(f'{book} — {author}', subtitle, r, 'index.html', alt_root + 'index.html')
    aup = f'<a class="aup" href="#about"><img src="{r}{photo}" alt="{E(author)}" width="64" height="64"></a>' if photo else ''
    empty = f'<p class="empty">{t["none"]}</p>'
    page += f'''<div class="wrap" style="grid-template-columns:minmax(0,1fr);max-width:1180px">
<main>
<section class="cover">
<div><h1>{E(book)}</h1><p class="au">{aup}{E(author)}</p>
<p class="sub">{E(subtitle)} · {count}{(" · " + span) if span else ""}</p>
<div class="chips">{chips}</div>{share_box(t)}</div>
<div class="ros">{rosette()}</div>
</section>
<div class="views" role="tablist"><button class="tab" role="tab" data-v="topics" aria-selected="true">{t["topics"]}</button>
<button class="tab" role="tab" data-v="dates" aria-selected="false">{t["by_date"]}</button>
<input class="search" id="q" type="search" placeholder="{t["search"]}" aria-label="{t["search_aria"]}"></div>
<div id="v-topics">{sections or empty}</div>
<div id="v-dates" hidden>{"".join(months)}</div>
<div id="v-search" hidden data-none="{t["no_hits"]}"></div>
{about}
<p class="ftr">{E(book)} · {E(author)}<br>{t["source"]}</p>
</main></div>
{SCRIPT}
{INDEX_SCRIPT}
</body></html>'''
    with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    idx = []
    for a in newest:
        tid = topics_of(a)[0]
        x = ' '.join(trans[a['id']].get('paragraphs', []) + [trans[a['id']].get('hadith', ''), ref_terms(a)]) if en else plain_text(a)
        idx.append({'id': a['id'], 'd': en_date(a.get('date')), 't': title_of(a),
                    'ar': re.sub('<[^>]+>', '', html.unescape(title_ar(a))), 'c': colour[tid], 'tp': tname[tid], 'v': ref_of(a),
                    'x': quran.MARKER_RE.sub(' ', x)})
    with open(os.path.join(out, 'search.json'), 'w', encoding='utf-8') as f:
        json.dump(idx, f, ensure_ascii=False, separators=(',', ':'))
    return {'articles': len(arts), 'topics': len(tlist)}


if __name__ == '__main__':
    res = build(include_drafts='--drafts' in sys.argv)
    print(f"Built {res['articles']} articles ({res['english']} in English) in {res['topics']} topics -> {res['out']}")
