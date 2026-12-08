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

// ---------- share on WhatsApp ----------
const WA = t => window.open('https://wa.me/?text=' + encodeURIComponent(t), '_blank');
async function copyText(t) {
  try { await navigator.clipboard.writeText(t); }
  catch (e) { const ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta); }
  toast('✓ کاپی ہو گیا۔ اب WhatsApp میں گروپ کھول کر پیسٹ کریں (Ctrl+V)۔');
}
async function openShare(id) {
  let s;
  try { s = await api('/api/share?id=' + encodeURIComponent(id)); } catch (x) { return toast(x.message, 1); }
  $$('.shareModal').forEach(m => m.parentNode.removeChild(m));
  const m = document.createElement('div');
  m.className = 'shareModal';
  const block = (lang, title) => s['short_' + lang] ? `
    <div class="card"><h3>${title}</h3>
      <div class="row">
        <button class="btn wa" data-act="wa" data-l="${lang}">WhatsApp پر بھیجیں (لنک کے ساتھ)</button>
        <button class="btn" data-act="full" data-l="${lang}">📋 پورا مضمون کاپی کریں</button>
        <button class="btn small" data-act="link" data-l="${lang}">🔗 صرف لنک</button>
      </div></div>` : '';
  m.innerHTML = `<div class="sheet"><div class="row"><h2 style="margin:0">WhatsApp پر بھیجیں</h2><span class="sp"></span><button class="btn small" data-act="close">✕</button></div>
    ${s.live ? '' : '<p class="pill bad">GitHub کا پتہ نہیں ملا، اس لیے لنک نہیں بن سکا</p>'}
    <p class="help">«WhatsApp پر بھیجیں» دبانے سے WhatsApp کھلے گا۔ گروپ یا شخص چنیں، پھر بھیج دیں۔ لنک انٹرنیٹ پر شائع کرنے کے چند منٹ بعد کام کرتا ہے۔</p>
    <p class="help">پہلے کی طرح پورا مضمون بھیجنا ہو تو «پورا مضمون کاپی کریں» دبائیں اور WhatsApp میں پیسٹ کریں۔</p>
    ${block('ur', 'اردو')}${block('en', 'English')}
    <div class="row"><button class="btn small" data-act="book">📖 پوری کتاب کا لنک کاپی کریں</button></div></div>`;
  m.onclick = e => {
    const b = e.target.closest('[data-act]');
    if (e.target === m || (b && b.dataset.act === 'close')) return m.parentNode.removeChild(m);
    if (!b) return;
    const l = b.dataset.l;
    if (b.dataset.act === 'wa') WA(s['short_' + l]);
    if (b.dataset.act === 'full') copyText(s['full_' + l]);
    if (b.dataset.act === 'link') copyText(s['url_' + l]);
    if (b.dataset.act === 'book') copyText(s.book_url);
  };
  document.body.appendChild(m);
}
