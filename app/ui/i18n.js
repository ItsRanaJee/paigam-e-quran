// Interface language for the writing desk: Urdu (default) or English.
// The pages are written in Urdu; in English mode every interface text is swapped
// using this dictionary (article content itself is never touched).
const UI_LANG = (() => { try { return localStorage.getItem('pq-ui') || 'ur'; } catch (e) { return 'ur'; } })();

const EN = {
  'WhatsApp پر بھیجیں': 'Share on WhatsApp', 'WhatsApp پر بھیجیں (لنک کے ساتھ)': 'Send on WhatsApp (with link)',
  '📋 پورا مضمون کاپی کریں': '📋 Copy the full article', '🔗 صرف لنک': '🔗 Link only', '📖 پوری کتاب کا لنک کاپی کریں': '📖 Copy the link to the whole book',
  'تازہ مضمون WhatsApp پر بھیجیں': 'Share the latest article on WhatsApp',
  '✓ کاپی ہو گیا۔ اب WhatsApp میں گروپ کھول کر پیسٹ کریں (Ctrl+V)۔': '✓ Copied. Now open the group in WhatsApp and paste (Ctrl+V).',
  'GitHub کا پتہ نہیں ملا، اس لیے لنک نہیں بن سکا': 'GitHub address not found, so no link could be made',
  '«WhatsApp پر بھیجیں» دبانے سے WhatsApp کھلے گا۔ گروپ یا شخص چنیں، پھر بھیج دیں۔ لنک انٹرنیٹ پر شائع کرنے کے چند منٹ بعد کام کرتا ہے۔': '“Send on WhatsApp” opens WhatsApp. Pick the group or person, then send. The link works a few minutes after publishing online.',
  'پہلے کی طرح پورا مضمون بھیجنا ہو تو «پورا مضمون کاپی کریں» دبائیں اور WhatsApp میں پیسٹ کریں۔': 'To send the whole article as before, press “Copy the full article” and paste it in WhatsApp.',
  // shared
  'پیغام قرآن — لکھنے کی میز': 'Paigam-e-Quran — Writing desk', 'پیغام قرآن': 'Paigam-e-Quran', 'لکھنے کی میز': 'Writing desk',
  'گھر': 'Home', 'نیا مضمون': 'New article', 'کتاب': 'Book', 'مسودہ': 'Draft', 'جائزہ باقی': 'Awaiting review', 'شائع شدہ': 'Published',
  'ایپ سے رابطہ نہیں ہو رہا۔ کیا کالی کھڑکی (سرور) کھلی ہے؟': 'Cannot reach the app. Is the black (server) window still open?',
  '✓ محفوظ ہو گیا': '✓ Saved', 'کھولیں': 'Open', '(بغیر عنوان)': '(untitled)', 'کچھ نہیں ملا': 'Nothing found',
  // home
  'نیا مضمون لکھیں': 'Write a new article', 'کتاب دیکھیں': 'Preview the book', 'انٹرنیٹ پر شائع کریں': 'Publish online',
  'پرانے مضامین شامل کریں': 'Import old articles', 'موضوعات': 'Topics', 'شائع ہو رہا ہے…': 'Publishing…', 'مضامین': 'Articles',
  'سب': 'All', 'مسودے': 'Drafts', 'انگریزی جائزہ باقی': 'English to review', 'جائزہ والے سب منظور کریں': 'Approve all awaiting review',
  'صرف اس وقت جب آپ نے انہیں دیکھ لیا ہو': 'Only once you have checked them',
  '✓ Claude جڑا ہوا ہے': '✓ Claude connected', '✗ Claude نہیں ملا — سیٹ اپ دیکھیں': '✗ Claude not found — see setup',
  '✓ GitHub جڑا ہوا ہے': '✓ GitHub connected', '✗ GitHub نہیں جڑا': '✗ GitHub not connected', '🌐 آن لائن کتاب': '🌐 Online book',
  'یہاں کوئی مضمون نہیں۔': 'No articles here.', 'منظور شدہ مضامین انٹرنیٹ پر شائع کر دیں؟': 'Publish the approved articles online?',
  '✓ شائع ہو گیا': '✓ Published', '✗ شائع نہیں ہو سکا': '✗ Could not publish',
  '🌐 سب کا انگریزی ترجمہ کروائیں': '🌐 Translate all into English', 'انگریزی والے سب منظور کریں': 'Approve all English translations',
  'سب شائع شدہ مضامین کا ترجمہ ہو چکا ہے۔': 'Every published article already has a translation.',
  'انگریزی ترجمہ ہو رہا ہے…': 'Translating into English…', '✗ ترجمہ نہیں ہو سکا': '✗ Translation failed',
  '✓ ترجمہ مکمل — «انگریزی جائزہ باقی» میں دیکھیں': '✓ Translation done — see “English to review”',
  // publish log (from the server)
  '✓ کتاب تیار ہو گئی': '✓ Book built', '✓ تبدیلیاں محفوظ ہو گئیں': '✓ Changes saved', '• کوئی نئی تبدیلی نہیں': '• No new changes',
  '✓ GitHub پر بھیج دیا۔ چند منٹ میں ویب سائٹ پر نظر آئے گا۔': '✓ Sent to GitHub. It will appear on the website in a few minutes.',
  // write
  'نیا مضمون — پیغام قرآن': 'New article — Paigam-e-Quran', '١۔ بولیں': '1. Speak', 'تاریخ': 'Date',
  'آپ کس زبان میں بول رہے ہیں؟ (درمیان میں بدل سکتے ہیں)': 'Which language are you speaking? (you can switch at any time)',
  'اردو': 'Urdu', 'عربی': 'Arabic', 'مائیک دبا کر بولنا شروع کریں': 'Press the mic and start speaking',
  'سن رہا ہوں… روکنے کے لیے دوبارہ دبائیں': 'Listening… press again to stop',
  '⚠ یہ براؤزر آواز سے لکھنے کی سہولت نہیں دیتا۔ براہِ کرم Google Chrome میں کھولیں۔ آپ نیچے لکھ کر یا چسپاں کر کے بھی کام کر سکتے ہیں۔': '⚠ This browser cannot type from voice. Please open the app in Google Chrome. You can also type or paste below.',
  'جو آپ نے بولا (یہاں خود بھی لکھ یا درست کر سکتے ہیں)': 'What you said (you can also type or correct it here)',
  'یہاں آپ کی بات لکھی جائے گی…': 'Your words will appear here…',
  'آیت پڑھیں اور سورہ اور آیت نمبر بھی بتا دیں، مثلاً «سورہ الاحزاب آیت چھپن»۔ آیت کا عربی متن خود بخود قرآن سے درست لگایا جائے گا۔': 'Recite the verse and also say the surah and verse number, e.g. “Surah Al-Ahzab, verse 56”. The exact Arabic text is then taken from the Quran automatically.',
  '✨ Claude سے مضمون بنوائیں': '✨ Let Claude write the article', 'صاف کریں': 'Clear',
  'Claude لکھ رہا ہے، ایک دو منٹ لگ سکتے ہیں…': 'Claude is writing; this can take a minute or two…',
  '٢۔ دیکھیں اور درست کریں': '2. Review and correct', '🎙️ دوبارہ بولیں': '🎙️ Speak again',
  'عربی سرخی': 'Arabic heading', 'اردو سرخی': 'Urdu heading', 'قرآن و حدیث کی روشنی میں': 'In the light of the Quran and Hadith',
  'آج کی آیت': "Today's verse", 'سورہ': 'Surah', 'آیت': 'Verse', 'تا آیت (اختیاری)': 'To verse (optional)', 'تا آیت': 'To verse',
  'حوالہ جیسا لکھا جائے': 'Reference as it should be written',
  'یہ آیت مصنف کے اپنے لکھے ہوئے متن کے ساتھ ہے۔': "This verse uses the author's own typed text.",
  'قرآن کے متن سے بدلیں': 'Replace with the Quran text', 'مضمون': 'Article', '➕ آیت شامل کریں': '➕ Insert a verse',
  'یا آیت کے چند الفاظ لکھ کر تلاش کریں': 'Or type a few words of the verse to find it', 'تلاش': 'Search',
  'جہاں کرسر ہے وہاں داخل کریں': 'Insert at the cursor', 'بند کریں': 'Close',
  'ہر پیراگراف کے بیچ ایک خالی سطر چھوڑیں۔': 'Leave one blank line between paragraphs.', 'علامت جیسے': 'A marker like', 'کی جگہ کتاب میں آیت کا درست متن آئے گا۔': 'is replaced in the book by the exact verse text.', 'براہِ کرم کھول کر دیکھیں': 'please open and check',
  'جیسی علامت کی جگہ کتاب میں آیت کا درست متن آئے گا۔': 'markers are replaced by the exact verse in the book.',
  'آیات کی جانچ': 'Verse check', 'موضوع': 'Topic', 'موضوعات کا صفحہ': 'Topics page', 'پر نئے موضوع بنا سکتے ہیں۔': 'lets you create new topics.',
  '💾 مسودہ محفوظ کریں': '💾 Save draft', '👁️ کتاب میں دیکھیں': '👁️ See it in the book', '✓ منظور کریں': '✓ Approve', 'حذف کریں': 'Delete',
  'مائیک کی اجازت نہیں ملی۔ ایڈریس بار میں 🔒 پر کلک کر کے مائیک کی اجازت دیں۔': 'No microphone permission. Click the 🔒 in the address bar and allow the microphone.',
  'آواز پہچاننے کے لیے انٹرنیٹ ضروری ہے۔': 'Voice typing needs an internet connection.',
  'لکھا ہوا متن مٹا دیں؟': 'Clear the text?', 'پہلے کچھ بولیں یا لکھیں۔': 'Please speak or type something first.',
  'موجودہ مضمون کی جگہ نیا متن آ جائے گا۔ جاری رکھیں؟': 'The new text will replace the current article. Continue?',
  'Claude کا نوٹ:': "Claude's note:", 'مضمون تیار ہے۔ براہِ کرم پڑھ کر دیکھ لیں۔': 'The article is ready. Please read it through.',
  'سورہ اور آیت منتخب کریں': 'Choose a surah and verse',
  'مصنف کا لکھا ہوا آیت کا متن ہٹا کر قرآن کا متن لگا دیں؟': "Replace the author's typed verse with the Quran text?",
  'غلط حوالہ ہے — درست کریں': 'is not a valid reference — please correct it',
  '⚠ آپ کی پڑھی ہوئی آیت سے پوری طرح نہیں ملتی': '⚠ does not fully match what you recited',
  '✓ آپ کی پڑھی ہوئی آیت سے ملتی ہے': '✓ matches what you recited',
  'اس مضمون میں کوئی آیت کی علامت نہیں۔': 'This article has no verse markers.', 'آیت شامل ہو گئی': 'Verse inserted',
  'مضمون خالی ہے۔': 'The article is empty.',
  '✓ منظور ہو گیا۔ «انٹرنیٹ پر شائع کریں» دبانے پر آن لائن کتاب میں آ جائے گا۔': '✓ Approved. It goes into the online book when you press “Publish online”.',
  'یہ مضمون ہمیشہ کے لیے حذف کر دیں؟': 'Delete this article for good?', 'ابھی کوئی موضوع نہیں': 'No topics yet',
  'انگریزی ترجمہ': 'English translation',
  'منظور کرنے پر Claude خودبخود انگریزی ترجمہ تیار کر کے انگریزی کتاب میں لگا دے گا۔ آپ یہاں کسی بھی وقت اسے درست کر سکتے ہیں۔': 'When you approve an article, Claude translates it and puts it in the English book automatically. You can correct the English here at any time.',
  '✨ Claude سے ترجمہ کروائیں': '✨ Translate with Claude', '✨ دوبارہ ترجمہ کروائیں': '✨ Translate again',
  'ترجمہ ہو رہا ہے، ایک دو منٹ لگ سکتے ہیں…': 'Translating; this can take a minute or two…',
  '💾 انگریزی محفوظ کریں': '💾 Save English', '👁️ انگریزی کتاب میں دیکھیں': '👁️ See it in the English book', '✓ انگریزی منظور کریں': '✓ Approve English',
  'ابھی ترجمہ نہیں ہوا': 'Not translated yet', 'انگریزی: جائزہ باقی': 'English: awaiting review', 'انگریزی: شائع شدہ': 'English: published',
  'اردو بدل گئی ہے، ترجمہ پرانا ہے': 'The Urdu has changed; the translation is out of date',
  'موجودہ انگریزی ترجمہ نئے ترجمے سے بدل دیں؟': 'Replace the current English translation with a new one?',
  '✓ انگریزی ترجمہ تیار ہے۔ براہِ کرم دیکھ لیں۔': '✓ The English translation is ready. Please check it.',
  '✓ انگریزی ترجمہ منظور ہو گیا': '✓ English translation approved',
  // import
  'پرانے مضامین — پیغام قرآن': 'Old articles — Paigam-e-Quran',
  'وہ فائلیں یا پورا فولڈر چنیں جن میں پرانے مضامین ہیں (Word یا Notepad کی فائلیں)۔ ہر مضمون الگ کیا جائے گا، متن لفظ بہ لفظ وہی رہے گا، اور آیت کا حوالہ پہچانا جائے گا۔ سب مضامین «جائزہ باقی» میں جائیں گے تاکہ آپ دیکھ کر منظور کریں۔': 'Choose the files, or a whole folder, with the old articles (Word or Notepad files). Each article is separated, the text stays word for word, and the verse reference is identified. All articles go to “Awaiting review” so you can check and approve them.',
  '📄 فائلیں چنیں': '📄 Choose files', '📁 پورا فولڈر چنیں': '📁 Choose a folder',
  'جو مضامین معمول کے انداز میں نہ ہوں، انہیں الگ کرنے کے لیے Claude کی مدد لیں': 'Ask Claude to help split articles that are not in the usual pattern',
  'شروع کریں': 'Start', 'کام جاری ہے…': 'Working…', 'نتیجہ': 'Result', 'خودبخود درست الگ ہوا': 'split correctly',
  'براہِ کرم کھول کر دیکھیں': 'please open and check', 'گھر پر «جائزہ باقی» دیکھیں': 'See “Awaiting review” on Home',
  '🏷️ اب موضوعات بنائیں': '🏷️ Now organise topics', 'کوئی .txt / .docx فائل نہیں ملی': 'No .txt / .docx files found',
  '✓ مکمل': '✓ Done', 'آیت پہچانی گئی': 'Verse identified', 'آیت نہیں پہچانی': 'Verse not identified',
  'کوئی نیا مضمون نہیں ملا۔': 'No new articles found.', '✗ مسئلہ': '✗ Problem',
  // topics
  'موضوعات — پیغام قرآن': 'Topics — Paigam-e-Quran', '✨ Claude سے موضوعات تجویز کروائیں': '✨ Ask Claude to suggest topics',
  'صرف وہ مضامین جن کا موضوع ابھی نہیں': 'Only articles without a topic', 'Claude تمام مضامین پڑھ رہا ہے…': 'Claude is reading all the articles…',
  'نام': 'Name', 'مختصر تعارف': 'Short description', 'انگریزی نام': 'English name', 'انگریزی تعارف': 'English description', '➕ نیا موضوع': '➕ New topic',
  'کون سا مضمون کس موضوع میں': 'Which article goes in which topic', 'دوسرا موضوع': 'Second topic', '✓ محفوظ کریں': '✓ Save',
  'ہٹائیں': 'Remove', 'تبدیلیاں ابھی محفوظ نہیں ہوئیں': 'Changes not saved yet',
  'موضوع کا نام (اردو میں):': 'Topic name (in Urdu):', 'مختصر انگریزی id (مثلاً sabr):': 'Short English id (e.g. sabr):',
  'تجاویز آ گئیں۔ نام درست کریں، پھر «محفوظ کریں» دبائیں۔': 'Suggestions are in. Adjust the names, then press “Save”.',
};
// texts that carry numbers or names
const EN_PATTERNS = [
  [/^(\d+) مضامین منظور کر دیں؟$/, '$1 articles: approve them all?'],
  [/^(\d+) مضامین منظور ہو گئے$/, '$1 articles approved'],
  [/^(\d+) انگریزی ترجمے منظور کر دیں؟$/, 'Approve $1 English translations?'],
  [/^(\d+) ترجمے منظور ہو گئے$/, '$1 translations approved'],
  [/^(\d+) مضامین کا انگریزی ترجمہ کروائیں؟ اس میں کچھ وقت لگے گا۔$/, 'Translate $1 articles into English? This will take a while.'],
  [/^(\d+) شائع شدہ$/, '$1 published'], [/^(\d+) جائزہ باقی$/, '$1 awaiting review'], [/^(\d+) مسودے$/, '$1 drafts'],
  [/^(\d+) فائلیں چنی گئیں: (.*)$/, '$1 files chosen: $2'],
  [/^«(.*)» ہٹا دیں؟$/, 'Remove “$1”?'],
  [/^سنا گیا: (.*)$/, 'Heard: $1'], [/^شاید یہ آیت تھی:$/, 'Perhaps this verse:'],
  [/^• پہلے سے موجود، چھوڑ دیا: (.*)$/, '• Already in the book, skipped: $1'],
];

