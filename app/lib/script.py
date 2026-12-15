"""Telling Arabic (Quran / dua) apart from Urdu inside mixed text.

Urdu has letters Arabic never uses (ہ ی ک ے ٹ ...), while quoted Arabic carries
harakat. A run of words with harakat and no Urdu-only letters is Arabic.
"""
import re

URDU = set('ہیکھےٹڈڑںگچپژۃۂۓ')
MK = re.compile('[ً-ْٰ]')
ARONLY = set('كيىهة')


def core(w):
    return re.sub(r'[^؀-ۿ]', '', w)


def is_ar(w):
    c = core(w)
    if not c or c == 'ﷺ':
        return False
    urdu = [ch for ch in c if ch in URDU]
    # Indo-Pak Quran print writes ھ (as in فِيْھَا); with full harakat such a word is still Arabic
    if urdu and not (set(urdu) <= {'ھ'} and nmarks(c) >= 2):
        return False
    if re.fullmatch('[ۖ-ۭـ]+', c):
        return True
    return bool(MK.search(c)) or any(ch in ARONLY for ch in c)


def nmarks(w):
    return len(MK.findall(w))


def split_arabic(text):
    """Yield (is_arabic, chunk) pieces covering text exactly."""
    toks = re.split(r'(\s+)', text)
    n = len(toks)
    k = 0
    while k < n:
        t = toks[k]
        if t and not t.isspace() and is_ar(t):
            j, last = k, k
            while j < n:
                if toks[j].isspace() or toks[j] == '':
                    j += 1
                    continue
                if is_ar(toks[j]):
                    last = j
                    j += 1
                else:
                    break
            run = toks[k:last + 1]
            ws = [w for w in run if w.strip()]
            while ws and nmarks(ws[0]) == 0 and not re.fullmatch('[ۖ-ۭ]+', core(ws[0])):
                ws.pop(0)
            while ws and nmarks(ws[-1]) == 0:
                ws.pop()
            full = ''.join(run)
            if ws and sum(nmarks(w) for w in ws) >= 3 and (len(ws) > 1 or nmarks(ws[0]) >= 2):
                a = full.find(ws[0])
                b = full.rfind(ws[-1]) + len(ws[-1])
                pre, mid, post = full[:a], full[a:b], full[b:]
                m = re.match(r'^([^؀-ۿ]*)(.*?)([^؀-ۿ]*)$', mid, re.S)
                if pre: yield False, pre
                if m.group(1): yield False, m.group(1)
                yield True, m.group(2)
                if m.group(3): yield False, m.group(3)
                if post: yield False, post
            else:
                yield False, full
            k = last + 1
        else:
            yield False, t
            k += 1


def lead_ar(text):
    """Split a leading Arabic run from text -> (arabic, rest)."""
    t = text.lstrip(' :')
    toks = re.split(r'(\s+)', t)
    last = -1
    for k, w in enumerate(toks):
        if w.isspace() or w == '':
            continue
        if is_ar(w):
            last = k
        else:
            break
    ar = ''.join(toks[:last + 1]).strip()
    rest = ''.join(toks[last + 1:]).strip()
    ar = re.sub(r'[:\s]*$', '', ar)
    if ar.startswith(':'):
        ar = ar[1:]
    return ar.strip(), rest.lstrip(': ')
