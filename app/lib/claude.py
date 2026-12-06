"""Talk to Claude through the Claude Code command line, signed in with the
author's own Claude account (Pro or Max). No API key is needed.

    claude -p --output-format json --tools "" < prompt

Set PAIGAM_CLAUDE to the full path of claude.exe if it is not on PATH.
"""
import json, os, re, shutil, subprocess, tempfile


class ClaudeError(Exception):
    pass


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


def ask(prompt, system=None, model=None, timeout=600):
    """Send a prompt, return Claude's text answer."""
    cli = find_cli()
    if not cli:
        raise ClaudeError('Claude Code نہیں ملا۔ سیٹ اپ گائیڈ کے مطابق Claude Code انسٹال کریں۔ (Claude Code not found)')
    cmd = [cli, '-p', '--output-format', 'json', '--tools', '', '--no-session-persistence']
    if system:
        cmd += ['--system-prompt', system]
    if model or os.environ.get('PAIGAM_MODEL'):
        cmd += ['--model', model or os.environ['PAIGAM_MODEL']]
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
    return j.get('result', '')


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
    cli = find_cli()
    return {'found': bool(cli), 'path': cli}
