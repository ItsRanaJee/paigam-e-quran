# پیغام قرآن — Paigam-e-Quran

Daily Quran reflections by **Jamal Ahmed**, as an online book, plus a simple
writing desk that runs in the browser on his own computer.

* **The book** (public website): built from `content/` and published on GitHub Pages
  every time new articles are pushed. Contents by topic, by date, and search.
* **The writing desk** (on his computer, `Start-Paigam.bat`): speak an article in
  Urdu, Arabic and English, let Claude shape it into the usual article, check
  it, approve it, press *Publish*.

## How it fits together

```
content/                 <- the book's text: the only thing that changes day to day
  articles/2026/2026-12-04-01.md   one file per article (plain text, see below)
  topics.json                       the book's sections
  book.json                         title, author, subtitle
app/
  server.py              the writing desk (local web app, http://localhost:8765)
  build_book.py          content/ -> site/ (the website)
  ui/                    the desk's pages: home, write (mic), import, topics
  book/                  the book's design (from the first edition) + font
  lib/quran.py           exact Quran text, verse lookup and checking
  lib/legacy.py          importer for old .txt / .docx articles
  lib/ai.py, claude.py   Claude prompts; Claude Code CLI or the Claude API
  data/quran.json        Quran text (Indo-Pak script, King Fahd Complex) + surah names
.github/workflows/pages.yml   builds and publishes the website
Start-Paigam.bat         double-click to open the writing desk
Install-Paigam.bat       one-click installer (from Releases), runs setup-windows.ps1
setup-windows.ps1        one-time setup on a Windows computer (no winget needed)
```

Only Python's standard library is used. No `pip install`, no Node.

### Article file

```
---
id: 2026-12-04-01
date: 2026-12-04
title_ar: اِنَّ اللّٰهَ وَمَلٰۗىِٕكَتَهٗ يُصَلُّوْنَ عَلَي النَّبِيّ
title_ur: اللہ اور اس کے ملائکہ نبی ﷺ پر درود بھیجتے ہیں!
topics: durood
ayah_ref: 33:56
ayah_label: سورہ الاحزاب آیت ٥٦
ayah_text: (his own Arabic text, or empty to use the Quran text for ayah_ref)
hadith_label: قرآن و حدیث کی روشنی میں
hadith: ...
status: published          (published | review | draft)
source: Paigam-e-Quran.txt
---
Paragraphs, separated by a blank line. {{94:4}} becomes the exact verse.
```

### Quran verses are never typed by Claude or by speech recognition

Claude writes a marker such as `{{33:56}}`, `{{2:255-257}}` or `{{94:4/1-3}}`
(words 1 to 3). The book fills in the exact text from `app/data/quran.json`.
The desk shows every verse next to what the speech recognition heard and
warns when they do not match, with likely alternatives.

Imported old articles keep the author's own Arabic text word for word; the
importer only identifies the verse reference.

### Claude

Two ways, chosen on the desk's **⚙️ ترتیبات** (Settings) page:

* **Subscription:** the desk calls `claude -p` (Claude Code) in the background, so it
  uses the author's own Claude Pro or Max sign-in. Set `PAIGAM_MODEL` (e.g. `opus`) to
  choose a model, `PAIGAM_CLAUDE` if `claude.exe` is somewhere unusual.
* **API key:** the desk calls the Claude API (Claude Opus 5.5) through Anthropic's
  Python library (`pip install anthropic`, done by `Start-Paigam.bat`) with a key from
  platform.claude.com. The key is stored per computer in
  `%APPDATA%\Paigam-e-Quran\settings.json` (or `~/.config/...`), never in the repository.
  `PAIGAM_API_KEY` / `PAIGAM_API_MODEL` override it.

## Set up on a Windows computer

See [docs/SETUP-WINDOWS.md](docs/SETUP-WINDOWS.md).

## Build the book yourself

```
python app/build_book.py            # -> site/index.html
python app/build_book.py --drafts   # include drafts and articles awaiting review
```

Quran text: King Fahd Glorious Quran Printing Complex, Indo-Pak (Nastaleeq) edition,
and Tanzil.net simple text for matching, both via
[fawazahmed0/quran-api](https://github.com/fawazahmed0/quran-api). Urdu font:
Jameel Noori Nastaleeq.
