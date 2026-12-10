"""Read the text of one article file, as exactly as the format allows.

.txt .md   decoded as written (UTF-8, UTF-16 or Windows Arabic)
.docx      Word: paragraphs from the document itself
.odt       LibreOffice / Google Docs export
.rtf       WordPad / rich text
.pdf       text layer read with the small pypdf library (installed on first use);
           a PDF may store Urdu in display shapes or odd order, so the text is
           shown for checking before anything is done with it
.doc       old Word format: cannot be read; save it as .docx first
"""
import io, re, subprocess, sys, unicodedata, zipfile
from xml.etree import ElementTree as ET

from . import legacy

TEXT_EXT = ('.txt', '.md', '.text')
ACCEPT = '.txt,.md,.text,.docx,.odt,.rtf,.pdf,.doc'


class FileError(Exception):
    pass


def read_any(name, raw):
    """-> (text, warning or '')"""
    n = name.lower()
    if n.endswith('.doc') and raw[:2] == b'PK':
        n += 'x'                       # a .docx that was renamed .doc
    if n.endswith('.docx'):
        return tidy(legacy.docx_text(raw)), ''
    if n.endswith('.odt'):
        return tidy(odt_text(raw)), ''
    if n.endswith('.rtf') or raw[:5] == b'{\\rtf':
        return tidy(rtf_text(raw)), ''
    if n.endswith('.pdf'):
        t = tidy(pdf_text(raw))
        if re.search(r'[\u0600-\u06ff]', t):
            return t, ('PDF میں اردو اکثر الٹی ترتیب یا ٹوٹے حروف میں محفوظ ہوتی ہے، اس لیے یہ متن غلط ہو سکتا ہے۔ '
                       'براہِ کرم غور سے دیکھیں، اور اگر الفاظ الٹے ہوں تو اصل Word (.docx) فائل چنیں۔ '
                       '(Urdu inside a PDF is often stored in display order: check carefully, or use the Word file.)')
        return t, 'PDF سے لیا گیا متن ایک نظر دیکھ لیں۔ (Please check text taken from a PDF.)'
    if n.endswith('.doc'):
        raise FileError('پرانی .doc فائل پڑھی نہیں جا سکتی۔ اسے Word میں کھول کر File → Save As → «Word Document (.docx)» کے طور پر محفوظ کریں، پھر وہ فائل چنیں۔ '
                        '(Old .doc files cannot be read: save it as .docx in Word first.)')
    if n.endswith(TEXT_EXT) or '.' not in n:
        return tidy(legacy.read_bytes(name, raw)), ''
    raise FileError('یہ فائل پڑھی نہیں جا سکتی۔ .txt، .docx، .pdf، .rtf یا .odt فائل چنیں۔ (Unsupported file type)')


def tidy(t):
    """Only line endings and outer blank space change, never the words."""
    t = (t or '').replace('\r\n', '\n').replace('\r', '\n').replace('\u000b', '\n').replace('\f', '\n')
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip('\n ')


# --- OpenDocument --------------------------------------------------------------------
def odt_text(raw):
    T = '{urn:oasis:names:tc:opendocument:xmlns:text:1.0}'
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        root = ET.fromstring(z.read('content.xml'))

    def walk(el):
        out = [el.text or '']
        for ch in el:
            if ch.tag == T + 's':
                out.append(' ' * int(ch.get(T + 'c', '1')))
            elif ch.tag == T + 'tab':
                out.append('\t')
            elif ch.tag == T + 'line-break':
                out.append('\n')
            else:
                out.append(walk(ch))
            out.append(ch.tail or '')
        return ''.join(out)
    return '\n'.join(walk(p) for p in root.iter() if p.tag in (T + 'p', T + 'h'))


