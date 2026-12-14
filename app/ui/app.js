// shared helpers for the writing desk
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

async function api(path, body) {
  const opt = body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
  let r;
  try { r = await fetch(path, opt); }
  catch (e) { throw new Error('ایپ سے رابطہ نہیں ہو رہا۔ کیا کالی کھڑکی (سرور) کھلی ہے؟'); }
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error(j.error || ('Error ' + r.status));
  return j;
}

function toast(msg, err) {
  $$('.toast').forEach(t => t.remove());
  const t = document.createElement('div');
  t.className = 'toast' + (err ? ' err' : '');
  t.textContent = msg;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), err ? 9000 : 3500);
}

// poll a background job until it ends; onTick(job) on every update
async function waitJob(id, onTick) {
  for (;;) {
    const j = await api('/api/job?id=' + id);
    onTick && onTick(j);
    if (j.state !== 'running') {
      if (j.state === 'error') throw new Error(j.error);
      return j;
    }
    await new Promise(r => setTimeout(r, 800));
  }
}

const STATUS = { published: ['شائع شدہ', 'ok'], review: ['جائزہ باقی', 'warn'], draft: ['مسودہ', 'blue'] };
function statusPill(s) { const [t, c] = STATUS[s] || [s, '']; return `<span class="pill ${c}">${t}</span>`; }

function topBar(active) {
  const h = document.createElement('header');
  h.className = 'top';
  h.innerHTML = `<h1><a href="/">پیغام قرآن <b>·</b> لکھنے کی میز</a></h1><span class="sp"></span>
  <a class="btn small" href="/">گھر</a><a class="btn small" href="/write.html">نیا مضمون</a><a class="btn small" href="/settings.html">⚙️ ترتیبات</a><a class="btn small" href="/book/${UI_LANG==='en'?'en/':''}" target="_blank">کتاب</a>
  <button class="btn small uilang" data-content title="Interface language" onclick="setUiLang(UI_LANG==='en'?'ur':'en')">${UI_LANG==='en'?'اردو':'English'}</button>`;
  document.body.prepend(h);
}
const tname = t => (typeof UI_LANG !== 'undefined' && UI_LANG === 'en' && t.name_en) || t.name;

// ---------- one click: copy an article (whole text + its online link) ----------
async function tryCopy(t) {
  try { await navigator.clipboard.writeText(t); return true; } catch (e) { }
  try {
    const ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta); ta.select();
    const ok = document.execCommand('copy'); document.body.removeChild(ta); return ok;
  } catch (e) { return false; }
}
// id = one article; no id = the newest published article ("today's")
async function shareToday(id) {
  $$('.shareModal').forEach(m => m.parentNode.removeChild(m));
  const m = document.createElement('div');
  m.className = 'shareModal';
  m.innerHTML = `<div class="sheet"><h2 style="margin-top:0">📋 مضمون اور لنک کاپی</h2>
    <p id="stMsg">تیار ہو رہا ہے…</p><div class="progress" style="margin:10px 0"><i id="stBar" style="width:10%"></i></div>
    <div class="row"><button class="btn pri" id="stCopy" hidden>📋 کاپی کریں</button><button class="btn small" id="stClose">بند کریں</button></div></div>`;
  document.body.appendChild(m);
  const close = () => m.parentNode && m.parentNode.removeChild(m);
  $('#stClose').onclick = close;
  const step = (msg, pct) => { $('#stMsg').textContent = msg; $('#stBar').style.width = pct + '%'; };
  const fail = (msg) => { $('#stMsg').textContent = '✗ ' + msg; $('#stBar').style.width = '0'; };
  const done = '✓ مضمون اور اس کا آن لائن لنک کاپی ہو گئے۔ اب WhatsApp یا کہیں بھی پیسٹ کریں (Ctrl+V)۔';
  try {
    const s = await api(id ? '/api/share/one?id=' + encodeURIComponent(id) : '/api/share/today');
    if (s.error) return fail(s.error);
    if (!s.live || !s.url) return fail('GitHub کا پتہ نہیں ملا، اس لیے آن لائن لنک نہیں بن سکا۔');
    step(`«${s.title}» — دیکھ رہا ہے کہ ویب سائٹ پر آ گیا ہے یا نہیں…`, 20);
    const online = async u => (await api('/api/online?url=' + encodeURIComponent(u))).live;
    let ok = await online(s.url);
    if (!ok) {
      step('مضمون ابھی ویب سائٹ پر نہیں، اسے شائع کر رہا ہے…', 30);
      const { job } = await api('/api/publish', { message: 'مضمون شائع: ' + s.title });
      await waitJob(job);
      // GitHub needs a minute or two to put it on the website
      for (let i = 0; i < 40 && !ok; i++) {
        step('ویب سائٹ پر آنے کا انتظار… (ایک دو منٹ لگتے ہیں)', Math.min(90, 40 + i * 2));
        await new Promise(r => setTimeout(r, 10000));
        ok = await online(s.url);
      }
      if (!ok) return fail('مضمون ابھی ویب سائٹ پر نظر نہیں آیا۔ چند منٹ بعد دوبارہ کوشش کریں۔');
    }
    let text = s.text;
    if (s.url_en && !(await online(s.url_en))) text = text.split('\n\n🇬🇧')[0];  // English not online yet
    step('کاپی ہو رہا ہے…', 100);
    if (await tryCopy(text)) { $('#stMsg').textContent = done; toast(done); setTimeout(close, 5000); return; }
    // the browser only allows copying right after a click: one more press
    $('#stMsg').textContent = 'تیار ہے۔ «کاپی کریں» دبائیں۔';
    const b = $('#stCopy'); b.hidden = false; b.focus();
    b.onclick = async () => { if (await tryCopy(text)) { $('#stMsg').textContent = done; b.hidden = true; setTimeout(close, 4000); } else fail('کاپی نہیں ہو سکا۔'); };
  } catch (x) { fail(x.message); }
}

