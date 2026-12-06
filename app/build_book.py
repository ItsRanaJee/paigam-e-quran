"""Build the public book (static website) from content/ into site/.

    python app/build_book.py            -> site/
    python app/build_book.py --drafts   -> also include drafts (local preview)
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
MISC = {'id': 'misc', 'name': 'متفرق', 'about': ''}


def en_date(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return f'{MONTHS_EN[d.month - 1]} {d.day}, {d.year}'
    except (ValueError, TypeError):
        return ''


def ur(t):
    return E(t).replace('ﷺ', '<span class="saw">ﷺ</span>')


def verse_html(ref, inline=True):
    try:
        txt = quran.verse_text(ref)
    except ValueError:
        return f'<mark title="غلط حوالہ">{{{{{E(ref)}}}}}</mark>'
    lab = quran.label(ref)
    if inline:
        return f'<span class="ar q" title="{E(lab)}">{E(txt)}</span> <small class="vref">({E(lab)})</small>'
    return E(txt)


def inline(text):
    """Urdu text with {{ref}} markers and verbatim Arabic runs."""
    out, pos = [], 0
    for m in quran.MARKER_RE.finditer(text):
        out.append(_plain(text[pos:m.start()]))
        out.append(verse_html(m.group(1).strip()))
        pos = m.end()
    out.append(_plain(text[pos:]))
    return ''.join(out)


def _plain(t):
    return ''.join(f'<span class="ar">{E(c)}</span>' if is_ar else ur(c) for is_ar, c in script.split_arabic(t))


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


def plain_text(a):
    parts = [a.get('title_ur', ''), a.get('hadith', ''), a.get('ayah_label', '')] + a.get('paragraphs', [])
    return quran.MARKER_RE.sub(' ', ' '.join(parts))


# --- svg rosette (from the first edition) ------------------------------------------------
def rosette():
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
            f'<text x="200" y="222" text-anchor="middle" class="svt">قرآن</text></svg>')


HEAD = '''<!DOCTYPE html>
<html lang="ur" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Amiri:wght@400;700&family=Noto+Nastaliq+Urdu:wght@400;700&display=swap" rel="stylesheet">
<link rel="preload" href="{r}fonts/jameel-noori-nastaleeq.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}book.css">
<script>try{{var t=localStorage.getItem('pq-theme');if(t)document.documentElement.dataset.theme=t;var p=localStorage.getItem('pq-paper');if(p)document.documentElement.dataset.paper=p;var z=localStorage.getItem('pq-zoom');if(z)document.documentElement.style.setProperty('--z',z)}}catch(e){{}}</script>
</head>
<body>
<header class="bar"><a class="bt" href="{r}index.html">{book} <b>·</b> {author}</a>
<button id="paper" aria-label="صفحے کا پس منظر: سادہ" title="صفحے کا پس منظر">▢</button><button id="theme" aria-label="روشنی / اندھیرا">◐</button><button id="dn" aria-label="حروف چھوٹے کریں">A−</button><button id="up" aria-label="حروف بڑے کریں">A+</button>{tocbtn}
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
const PAPERS=[['plain','▢','سادہ'],['lines','☰','لکیریں'],['grid','▦','خانے']],pb=document.getElementById('paper');
const setPaper=k=>{const p=PAPERS.find(x=>x[0]===k)||PAPERS[0];if(p[0]==='plain')delete R.dataset.paper;else R.dataset.paper=p[0];pb.textContent=p[1];pb.setAttribute('aria-label','صفحے کا پس منظر: '+p[2]);pb.title='صفحے کا پس منظر: '+p[2];try{localStorage.setItem('pq-paper',p[0])}catch(e){}};
setPaper(R.dataset.paper||'plain');
pb.onclick=()=>{const i=PAPERS.findIndex(x=>x[0]===(R.dataset.paper||'plain'));setPaper(PAPERS[(i+1)%3][0])};
const tb=document.getElementById('tocbtn');
if(tb){const setOpen=o=>{B.classList.toggle('open',o);tb.setAttribute('aria-expanded',o)};
tb.onclick=()=>setOpen(!B.classList.contains('open'));
document.getElementById('scrim').onclick=()=>setOpen(false);
document.addEventListener('keydown',e=>{if(e.key==='Escape')setOpen(false)});}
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
const norm=s=>s.normalize('NFC').replace(/[\\u064B-\\u065F\\u0670\\u06D6-\\u06ED\\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/[يى]/g,'ی').replace(/ك/g,'ک').replace(/[ةۃه]/g,'ہ').toLowerCase();
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
q.addEventListener('input',async()=>{
 const v=norm(q.value.trim());if(!v){show('topics');return}
 show('search');
 if(!idx){idx=await (await fetch('search.json')).json();idx.forEach(a=>a.n=norm(a.t+' '+a.x))}
 const words=v.split(/\\s+/);const hits=idx.filter(a=>words.every(w=>a.n.includes(w)));
 res.innerHTML=hits.length?'<div class="cards">'+hits.slice(0,200).map(a=>`<a class="card c-${a.c}" href="a/${a.id}.html"><b>${esc(a.ar)}</b><span>${esc(a.t)}</span><small><i>${esc(a.tp)}</i><span dir="ltr">${a.d}</span></small></a>`).join('')+'</div>':'<p class="empty">کچھ نہیں ملا</p>';
});
document.querySelectorAll('.chip[data-t]').forEach(c=>c.onclick=e=>{e.preventDefault();show('topics');document.getElementById('t-'+c.dataset.t).scrollIntoView({block:'start'})});
}
</script>'''


def build(include_drafts=False, out=SITE):
    bk = store.book()
    arts = [a for a in store.all_articles() if a.get('status') == 'published' or include_drafts]
    tlist = [t for t in store.topics()]
    used = {t for a in arts for t in a.get('topics', [])}
    tlist = [t for t in tlist if t['id'] in used]
    if any(not a.get('topics') or not set(a['topics']) & {t['id'] for t in tlist} for a in arts):
        tlist.append(MISC)
    colour = {t['id']: COLOURS[i % len(COLOURS)] for i, t in enumerate(tlist)}
    tname = {t['id']: t['name'] for t in tlist}
    known = set(tname)

    def topics_of(a):
        ts = [t for t in a.get('topics', []) if t in known and t != 'misc']
        return ts or ['misc']

    by_topic = {t['id']: [a for a in arts if t['id'] in topics_of(a)] for t in tlist}
    os.makedirs(os.path.join(out, 'a'), exist_ok=True)
    os.makedirs(os.path.join(out, 'fonts'), exist_ok=True)
    keep = {a['id'] + '.html' for a in arts}
    for f in os.listdir(os.path.join(out, 'a')):
        if f not in keep:
            os.remove(os.path.join(out, 'a', f))
    shutil.copy(os.path.join(HERE, 'book', 'fonts', 'jameel-noori-nastaleeq.woff2'), os.path.join(out, 'fonts'))
    with open(os.path.join(out, 'book.css'), 'w', encoding='utf-8') as f:
        for n in ('base.css', 'extra.css'):
            f.write(open(os.path.join(HERE, 'book', n), encoding='utf-8').read() + '\n')
    open(os.path.join(out, '.nojekyll'), 'w').close()
    photo = bk.get('author_photo') or ''
    if photo and os.path.exists(os.path.join(store.CONTENT, photo)):
        shutil.copy(os.path.join(store.CONTENT, photo), os.path.join(out, 'author' + os.path.splitext(photo)[1].lower()))
        photo = 'author' + os.path.splitext(photo)[1].lower()
    else:
        photo = ''

    def title_ar(a):
        return arabic_field(a.get('title_ar')) or (verse_html(a['ayah_ref'], False) if a.get('ayah_ref') else '')

    def card(a, t=None):
        t = t or topics_of(a)[0]
        return (f'<a class="card c-{colour[t]}" href="a/{a["id"]}.html"><b>{title_ar(a)}</b>'
                f'<span>{ur(a.get("title_ur", ""))}</span><small><i>{E(tname[t])}</i>'
                f'<span dir="ltr">{en_date(a.get("date"))}</span></small></a>')

    # ---- article pages
    for a in arts:
        t = topics_of(a)[0]
        c = colour[t]
        sib = by_topic[t]
        i = sib.index(a)
        toc = ''.join(
            f'<a class="ti c-{c}{" on" if s is a else ""}" href="{s["id"]}.html"{" aria-current=page" if s is a else ""}>'
            f'<span class="tn">{quran.urdu_digits(k + 1)}</span><span class="tt"><b class="ar">{title_ar(s)}</b>'
            f'<span>{ur(s.get("title_ur", ""))}</span><small dir="ltr">{en_date(s.get("date"))}</small></span></a>'
            for k, s in enumerate(sib))
        ayah = a.get('ayah_text') or (verse_html(a['ayah_ref'], False) if a.get('ayah_ref') else '')
        if a.get('ayah_text'):
            ayah = E(ayah)
        label = a.get('ayah_label') or (quran.label(a['ayah_ref']) if a.get('ayah_ref') else '')
        body = ''.join(f'<p>{inline(ch)}</p>' for p in a.get('paragraphs', []) for ch in chunks(p))
        prev = f'<a class="nv" href="{sib[i - 1]["id"]}.html">→ پچھلا مضمون</a>' if i > 0 else '<a class="nv" href="../index.html">→ فہرست</a>'
        nxt = f'<a class="nv" href="{sib[i + 1]["id"]}.html">اگلا مضمون ←</a>' if i + 1 < len(sib) else '<a class="nv" href="../index.html">فہرست ←</a>'
        hadith = (f'<aside class="qh"><span class="ql">{E(a.get("hadith_label") or "قرآن و حدیث کی روشنی میں")}</span>'
                  f'<p>{inline(a["hadith"])}</p></aside>') if a.get('hadith') else ''
        ayah_html = (f'<figure class="ayah"><span class="ref">{E(label)}</span><blockquote class="ar">{ayah}</blockquote></figure>'
                     if ayah else '')
        tchips = ' '.join(f'<a class="chip c-{colour[x]}" href="../index.html#t-{x}">{E(tname[x])}</a>' for x in topics_of(a))
        draft = '' if a.get('status') == 'published' else '<p class="empty">— مسودہ (ابھی شائع نہیں ہوا) —</p>'
        page = HEAD.format(title=E(f'{a.get("title_ur", "")} — {bk["title"]}'), desc=E(plain_text(a)[:160]), r='../',
                           book=E(bk['title']), author=E(bk['author']),
                           tocbtn='<button id="tocbtn" aria-expanded="false" aria-controls="toc">فہرست</button>')
        page += f'''<div class="scrim" id="scrim"></div>
<div class="wrap">
<nav class="toc c-{c}" id="toc" aria-label="اس موضوع کے مضامین"><h3>موضوع</h3><a class="tth" href="../index.html#t-{t}">{E(tname[t])}</a>{toc}
<a class="cv" href="../index.html">← تمام موضوعات</a></nav>
<main>{draft}
<article class="ch c-{c}" id="art">
<header class="chh"><div class="chm"><span class="bab">{E(tname[t])}</span><time dir="ltr" datetime="{E(a.get("date", ""))}">{en_date(a.get("date"))}</time></div>
<h2><span class="ar big">{title_ar(a)}</span><span class="tr">{ur(a.get("title_ur", ""))}</span></h2></header>
{hadith}
<div class="by"><span>پیغام قرآن</span><i>۞</i><span>آج کی خاص پوسٹ</span><i>۞</i><span class="byau">{f'<img src="../{photo}" alt="" width="34" height="34">' if photo else ''}{E(bk["author"])}</span></div>
{ayah_html}
<div class="txt">{body}</div>
<footer class="chf"><span class="orn">۞ ۞ ۞</span><div class="chips" style="justify-content:center;margin-bottom:14px">{tchips}</div><nav class="pn">{prev}{nxt}</nav></footer>
</article>
</main></div>
{SCRIPT}
</body></html>'''
        with open(os.path.join(out, 'a', a['id'] + '.html'), 'w', encoding='utf-8') as f:
            f.write(page)

    # ---- index
    newest = sorted(arts, key=lambda a: a.get('date', ''), reverse=True)
    sections = ''.join(
        f'<section class="tsec c-{colour[t["id"]]}" id="t-{t["id"]}"><div class="tsh"><h2>{E(t["name"])}</h2>'
        f'<span>{quran.urdu_digits(len(by_topic[t["id"]]))} مضامین</span><p>{E(t.get("about", ""))}</p></div>'
        f'<div class="cards">{"".join(card(a, t["id"]) for a in by_topic[t["id"]])}</div></section>'
        for t in tlist if by_topic[t['id']])
    months, cur = [], None
    for a in newest:
        key = (a.get('date') or '')[:7]
        if key != cur:
            if cur is not None:
                months.append('</div></div>')
            cur = key
            try:
                y, m = key.split('-')
                lab = f'{MONTHS_UR[int(m) - 1]} {quran.urdu_digits(int(y))}'
            except ValueError:
                lab = 'بغیر تاریخ'
            months.append(f'<div class="month"><h3>{lab}</h3><div class="cards">')
        months.append(card(a))
    if cur is not None:
        months.append('</div></div>')
    chips = ''.join(f'<a class="chip c-{colour[t["id"]]}" href="#t-{t["id"]}" data-t="{t["id"]}">{E(t["name"])}</a>'
                    for t in tlist if by_topic[t['id']])
    years = sorted({(a.get('date') or '')[:4] for a in arts if a.get('date')})
    span = (quran.urdu_digits(int(years[0])) + (' – ' + quran.urdu_digits(int(years[-1])) if years[-1] != years[0] else '')) if years else ''
    bio = ''.join(f'<p>{ur(x)}</p>' for x in re.split(r'\n\s*\n|\n', bk.get('author_bio') or '') if x.strip())
    about = (f'<section class="about" id="about">{f"<img src=\"{photo}\" alt=\"{E(bk["author"])}\" width=\"200\" height=\"200\">" if photo else ""}'
             f'<div><span class="ab">مصنف کے بارے میں</span><h2>{E(bk["author"])}</h2>'
             f'{bio or "<p>" + E(bk.get("subtitle", "")) + "</p>"}'
             f'<p class="abn">{quran.urdu_digits(len(arts))} مضامین{(" · " + span) if span else ""}</p></div></section>')
    page = HEAD.format(title=E(bk['title'] + ' — ' + bk['author']), desc=E(bk.get('subtitle', '')), r='',
                       book=E(bk['title']), author=E(bk['author']), tocbtn='')
    page += f'''<div class="wrap" style="grid-template-columns:minmax(0,1fr);max-width:1180px">
<main>
<section class="cover">
<div><h1>{E(bk["title"])}</h1><p class="au">{f'<a class="aup" href="#about"><img src="{photo}" alt="{E(bk["author"])}" width="64" height="64"></a>' if photo else ''}{E(bk["author"])}</p>
<p class="sub">{E(bk.get("subtitle", ""))} · {quran.urdu_digits(len(arts))} مضامین{(" · " + span) if span else ""}</p>
<div class="chips">{chips}</div></div>
<div class="ros">{rosette()}</div>
</section>
<div class="views" role="tablist"><button class="tab" role="tab" data-v="topics" aria-selected="true">موضوعات</button>
<button class="tab" role="tab" data-v="dates" aria-selected="false">تاریخ وار</button>
<input class="search" id="q" type="search" placeholder="تلاش کریں… (مثلاً: درود، صبر، سورہ البقرہ)" aria-label="تلاش"></div>
<div id="v-topics">{sections or '<p class="empty">ابھی کوئی مضمون شائع نہیں ہوا۔</p>'}</div>
<div id="v-dates" hidden>{"".join(months)}</div>
<div id="v-search" hidden></div>
{about}
<p class="ftr">{E(bk["title"])} · {E(bk["author"])}<br>قرآنی آیات کا متن: شاہ فہد قرآن کمپلیکس (انڈو پاک رسم الخط)</p>
</main></div>
{SCRIPT}
{INDEX_SCRIPT}
</body></html>'''
    with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page)
    idx = [{'id': a['id'], 'd': en_date(a.get('date')), 't': a.get('title_ur', ''),
            'ar': re.sub('<[^>]+>', '', html.unescape(title_ar(a))), 'c': colour[topics_of(a)[0]],
            'tp': tname[topics_of(a)[0]], 'x': plain_text(a)} for a in newest]
    with open(os.path.join(out, 'search.json'), 'w', encoding='utf-8') as f:
        json.dump(idx, f, ensure_ascii=False, separators=(',', ':'))
    return {'articles': len(arts), 'topics': len(tlist), 'out': out}


if __name__ == '__main__':
    r = build(include_drafts='--drafts' in sys.argv)
    print(f"Built {r['articles']} articles in {r['topics']} topics -> {r['out']}")