# --- RTF ---------------------------------------------------------------------------------
_SKIP = {'fonttbl', 'colortbl', 'stylesheet', 'info', 'pict', 'header', 'footer', 'headerl', 'headerr',
         'footerl', 'footerr', 'listtable', 'listoverridetable', 'rsidtbl', 'generator', 'themedata',
         'colorschememapping', 'latentstyles', 'datastore', 'xmlnstbl', 'mmathPr', 'object', 'fldinst'}


_CTRL = re.compile(r"\\([a-zA-Z]+)(-?\d+)? ?|\\'([0-9a-fA-F]{2})|\\(.)", re.S)


def rtf_text(raw):
    s = raw.decode('latin-1')
    m = re.search(r'\\ansicpg(\d+)', s)
    cp = 'cp' + (m.group(1) if m else '1252')
    out, stack, skip, uc, pending = [], [], False, 1, bytearray()
    ignore_next = 0

    def flush():
        if pending:
            try:
                out.append(pending.decode(cp))
            except (UnicodeDecodeError, LookupError):
                out.append(pending.decode('cp1252', 'replace'))
            pending.clear()
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == '{':
            flush(); stack.append((skip, uc)); i += 1
            if s.startswith('\\*', i):
                skip = True
            continue
        if c == '}':
            flush()
            skip, uc = stack.pop() if stack else (False, 1)
            i += 1
            continue
        if c == '\\':
            m = _CTRL.match(s, i)
            i = m.end()
            if m.group(3):                                     # \'hh byte in the code page
                if ignore_next:
                    ignore_next -= 1
                elif not skip:
                    pending.append(int(m.group(3), 16))
                continue
            flush()
            if m.group(4):                                     # \\ \{ \} \~ ...
                ch = m.group(4)
                if not skip:
                    out.append({'~': '\u00a0', '-': '', '_': '-', '\n': '\n', '\r': '\n'}.get(ch, ch))
                continue
            word, arg = m.group(1), m.group(2)
            if word in _SKIP:
                skip = True
            elif word == 'uc':
                uc = int(arg or 1)
            elif word == 'u' and not skip:
                v = int(arg)
                out.append(chr(v + 65536 if v < 0 else v))
                ignore_next = uc
            elif not skip:
                if word in ('par', 'line', 'sect', 'page'):
                    out.append('\n')
                elif word == 'tab':
                    out.append('\t')
            continue
        if c in '\r\n':
            i += 1
            continue
        if ignore_next:
            ignore_next -= 1
        elif not skip:
            flush()
            out.append(c)
        i += 1
    flush()
    return ''.join(out)


# --- PDF ---------------------------------------------------------------------------------
def _pypdf():
    try:
        import pypdf
        return pypdf
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', 'pypdf'],
                       capture_output=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        try:
            import pypdf
            return pypdf
        except ImportError:
            raise FileError('PDF پڑھنے کی لائبریری انسٹال نہیں ہو سکی (انٹرنیٹ چیک کریں)۔ (Could not install pypdf)')


def _base_letters(t):
    """PDFs often store Arabic-script letters as display shapes (U+FB50-U+FEFF);
    turn those back into normal letters. The honorific ligatures (U+FDF0-U+FDFF, e.g. ﷺ) stay."""
    def fix(ch):
        o = ord(ch)
        if (0xFB50 <= o <= 0xFDEF) or (0xFE70 <= o <= 0xFEFC):
            return unicodedata.normalize('NFKC', ch)
        return ch
    return ''.join(fix(c) for c in t)


def pdf_text(raw):
    pypdf = _pypdf()
    try:
        r = pypdf.PdfReader(io.BytesIO(raw))
        pages = [(p.extract_text() or '') for p in r.pages]
    except Exception as ex:  # noqa: BLE001
        raise FileError(f'PDF پڑھی نہیں جا سکی۔ ({ex})')
    t = '\n\n'.join(x.strip() for x in pages if x.strip())
    if not t.strip():
        raise FileError('اس PDF میں لکھا ہوا متن نہیں، صرف تصویر ہے (شاید اسکین)۔ اصل Word فائل چنیں۔ (No text layer: scanned PDF?)')
    return _base_letters(t)