// ---------- update the app from GitHub ----------
async function updateApp() {
  $$('.shareModal').forEach(m => m.parentNode.removeChild(m));
  const m = document.createElement('div');
  m.className = 'shareModal';
  m.innerHTML = `<div class="sheet"><h2 style="margin-top:0">🔄 ایپ اپ ڈیٹ ہو رہی ہے</h2>
    <p class="help">براہِ کرم انتظار کریں۔ کالی کھڑکی بند نہ کریں۔</p>
    <div class="progress" style="margin:10px 0"><i id="upBar"></i></div><div class="log" id="upLog"></div>
    <div class="row" style="margin-top:12px"><button class="btn" id="upClose" hidden>ٹھیک ہے</button></div></div>`;
  document.body.appendChild(m);
  const close = () => m.parentNode && m.parentNode.removeChild(m);
  $('#upClose').onclick = close;
  let boot = '';
  try { boot = (await api('/api/status')).boot; } catch (e) { }
  try {
    const { job } = await api('/api/update', {});
    const j = await waitJob(job, j => { $('#upBar').style.width = (100 * j.done / Math.max(1, j.total)) + '%'; $('#upLog').textContent = j.log.join('\n'); });
    if (!j.result.restart) { $('#upClose').hidden = false; return; }
  } catch (x) {
    // the app may already be restarting (the connection drops): carry on below
    if (!/رابطہ/.test(x.message)) { $('#upLog').textContent += '\n✗ ' + x.message; $('#upClose').hidden = false; return; }
  }
  $('#upLog').textContent += '\n• نئی ایپ شروع ہو رہی ہے…';
  for (let i = 0; i < 90; i++) {
    await new Promise(r => setTimeout(r, 1000));
    try {
      const st = await (await fetch('/api/status', { cache: 'no-store' })).json();
      if (st.boot && st.boot !== boot) { $('#upLog').textContent += '\n✓ مکمل!'; setTimeout(() => location.reload(), 800); return; }
    } catch (e) { }
  }
  $('#upLog').textContent += '\n⚠ ایپ دوبارہ شروع نہیں ہوئی۔ کالی کھڑکی بند کر کے ڈیسک ٹاپ والے آئیکن سے دوبارہ کھولیں۔';
  $('#upClose').hidden = false;
}

// old name, kept so any page still calling it just copies
const openShare = id => shareToday(id);
