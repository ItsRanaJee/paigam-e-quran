"""Talk to Claude, in one of two ways (chosen on the app's Settings page):

1. "subscription": through the Claude Code command line, signed in with the
   author's own Claude account (Pro or Max). No API key is needed.
       claude -p --output-format json --tools "" < prompt
   Set PAIGAM_CLAUDE to the full path of claude.exe if it is not on PATH.

2. "api": through the Claude API with the author's own API key from
   platform.claude.com, using Anthropic's Python library (pip install anthropic).

The key is kept on this computer only, in the user's settings folder
(%APPDATA%\\Paigam-e-Quran\\settings.json on Windows), never in the repository.
"""
import json, os, re, shutil, subprocess, tempfile, threading

API_MODEL = 'claude-opus-5-5'   # default
MODES = ('subscription', 'api')
# (id, name, Urdu note) - what the Settings page offers
API_MODELS = [
    ('claude-opus-5-5', 'Claude Opus 5.5', 'بہترین توازن — تجویز کردہ'),
    ('claude-fable-5-2', 'Claude Fable 5.2', 'سب سے زیادہ قابل، تقریباً دگنا خرچ'),
    ('claude-sonnet-5-5', 'Claude Sonnet 5.5', 'تیز اور آدھے خرچ میں'),
    ('claude-haiku-5-5', 'Claude Haiku 5.5', 'سب سے سستا، اردو میں کمزور'),
]
CLI_MODELS = [
    ('', 'Claude Code default', 'جو آپ کی رکنیت میں طے ہے'),
    ('opus', 'Claude Opus', 'بہترین'),
    ('sonnet', 'Claude Sonnet', 'تیز'),
    ('haiku', 'Claude Haiku', 'سب سے تیز، کمزور'),
]
NO_FALLBACK = ('claude-haiku-5-5',)   # server-side refusal fallback is not offered for these
LAST = {'model': ''}                   # the model that answered last (shown in the app)


def _remember(model_id):
    """Keep the model that answered, so the app can show it after a restart too."""
    if model_id and model_id != LAST['model']:
        LAST['model'] = model_id
        try:
            save_settings(last_model=model_id)
        except OSError:
            pass


def pretty(model_id):
    for i, n, _ in API_MODELS:
        if model_id == i:
            return n
    m = re.match(r'claude-([a-z]+)-(\d+)(?:-(\d))?', model_id or '')
    if m:
        return f"Claude {m.group(1).title()} {m.group(2)}{'.' + m.group(3) if m.group(3) else ''}"
    return model_id or ''


class ClaudeError(Exception):
    pass


# --- settings (per computer, outside the repository) -----------------------------------------
def settings_path():
    base = os.environ.get('APPDATA') or os.path.join(os.path.expanduser('~'), '.config')
    return os.path.join(base, 'Paigam-e-Quran', 'settings.json')


_LOCK = threading.Lock()


def settings():
    try:
        with open(settings_path(), encoding='utf-8') as f:
            s = json.load(f)
    except (OSError, ValueError):
        s = {}
    if s.get('mode') not in MODES:
        s['mode'] = 'subscription'
    return s


def save_settings(mode=None, api_key=None, api_model=None, cli_model=None, last_model=None):
    with _LOCK:
        s = settings()
        if mode in MODES:
            if s.get('mode') != mode:
                s.pop('last_model', None)
                LAST['model'] = ''
            s['mode'] = mode
        if api_model in [m[0] for m in API_MODELS]:
            s['api_model'] = api_model
        if cli_model in [m[0] for m in CLI_MODELS]:
            if s.get('cli_model') != cli_model:
                s.pop('last_model', None)
                LAST['model'] = ''
            s['cli_model'] = cli_model
        if last_model:
            s['last_model'] = last_model
        if api_key is not None:
            s['api_key'] = api_key.strip()
        p = settings_path()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(s, f, indent=2)
        try:
            os.chmod(p, 0o600)
        except OSError:
            pass
    return s


def _key(s=None):
    s = s or settings()
    return os.environ.get('PAIGAM_API_KEY') or s.get('api_key') or ''


def sdk_installed():
    try:
        import anthropic  # noqa: F401
        return True
    except ImportError:
        return False