function T(s) {
  if (UI_LANG !== 'en' || !s) return s;
  const k = s.trim();
  if (EN[k]) return s.replace(k, EN[k]);
  for (const [re, out] of EN_PATTERNS) if (re.test(k)) return s.replace(k, k.replace(re, out));
  return s;
}

function translateTree(root) {
  if (UI_LANG !== 'en') return;
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode: n => (n.parentElement && n.parentElement.closest('textarea,script,style,[data-content]')) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT,
  });
  const nodes = [];
  while (w.nextNode()) nodes.push(w.currentNode);
  for (const n of nodes) { const t = T(n.nodeValue); if (t !== n.nodeValue) n.nodeValue = t; }
  const els = root.querySelectorAll ? [root, ...root.querySelectorAll('[placeholder],[title],[aria-label]')] : [];
  for (const el of els) for (const a of ['placeholder', 'title', 'aria-label']) {
    if (el.getAttribute && el.getAttribute(a)) { const t = T(el.getAttribute(a)); if (t !== el.getAttribute(a)) el.setAttribute(a, t); }
  }
}

if (UI_LANG === 'en') {
  document.documentElement.lang = 'en';
  document.documentElement.dir = 'ltr';
  document.title = T(document.title);
  const _confirm = window.confirm.bind(window), _prompt = window.prompt.bind(window);
  window.confirm = m => _confirm(T(m));
  window.prompt = (m, d) => _prompt(T(m), d);
  document.addEventListener('DOMContentLoaded', () => {
    translateTree(document.body);
    new MutationObserver(ms => ms.forEach(m => {
      if (m.type === 'characterData') { const t = T(m.target.nodeValue); if (t !== m.target.nodeValue) m.target.nodeValue = t; }
      m.addedNodes.forEach(n => n.nodeType === 3 ? (n.nodeValue = T(n.nodeValue)) : n.nodeType === 1 && translateTree(n));
    })).observe(document.body, { childList: true, subtree: true, characterData: true });
  });
}

function setUiLang(l) { try { localStorage.setItem('pq-ui', l); } catch (e) { } location.reload(); }
