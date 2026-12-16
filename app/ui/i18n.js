// Interface language for the writing desk: Urdu (default) or English.
// The pages are written in Urdu; in English mode every interface text is swapped
// using this dictionary (article content itself is never touched).
const UI_LANG = (() => { try { return localStorage.getItem('pq-ui') || 'ur'; } catch (e) { return 'ur'; } })();

const EN = {
  '🖍️ غلطیاں نشان زد کریں': '🖍️ Highlight mistakes', '✓ کوئی غلطی نظر نہیں آئی۔': '✓ No mistakes found.',
  'سورہ اور آیت': 'Surah and ayah', 'سورہ —': 'Surah —', 'آیت': 'Ayah',
  'یہ مضمون پہلے سے موجود ہے، دوبارہ نہیں ڈالا گیا۔': 'This article is already there; it was not added again.',
  '✗ یہ مضمون پہلے سے موجود ہے، دوبارہ شائع نہیں کیا': '✗ This article is already there; not published again',
  '📋 مضمون اور لنک کاپی کریں': '📋 Copy article and link',
  '🧹 خانہ صاف کریں': '🧹 Clear the box',
  'آج کا مضمون کاپی کریں': "Copy today's article", '📋 مضمون اور لنک کاپی': '📋 Copy article and link', '📋 کاپی کریں': '📋 Copy',
  '📋 کاپی': '📋 Copy', '📋 تازہ مضمون کاپی کریں': '📋 Copy the newest article', 'کاپی ہو رہا ہے…': 'Copying…',
  'تیار ہے۔ «کاپی کریں» دبائیں۔': 'Ready. Press “Copy”.', 'کاپی نہیں ہو سکا۔': 'Could not copy.',
  '✓ مضمون اور اس کا آن لائن لنک کاپی ہو گئے۔ اب WhatsApp یا کہیں بھی پیسٹ کریں (Ctrl+V)۔': '✓ The article and its online link are copied. Paste them in WhatsApp or anywhere (Ctrl+V).',
  'آج کا مضمون WhatsApp پر بھیجیں': "Share today's article on WhatsApp", '📤 آج کا مضمون WhatsApp پر': "📤 Today's article on WhatsApp",
  'تیار ہو رہا ہے…': 'Getting ready…', 'بند کریں': 'Close', 'مضمون ابھی ویب سائٹ پر نہیں، اسے شائع کر رہا ہے…': 'The article is not on the website yet; publishing it…',
  'ویب سائٹ پر آنے کا انتظار… (ایک دو منٹ لگتے ہیں)': 'Waiting for the website… (takes a minute or two)', 'WhatsApp کھل رہا ہے…': 'Opening WhatsApp…',
  '✓ WhatsApp کھل گیا۔ گروپ یا شخص چنیں اور بھیج دیں۔': '✓ WhatsApp is open. Choose a group or person and send.',
  '📄 فائل سے مضمون لیں': '📄 Take the article from a file', 'Word (.docx)، Notepad (.txt)، PDF، .rtf یا .odt فائل چنیں — اس کا متن اوپر آ جائے گا۔': 'Choose a Word (.docx), Notepad (.txt), PDF, .rtf or .odt file — its text appears above.',
  'اوپر لکھے متن کی جگہ فائل کا متن آ جائے گا۔ جاری رکھیں؟': 'The text from the file will replace the text above. Continue?', 'فائل پڑھی جا رہی ہے…': 'Reading the file…',
  '🔄 ایپ اپ ڈیٹ ہو رہی ہے': '🔄 Updating the app', 'ایپ اپ ڈیٹ کریں': 'Update the app', 'نئی سہولتیں آئی ہیں — یہاں دبائیں': 'New features are ready — press here',
  'براہِ کرم انتظار کریں۔ کالی کھڑکی بند نہ کریں۔': 'Please wait. Do not close the black window.', 'ٹھیک ہے': 'OK',
  'مضمون پہلے سے مکمل لکھا ہوا ہے؟': 'Is the article already finished?',
  'Word یا کسی اور جگہ سے پورا مضمون اوپر چسپاں کریں اور یہ بٹن دبائیں۔ Claude اس میں کوئی تبدیلی نہیں کرے گا: ایک ایک لفظ ویسا ہی انٹرنیٹ پر شائع ہو گا جیسا آپ نے لکھا۔': 'Paste the whole article above (from Word or anywhere) and press this button. Claude makes no changes: every word is published exactly as you wrote it.',
  '📤 بغیر تبدیلی کے شائع کریں': '📤 Publish without changes', '👁️ پہلے دیکھ لوں': '👁️ Let me check first',
  'جو آپ نے بولا (یہاں خود بھی لکھ، درست یا چسپاں کر سکتے ہیں)': 'What you said (you can also type, correct or paste here)',
  'پہلے مضمون اوپر والے خانے میں چسپاں کریں۔': 'First paste the article in the box above.', 'موجودہ مضمون کی جگہ یہ متن آ جائے گا۔ جاری رکھیں؟': 'This text will replace the current article. Continue?',
  'متن بالکل ویسا ہی ہے جیسا آپ نے لکھا۔ دیکھ کر «منظور کریں» دبائیں۔': 'The text is exactly as you wrote it. Check it, then press “Approve”.',
  'یہ مضمون بالکل ایسے ہی، بغیر کسی تبدیلی کے، انٹرنیٹ پر شائع ہو جائے گا۔ جاری رکھیں؟': 'This article will be published online exactly as it is, without any change. Continue?',
  '✓ مضمون محفوظ ہو گیا': '✓ Article saved', '✓ انٹرنیٹ پر بھیج دیا۔ چند منٹ میں کتاب میں نظر آئے گا۔': '✓ Sent online. It appears in the book in a few minutes.',
  '• انگریزی ترجمہ تیار ہو رہا ہے (اردو متن پر اس کا کوئی اثر نہیں)…': '• Preparing the English translation (the Urdu text is not touched)…',
  '⚠ انگریزی ترجمہ نہیں ہو سکا، بعد میں کر لیں۔': '⚠ The English translation failed; you can do it later.', '✓ انگریزی ترجمہ بھی شائع ہو گیا': '✓ The English translation is published too',
  '✗ شائع نہیں ہو سکا': '✗ Could not publish',
  'کون سا Claude ماڈل؟': 'Which Claude model?', 'ابھی استعمال ہو رہا ہے:': 'In use now:',
  'بہترین توازن — تجویز کردہ': 'Best balance — recommended', 'سب سے زیادہ قابل، تقریباً دگنا خرچ': 'Most capable, about twice the cost',
  'تیز اور آدھے خرچ میں': 'Faster, about half the cost', 'سب سے سستا، اردو میں کمزور': 'Cheapest, weaker in Urdu',
  'جو آپ کی رکنیت میں طے ہے': 'Whatever your subscription uses', 'بہترین': 'Best', 'تیز': 'Faster', 'سب سے تیز، کمزور': 'Fastest, weaker',
  '• GitHub سے نئی چیزیں لا رہا ہے…': '• Getting the new version from GitHub…', '✓ ایپ پہلے سے تازہ ہے، کوئی نئی چیز نہیں۔': '✓ The app is already up to date.',
  '• Claude کی لائبریری انسٹال ہو رہی ہے…': '• Installing the Claude library…', '• ایپ دوبارہ شروع ہو رہی ہے…': '• Restarting the app…',
  '✓ صرف مضامین نئے تھے، دوبارہ شروع کرنے کی ضرورت نہیں۔': '✓ Only articles were new; no restart needed.', '• نئی ایپ شروع ہو رہی ہے…': '• Starting the new version…', '✓ مکمل!': '✓ Done!',
  '⚠ ایپ دوبارہ شروع نہیں ہوئی۔ کالی کھڑکی بند کر کے ڈیسک ٹاپ والے آئیکن سے دوبارہ کھولیں۔': '⚠ The app did not restart. Close the black window and open it again from the desktop icon.',
  '⚙️ ترتیبات': '⚙️ Settings', 'ترتیبات — پیغام قرآن': 'Settings — Paigam-e-Quran', 'ترتیبات': 'Settings',
  '✓ Claude جڑا ہوا ہے (API key)': '✓ Claude connected (API key)', '✓ Claude جڑا ہوا ہے (رکنیت)': '✓ Claude connected (subscription)',
  '✗ Claude نہیں جڑا — ترتیبات دیکھیں': '✗ Claude not connected — open Settings',
  'Claude سے کام لینے کے دو طریقے ہیں۔ جو آپ کے پاس ہے وہ چنیں۔': 'There are two ways to use Claude. Choose the one you have.',
  'Claude کی ماہانہ رکنیت (Pro / Max)': 'Claude subscription (Pro / Max)',
  'کمپیوٹر پر Claude Code میں ایک بار لاگ اِن کیا جاتا ہے۔ کوئی key نہیں چاہیے۔': 'You log in to Claude Code once on this computer. No key needed.',
  'جتنا استعمال، اتنا خرچ۔ platform.claude.com سے بنائی گئی key یہاں لگائیں۔': 'Pay for what you use. Paste a key made at platform.claude.com.',
  '✓ Claude Code ملا': '✓ Claude Code found', 'Claude Code نہیں ملا': 'Claude Code not found',
  'لائبریری انسٹال نہیں — ایپ دوبارہ کھولیں': 'Library not installed — restart the app',
  '✓ key لگی ہوئی ہے': '✓ Key saved', 'ابھی key نہیں لگی': 'No key yet',
  'لگی ہوئی key:': 'Saved key:', '(بدلنی ہو تو نئی key نیچے پیسٹ کریں)': '(to change it, paste a new key below)',
  'key صرف اسی کمپیوٹر پر محفوظ رہتی ہے، GitHub یا کتاب میں نہیں جاتی۔': 'The key is stored on this computer only. It never goes to GitHub or the book.',
  '🔌 key آزمائیں': '🔌 Test the key', '✓ key درست ہے': '✓ The key works',
  'API key کیسے بنائیں': 'How to get an API key',
  'کھولیں اور اکاؤنٹ بنائیں (ای میل سے)۔': '— open it and create an account with your email.',
  'بائیں طرف «Billing» میں کارڈ لگائیں اور تھوڑی رقم ڈالیں (مثلاً $5 یا $10)۔': 'In “Billing”, add a card and some credit (e.g. $5 or $10).',
  '«API keys» میں «Create key» دبائیں، نام لکھیں (مثلاً Paigam)، اور key کاپی کریں۔': 'In “API keys”, press “Create key”, name it (e.g. Paigam) and copy the key.',
  'یہاں اوپر key پیسٹ کریں، «key آزمائیں» دبائیں، پھر «محفوظ کریں»۔': 'Paste the key above, press “Test the key”, then “Save”.',
  'پہلے API key پیسٹ کریں۔': 'Paste the API key first.',
  'یہ Claude API key نہیں لگتی۔ وہ sk-ant- سے شروع ہوتی ہے۔': "This doesn't look like a Claude API key. It starts with sk-ant-.",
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
  [/^✓ «(.+)» کا متن آ گیا۔ اب نیچے والا بٹن چنیں۔$/, '✓ The text of “$1” is in. Now choose one of the buttons below.'],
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