# --- subscription mode: Claude Code ------------------------------------------------------------
def find_cli():
    p = os.environ.get('PAIGAM_CLAUDE')
    if p and os.path.exists(p):
        return p
    p = shutil.which('claude')
    if p:
        return p
    home = os.path.expanduser('~')
    for c in [os.path.join(home, '.local', 'bin', 'claude.exe'),
              os.path.join(home, '.local', 'bin', 'claude'),
              os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'WinGet', 'Links', 'claude.exe'),
              os.path.join(os.environ.get('APPDATA', ''), 'npm', 'claude.cmd')]:
        if c and os.path.exists(c):
            return c
    return None


def _ask_cli(prompt, system=None, model=None, timeout=600):
    cli = find_cli()
    if not cli:
        raise ClaudeError('Claude Code نہیں ملا۔ سیٹ اپ گائیڈ کے مطابق Claude Code انسٹال کریں، یا ترتیبات میں API key لگائیں۔ (Claude Code not found)')
    cmd = [cli, '-p', '--output-format', 'json', '--tools', '', '--no-session-persistence']
    if system:
        cmd += ['--system-prompt', system]
    model = model or os.environ.get('PAIGAM_MODEL') or settings().get('cli_model')
    if model:
        cmd += ['--model', model]
    # run in an empty folder so Claude has nothing to touch
    with tempfile.TemporaryDirectory() as tmp:
        try:
            r = subprocess.run(cmd, input=prompt.encode('utf-8'), capture_output=True, cwd=tmp,
                               timeout=timeout,
                               creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        except subprocess.TimeoutExpired:
            raise ClaudeError('Claude نے وقت پر جواب نہیں دیا۔ دوبارہ کوشش کریں۔ (timed out)')
    out = r.stdout.decode('utf-8', 'replace').strip()
    err = r.stderr.decode('utf-8', 'replace').strip()
    try:
        j = json.loads(out)
    except ValueError:
        raise ClaudeError(f'Claude سے رابطہ نہیں ہو سکا۔ {err[:400] or out[:400]}')
    if j.get('is_error') or j.get('subtype', 'success') != 'success':
        msg = j.get('result') or err or j.get('terminal_reason') or 'unknown error'
        if re.search(r'log ?in|auth|credential|401', str(msg), re.I):
            msg = 'Claude میں لاگ اِن نہیں ہے۔ ایک بار "claude" کھول کر لاگ اِن کریں۔ (' + str(msg)[:200] + ')'
        raise ClaudeError(str(msg)[:600])
    used = list((j.get('modelUsage') or {}).keys())
    if used:
        _remember(max(used, key=lambda k: (j['modelUsage'][k] or {}).get('outputTokens', 0)))
    return j.get('result', '')


# --- api mode: Claude API with the author's key --------------------------------------------------
def _client(key):
    try:
        import anthropic
    except ImportError:
        raise ClaudeError('Claude API کی لائبریری انسٹال نہیں۔ ایپ بند کر کے ڈیسک ٹاپ والے آئیکن سے دوبارہ کھولیں، وہ خود انسٹال کر دے گا۔ '
                          '(Python package "anthropic" is missing: run  py -m pip install anthropic)')
    if not key:
        raise ClaudeError('API key نہیں لگی۔ «ترتیبات» میں جا کر اپنی Claude API key لگائیں۔ (No API key)')
    return anthropic, anthropic.Anthropic(api_key=key, timeout=900.0)


def _api_error(anthropic, ex):
    if isinstance(ex, anthropic.AuthenticationError):
        return ClaudeError('API key درست نہیں۔ «ترتیبات» میں صحیح key لگائیں۔ (Invalid API key)')
    if isinstance(ex, anthropic.PermissionDeniedError):
        return ClaudeError('اس API key کو اجازت نہیں۔ (API key lacks permission)')
    if isinstance(ex, anthropic.RateLimitError):
        return ClaudeError('ابھی بہت زیادہ درخواستیں ہو گئیں۔ ایک دو منٹ بعد دوبارہ کوشش کریں۔ (Rate limited)')
    if isinstance(ex, anthropic.BadRequestError):
        m = getattr(ex, 'message', str(ex))
        if re.search(r'credit|balance|billing', m, re.I):
            return ClaudeError('Claude API اکاؤنٹ میں بیلنس ختم ہو گیا ہے۔ platform.claude.com پر Billing میں رقم ڈالیں۔ (' + m[:200] + ')')
        return ClaudeError(f'Claude API: {m[:400]}')
    if isinstance(ex, anthropic.APIStatusError):
        return ClaudeError(f'Claude API میں مسئلہ ({ex.status_code})۔ تھوڑی دیر بعد دوبارہ کوشش کریں۔')
    if isinstance(ex, anthropic.APIConnectionError):
        return ClaudeError('انٹرنیٹ سے رابطہ نہیں ہو سکا۔ انٹرنیٹ چیک کریں۔ (Network error)')
    return ClaudeError(str(ex)[:400])


def _ask_api(prompt, system=None, model=None):
    anthropic, client = _client(_key())
    model = model or os.environ.get('PAIGAM_API_MODEL') or settings().get('api_model') or API_MODEL
    kw = dict(model=model, max_tokens=64000, output_config={'effort': 'high'},
              messages=[{'role': 'user', 'content': prompt}])
    if model not in NO_FALLBACK:
        # if a request is ever declined by a safety check, retry it on the fallback model
        kw.update(betas=['server-side-fallback-2026-07-01'], fallbacks='default')
    if system:
        kw['system'] = system
    try:
        with client.beta.messages.stream(**kw) as stream:
            msg = stream.get_final_message()
    except anthropic.APIError as ex:
        raise _api_error(anthropic, ex)
    _remember(msg.model or model)
    if msg.stop_reason == 'refusal':
        raise ClaudeError('Claude نے یہ کام کرنے سے معذرت کی۔ متن تھوڑا بدل کر دوبارہ کوشش کریں۔ (refused)')
    if msg.stop_reason == 'max_tokens':
        raise ClaudeError('جواب بہت لمبا ہو گیا۔ متن کو دو حصوں میں کر کے دوبارہ کوشش کریں۔ (max_tokens)')
    return ''.join(b.text for b in msg.content if b.type == 'text')


def test_api(key=None):
    """Check that a key works, without spending tokens."""
    anthropic, client = _client(key if key is not None else _key())
    try:
        m = client.models.retrieve(settings().get('api_model') or API_MODEL)
    except anthropic.APIError as ex:
        raise _api_error(anthropic, ex)
    return getattr(m, 'display_name', API_MODEL)


# --- public -----------------------------------------------------------------------------------------
def ask(prompt, system=None, model=None, timeout=600):
    """Send a prompt, return Claude's text answer."""
    if settings()['mode'] == 'api':
        return _ask_api(prompt, system=system, model=model)
    return _ask_cli(prompt, system=system, model=model, timeout=timeout)


def ask_json(prompt, system=None, **kw):
    """Ask for a JSON answer and parse it (tolerates ```json fences)."""
    txt = ask(prompt, system=system, **kw)
    m = re.search(r'```(?:json)?\s*(.*?)```', txt, re.S)
    if m:
        txt = m.group(1)
    s, e = txt.find('{'), txt.rfind('}')
    if s < 0 or e < 0:
        raise ClaudeError('Claude کا جواب سمجھ نہیں آیا۔ دوبارہ کوشش کریں۔')
    try:
        return json.loads(txt[s:e + 1])
    except ValueError as ex:
        raise ClaudeError(f'Claude کا جواب سمجھ نہیں آیا ({ex})۔ دوبارہ کوشش کریں۔')


def status():
    s = settings()
    cli = find_cli()
    key = _key(s)
    sdk = sdk_installed()
    found = bool(key) and sdk if s['mode'] == 'api' else bool(cli)
    api_model = s.get('api_model') or API_MODEL
    cli_model = s.get('cli_model') or ''
    if s['mode'] == 'api':
        model_name = pretty(api_model)
    else:
        last = LAST['model'] or s.get('last_model', '')
        model_name = pretty(last) if last else dict((i, n) for i, n, _ in CLI_MODELS)[cli_model]
    return {'mode': s['mode'], 'found': found, 'path': cli, 'cli_found': bool(cli),
            'has_key': bool(key), 'key_hint': ('…' + key[-4:]) if len(key) > 8 else '',
            'sdk': sdk, 'api_model': api_model, 'cli_model': cli_model, 'model_name': model_name,
            'last_model': pretty(LAST['model'] or s.get('last_model', '')),
            'api_models': [{'id': i, 'name': n, 'note': t} for i, n, t in API_MODELS],
            'cli_models': [{'id': i, 'name': n, 'note': t} for i, n, t in CLI_MODELS]}
