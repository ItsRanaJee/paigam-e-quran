# Paigam-e-Quran - one-time setup on a Windows 10/11 computer.
#
# Easiest: download Install-Paigam.bat from
#   https://github.com/ItsRanaJee/paigam-e-quran/blob/main/Install-Paigam.bat
# ("Download raw file") and double-click it. Or open PowerShell and paste:
#   irm https://raw.githubusercontent.com/ItsRanaJee/paigam-e-quran/main/setup-windows.ps1 | iex
#
# It downloads and installs (for this Windows user only, no administrator needed)
# Python, Git, Google Chrome and, if wanted, Claude Code - skipping any that are
# already there - then the Claude API library, downloads the book to
# Documents\Paigam-e-Quran, and puts a "Paigam-e-Quran" shortcut on the desktop.
# Safe to run again.

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'   # much faster downloads
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Repo   = 'https://github.com/ItsRanaJee/paigam-e-quran.git'
$Target = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paigam-e-Quran'
$PyVer  = '3.14.10'
$Tmp    = Join-Path $env:TEMP 'paigam-setup'
New-Item -ItemType Directory -Force -Path $Tmp | Out-Null

function Step($t) { Write-Host ""; Write-Host "==> $t" -ForegroundColor Cyan }
function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' +
              [Environment]::GetEnvironmentVariable('Path', 'User') + ';' +
              (Join-Path $HOME '.local\bin')
}
function Download($url, $file) {
  $out = Join-Path $Tmp $file
  Write-Host "    downloading $file ..."
  for ($i = 1; $i -le 3; $i++) {
    try { Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing; return $out }
    catch { if ($i -eq 3) { throw "Could not download $url. Check the internet and run the installer again." }; Start-Sleep 5 }
  }
}
# A real Python (not the Microsoft Store shortcut that only opens the Store).
# Sets $script:Py (the command) and $script:PyPre (its first arguments).
function Find-Python {
  foreach ($c in 'py', 'python') {
    if (-not (Have $c)) { continue }
    $pre = @(); if ($c -eq 'py') { $pre = @('-3') }
    try {
      $v = & $c @pre -c 'import sys; print(sys.version_info[0]*100+sys.version_info[1])' 2>$null
      if ($LASTEXITCODE -eq 0 -and [int]$v -ge 310) { $script:Py = $c; $script:PyPre = $pre; return $true }
    } catch { }
  }
  return $false
}

Refresh-Path

# --- Python ---------------------------------------------------------------------------------
if (-not (Find-Python)) {
  Step "Installing Python $PyVer"
  $exe = Download "https://www.python.org/ftp/python/$PyVer/python-$PyVer-amd64.exe" "python-$PyVer-amd64.exe"
  $p = Start-Process $exe -Wait -PassThru -ArgumentList '/quiet', 'InstallAllUsers=0', 'PrependPath=1',
       'Include_launcher=1', 'InstallLauncherAllUsers=0', 'Include_test=0', 'Include_doc=0', 'Shortcuts=0'
  if ($p.ExitCode -ne 0) { throw "Python setup failed (code $($p.ExitCode))." }
  Refresh-Path
  $env:Path = "$env:LOCALAPPDATA\Programs\Python\Launcher;$env:Path"
  if (-not (Find-Python)) { throw 'Python was installed but cannot be found. Restart the computer and run the installer again.' }
} else { Write-Host "    Python is already installed." }

