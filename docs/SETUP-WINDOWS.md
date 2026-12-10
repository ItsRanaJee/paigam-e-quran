# Setting up Paigam-e-Quran on a Windows computer

Time needed: about 20 minutes, once. You need: the computer, internet, the
either the author's **Claude Pro or Max** sign-in or a **Claude API key**, and a **GitHub** sign-in that may push to
this repository.

## Getting a Claude API key (only for the API-key option)

1. Open [platform.claude.com](https://platform.claude.com) and create an account with an
   email address (this is separate from a claude.ai subscription).
2. **Billing**: add a card and buy some credit (for example $10). Use is paid per article;
   a typical article (write, check, translate) costs a few cents. You can set a monthly
   spend limit there.
3. **API keys** → **Create key** → name it `Paigam` → copy the key (`sk-ant-…`). It is shown
   only once.
4. In the app: **⚙️ ترتیبات** → **Claude API key** → paste → test → save. The key stays on
   that computer only (`%APPDATA%\Paigam-e-Quran\settings.json`), never in GitHub.

## Before the first setup (Rana, once, on GitHub)

1. **Make the repository public** (the book is public, and GitHub Pages is free for
   public repositories): repository → *Settings* → *General* → bottom of the page →
   *Change visibility* → *Public*.
2. **Turn on the website**: *Settings* → *Pages* → *Source*: **GitHub Actions**.
   Then *Actions* → *Publish book* → *Run workflow*. After a minute or two the book
   is at **https://itsranajee.github.io/paigam-e-quran/**.
3. **GitHub sign-in for uncle** (pick one):
   * Recommended: create a free GitHub account for him, then *Settings* →
     *Collaborators* → *Add people* → his account. Every article then shows who
     published it, and you can remove access any time.
   * Or sign in with your own account on his computer the first time he publishes.

## On his computer

Nothing needs to be installed first: the installer downloads Python, Git and Google
Chrome itself (only for his Windows user, skipping what is already there).

1. Open **https://github.com/ItsRanaJee/paigam-e-quran/blob/main/Install-Paigam.bat**
   and click the **Download raw file** button (the ⤓ arrow at the top right of the file).
2. Open the Downloads folder and double-click **Install-Paigam.bat**.
   * If a blue box says *"Windows protected your PC"*: click **More info** → **Run anyway**.
   * If Windows asks *"Do you want to allow this app to make changes?"* (for Git), click **Yes**.

   A black window shows each step. Keep it open (10 to 20 minutes). It installs
   Python, Git, Google Chrome and the Claude library, downloads the book into
   `Documents\Paigam-e-Quran`, and puts a **Paigam-e-Quran** shortcut on the desktop.
   It is safe to run again if something went wrong (for example the internet dropped).

   (Instead of the .bat file you can open PowerShell and paste
   `irm https://raw.githubusercontent.com/ItsRanaJee/paigam-e-quran/main/setup-windows.ps1 | iex`.)
3. It asks how this computer uses Claude:
   * **1 (API key):** nothing more here. After step 5, press **⚙️ ترتیبات** (Settings)
     at the top, choose **Claude API key**, paste the key, **key آزمائیں** (test), then
     **محفوظ کریں** (save). See *Getting a Claude API key* above.
   * **2 (subscription):** at the end a Claude window opens: choose **Claude account with
     subscription**, sign in in the browser, come back, type `/exit`, Enter.

   You can switch between the two at any time on the Settings page.
4. When asked, type his name and the email of his GitHub account.
5. Double-click **Paigam-e-Quran** on the desktop. Chrome opens the writing desk.
6. Press **🎙️ نیا مضمون لکھیں**, then the red mic. Chrome asks for the microphone:
   click **Allow** (once).
7. Press **🌐 انٹرنیٹ پر شائع کریں** once to test. Git opens a GitHub sign-in window:
   sign in (once; Windows remembers it).

## Everyday buttons

* **🔄 ایپ اپ ڈیٹ کریں** (home page): gets the newest version of the app from GitHub
  and restarts it by itself. The tile glows when something new is waiting. No Git
  commands needed.
* **📤 بغیر تبدیلی کے شائع کریں** (new article page): for an article that is already
  finished. Paste it in the box and press the button: Claude does not touch it, and it
  goes online word for word. (**👁️ پہلے دیکھ لوں** shows it first without publishing.)
  The English version is still made by Claude afterwards, separately.
* **📄 فائل سے مضمون لیں** (new article page): pick a Word (.docx), Notepad (.txt), .rtf,
  .odt or PDF file; its text appears in the box, then use any of the buttons below it.
  Word, text, rtf and odt files come through exactly. Urdu inside a PDF is often stored
  in display order, so PDF text can come out reversed: the app warns, and the Word file
  is the better choice. Old `.doc` files: open in Word → Save As → `.docx`.
* **⚙️ ترتیبات** (Settings): choose subscription or API key, and which Claude model.
  The model in use is shown on the home page (🤖) and under the Claude button.

## Convert all his old articles (once)

1. Copy all old article files (`.txt`, `.docx`) into one folder, e.g.
   `Documents\Old articles`.
2. In the desk: **📂 پرانے مضامین شامل کریں** → **📁 پورا فولڈر چنیں** → choose the
   folder → **شروع کریں**.
   * Articles in his usual pattern are split on the computer itself, word for word,
     and the verse is identified from the Quran text.
   * Others are split by Claude, which may only cut, never rewrite: every piece is
     checked against the original. If the check fails, the original is kept as it is
     and the article is marked ⚠.
   * Articles already in the book are skipped, so running it again is safe.
3. All imported articles land in **جائزہ باقی** (awaiting review). Open a few,
   check them, then on the home page choose *جائزہ باقی* → **سب منظور کریں**.
4. **🏷️ موضوعات** → **✨ Claude سے موضوعات تجویز کروائیں**. Claude reads every article
   and proposes topics. Rename, merge or move articles as he likes, then **محفوظ کریں**.
5. **🌐 انٹرنیٹ پر شائع کریں**. A few minutes later the website shows the whole book.

## Daily use (for Br. Jamal Ahmed)

1. ڈیسک ٹاپ پر **Paigam-e-Quran** پر دو بار کلک کریں۔
2. **🎙️ نیا مضمون لکھیں** → سرخ مائیک دبائیں اور بولیں۔ عربی آیت پڑھتے وقت «عربی» کا بٹن
   دبا لیں، پھر واپس «اردو»۔ آیت کے ساتھ سورہ اور آیت نمبر ضرور بتائیں۔
3. **✨ Claude سے مضمون بنوائیں** دبائیں اور ایک دو منٹ انتظار کریں۔
4. مضمون پڑھیں، جہاں ضرورت ہو درست کریں۔ «آیات کی جانچ» میں ہر آیت قرآن کے متن سے
   لگی ہے، دیکھ لیں کہ درست آیت ہے۔
5. **👁️ کتاب میں دیکھیں** سے دیکھیں کہ کتاب میں کیسا لگے گا۔
6. **✓ منظور کریں**، پھر گھر کے صفحے پر **🌐 انٹرنیٹ پر شائع کریں**۔

## If something goes wrong

| What you see | What to do |
|---|---|
| ✗ Claude نہیں ملا | Run the setup line again, or in PowerShell: `irm https://claude.ai/install.ps1 \| iex` |
| "Claude میں لاگ اِن نہیں ہے" | PowerShell → `claude` → sign in → `/exit` |
| Mic does nothing | Use Google Chrome (the shortcut opens it). Click the 🔒 in the address bar → Microphone → Allow. Voice typing needs internet. |
| Publish fails with "sign in" | Sign in to GitHub in the window that opens; check he is a collaborator. |
| The page does not open | Double-click the shortcut again; keep the black window open while working. |

Updates: the desk downloads the latest app and articles every time it starts.
