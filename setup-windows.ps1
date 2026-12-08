# Paigam-e-Quran - one-time setup on a Windows 10/11 computer.
#
# Open PowerShell (Start menu > type "PowerShell" > Enter) and paste:
#   irm https://raw.githubusercontent.com/ItsRanaJee/paigam-e-quran/main/setup-windows.ps1 | iex
#
# It installs Git, Python, Google Chrome and Claude Code (skipping any that are
# already there), downloads the book to Documents\Paigam-e-Quran, and puts a
# "Paigam-e-Quran" shortcut on the desktop. Safe to run again.

$ErrorActionPreference = 'Stop'
$Repo   = 'https://github.com/ItsRanaJee/paigam-e-quran.git'
$Target = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paigam-e-Quran'

function Step($t) { Write-Host ""; Write-Host "==> $t" -ForegroundColor Cyan }
function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' +
              [Environment]::GetEnvironmentVariable('Path', 'User') + ';' +
              (Join-Path $HOME '.local\bin')
}
function Winget-Install($id, $name) {
  Step "Installing $name"
  winget install --id $id -e --source winget --accept-package-agreements --accept-source-agreements --silent
  Refresh-Path
}

if (-not (Have 'winget')) {
  Write-Host 'winget is missing. Install "App Installer" from the Microsoft Store, then run this again.' -ForegroundColor Red
  return
}

Refresh-Path
if (-not (Have 'git'))  { Winget-Install 'Git.Git' 'Git' }
if (-not ((Have 'py') -or (Have 'python'))) { Winget-Install 'Python.Python.3.12' 'Python' }
$chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ }
if (-not $chrome) { Winget-Install 'Google.Chrome' 'Google Chrome (for voice typing)' }
Refresh-Path
Step 'How will this computer use Claude?'
Write-Host '  1 = Claude subscription (Pro or Max account, sign in once)'
Write-Host '  2 = Claude API key (from platform.claude.com, pay as you go)'
$useApi = (Read-Host 'Type 1 or 2 and press Enter') -eq '2'
Step 'Installing the Claude API library for Python'
$py = if (Have 'py') { 'py' } else { 'python' }
if ($py -eq 'py') { & py -3 -m pip install -q --disable-pip-version-check anthropic } else { & python -m pip install -q --disable-pip-version-check anthropic }
if (-not $useApi -and -not (Have 'claude')) {
  Step 'Installing Claude Code'
  Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression
  Refresh-Path
}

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