# --- Git (needed to download the book and to publish) ---------------------------------------------
if (-not (Have 'git')) {
  Step 'Installing Git'
  $url = $null
  try {
    $rel = Invoke-RestMethod 'https://api.github.com/repos/git-for-windows/git/releases/latest' -Headers @{ 'User-Agent' = 'paigam-setup' }
    $url = ($rel.assets | Where-Object { $_.name -match '^Git-[\d.]+-64-bit\.exe$' } | Select-Object -First 1).browser_download_url
  } catch { }
  if (-not $url) { throw 'Could not find the Git download. Check the internet and run the installer again.' }
  $exe = Download $url 'Git-64-bit.exe'
  $p = Start-Process $exe -Wait -PassThru -ArgumentList '/VERYSILENT', '/NORESTART', '/NOCANCEL', '/SP-', '/CURRENTUSER', '/SUPPRESSMSGBOXES'
  if ($p.ExitCode -ne 0) { throw "Git setup failed (code $($p.ExitCode))." }
  Refresh-Path
  foreach ($d in @("$env:LOCALAPPDATA\Programs\Git\cmd", "$env:ProgramFiles\Git\cmd")) { if (Test-Path $d) { $env:Path = "$d;$env:Path" } }
  if (-not (Have 'git')) { throw 'Git was installed but cannot be found. Restart the computer and run the installer again.' }
} else { Write-Host "    Git is already installed." }

# --- Google Chrome (the voice typing works best in Chrome) ---------------------------------------
$chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ }
if (-not $chrome) {
  Step 'Installing Google Chrome'
  $exe = Download 'https://dl.google.com/chrome/install/latest/chrome_installer.exe' 'chrome_installer.exe'
  Start-Process $exe -Wait -ArgumentList '/silent', '/install' | Out-Null
} else { Write-Host "    Chrome is already installed." }

# --- Claude ---------------------------------------------------------------------------------------
Step 'How will this computer use Claude?'
Write-Host '  1 = Claude API key (from platform.claude.com, pay as you go)'
Write-Host '  2 = Claude subscription (Pro or Max account, sign in once)'
$useApi = (Read-Host 'Type 1 or 2 and press Enter') -ne '2'

Step 'Installing the Claude API library for Python'
& $Py @PyPre -m pip install -q --disable-pip-version-check --upgrade anthropic pypdf
if ($LASTEXITCODE -ne 0) { Write-Host '    (could not install it now; the app tries again when it starts)' -ForegroundColor Yellow }

if (-not $useApi -and -not (Have 'claude')) {
  Step 'Installing Claude Code'
  Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression
  Refresh-Path
}

# --- the book and the app --------------------------------------------------------------------------
Step 'Downloading the book'
if (Test-Path (Join-Path $Target '.git')) {
  git -C $Target pull --rebase --autostash
} else {
  git clone $Repo $Target
}

Step 'Who is writing? (used for the history of changes)'
$name = git -C $Target config user.name
if (-not $name) {
  $name  = Read-Host 'Name (e.g. Jamal Ahmed)'
  $email = Read-Host 'Email of the GitHub account'
  git -C $Target config user.name  $name
  git -C $Target config user.email $email
}

Step 'Creating the desktop shortcut'
$desk = [Environment]::GetFolderPath('Desktop')
$ws = New-Object -ComObject WScript.Shell
$lnk = $ws.CreateShortcut((Join-Path $desk 'Paigam-e-Quran.lnk'))
$lnk.TargetPath = Join-Path $Target 'Start-Paigam.bat'
$lnk.WorkingDirectory = $Target
$lnk.WindowStyle = 7   # start minimised; the app opens in Chrome
$lnk.IconLocation = "$env:SystemRoot\System32\imageres.dll,186"
$lnk.Save()

if ($useApi) {
  Step 'Claude API key'
  Write-Host 'Start the app, press the Settings button at the top, choose "Claude API key",'
  Write-Host 'paste the key from platform.claude.com, press "Test the key", then "Save".'
} else {
  Step 'Sign in to Claude'
  Write-Host 'A Claude window will open now. Choose "Claude account" and sign in with the Pro/Max account.'
  Write-Host 'When you see the Claude prompt, type /exit and press Enter.'
  Read-Host 'Press Enter to continue'
  Push-Location $Target
  claude
  Pop-Location
}

Write-Host ''
Write-Host 'All done. Double-click "Paigam-e-Quran" on the desktop to start.' -ForegroundColor Green
Write-Host 'The first time you press "Publish", Git asks you to sign in to GitHub once.'
