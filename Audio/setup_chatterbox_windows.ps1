<#
    setup_chatterbox_windows.ps1
    ----------------------------
    Chatterbox Multilingual (MIT licence) on a Windows PC, CPU only, no GPU.

    HOW TO RUN (one command, from the repository folder):

        powershell -NoProfile -ExecutionPolicy Bypass -File Audio\setup_chatterbox_windows.ps1

    What it does, in order:
        1. finds Python 3.11 or 3.12
        2. creates a virtual environment in C:\cb\venv
           (a short path on purpose: it avoids the 260-character Windows path limit
            that breaks torch installs inside deep folders like Documents\...\repo\.venv)
        3. installs the CPU build of torch 2.6.0 + torchaudio 2.6.0
           (from https://download.pytorch.org/whl/cpu; if that index is unreachable
            it falls back to PyPI, which is also a CPU build on Windows)
        4. installs chatterbox-tts 0.1.7 (pinned: that is the last release)
        5. installs the upstream code that can load the v3 multilingual weights
           (optional: if it fails, v2 weights are used and everything still works)
        6. downloads the model once (~3.2 GB) and renders one Arabic sentence
           to data\voice.wav

    Re-running is safe: existing venv and model files are reused.
    Everything it needs is free. No account, no API key, no card.
#>

$ErrorActionPreference = 'Stop'
$env:PIP_DISABLE_PIP_VERSION_CHECK = '1'

$SysDrive = $env:SystemDrive
if ([string]::IsNullOrEmpty($SysDrive)) { $SysDrive = 'C:' }

$Root     = Join-Path $SysDrive 'cb'
$Venv     = Join-Path $Root 'venv'
$ModelDir = Join-Path $Root 'models\chatterbox'
$Script   = Join-Path $PSScriptRoot '04_tts_chatterbox.py'
$RepoRoot = Split-Path $PSScriptRoot -Parent
if ([string]::IsNullOrEmpty($RepoRoot)) { $RepoRoot = $PSScriptRoot }
$OutFile  = Join-Path $RepoRoot 'data\voice.wav'

# Keep Hugging Face files and Python output sane on Windows
$env:HF_HOME = Join-Path $Root 'hf'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'

function Write-Step([string]$Text) {
    Write-Host ''
    Write-Host "== $Text" -ForegroundColor Cyan
}
function Write-Ok([string]$Text)   { Write-Host "   $Text" -ForegroundColor Green }
function Write-Note([string]$Text) { Write-Host "   $Text" -ForegroundColor Gray }
function Write-Warn2([string]$Text) { Write-Host "   $Text" -ForegroundColor Yellow }

function Invoke-Checked {
    param([string]$Exe, [string[]]$Arguments)
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "command failed with exit code $LASTEXITCODE : $Exe $($Arguments -join ' ')"
    }
}

function Main {
    Write-Host 'Chatterbox Arabic TTS - Windows CPU setup' -ForegroundColor White
    Write-Host 'It downloads about 4 GB in total. Most of the time is downloading: on a 10 Mbps line expect about an hour.'

    # ---------------------------------------------------------------- step 1
    Write-Step '1 of 6 - Looking for Python 3.11 or 3.12'
    $pythonExe = $null
    $pythonPrefix = @()

    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3.12 -c "import sys" 2>$null
        if ($LASTEXITCODE -eq 0) { $pythonExe = 'py'; $pythonPrefix = @('-3.12') }
    }
    if (-not $pythonExe -and (Get-Command python -ErrorAction SilentlyContinue)) {
        $version = & python -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
        if ($version -match '^3\.(11|12)$') { $pythonExe = 'python' }
    }
    if (-not $pythonExe) {
        Write-Host ''
        Write-Host 'Python 3.12 was not found on this PC.' -ForegroundColor Red
        Write-Host 'Install it from https://www.python.org/downloads/ (choose 3.12.x),'
        Write-Host 'tick "Add python.exe to PATH" in the installer, then run this script again.'
        return 1
    }
    Write-Ok ("found: " + $pythonExe + " " + ($pythonPrefix -join " ")).Trim()

    # ---------------------------------------------------------------- step 2
    Write-Step "2 of 6 - Creating the environment in $Venv"
    New-Item -ItemType Directory -Force -Path $Root | Out-Null
    New-Item -ItemType Directory -Force -Path $ModelDir | Out-Null

    $driveName = $SysDrive.TrimEnd(':')
    $free = (Get-PSDrive -Name $driveName).Free
    if ($free -lt 10GB) {
        Write-Warn2 "only $([math]::Round($free / 1GB, 1)) GB free on $driveName. About 10 GB is needed."
    }

    try {
        $key = 'HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem'
        $current = (Get-ItemProperty -Path $key -Name LongPathsEnabled -ErrorAction Stop).LongPathsEnabled
        if ($current -ne 1) {
            New-ItemProperty -Path $key -Name LongPathsEnabled -Value 1 -PropertyType DWord -Force -ErrorAction Stop | Out-Null
            Write-Ok 'long file paths enabled'
        }
    }
    catch {
        Write-Note 'long file paths: skipped (needs admin). The environment lives in C:\cb anyway.'
    }

    $venvPython = Join-Path $Venv 'Scripts\python.exe'
    if (Test-Path $venvPython) {
        Write-Ok 'environment already exists, reusing it'
    }
    else {
        Invoke-Checked $pythonExe ($pythonPrefix + @('-m', 'venv', $Venv))
        Write-Ok 'environment created'
    }

    # ---------------------------------------------------------------- step 3
    Write-Step '3 of 6 - Installing torch 2.6.0, CPU build (about 250 MB)'
    $torchArgs = @('-m', 'pip', 'install', 'torch==2.6.0', 'torchaudio==2.6.0',
        '--index-url', 'https://download.pytorch.org/whl/cpu')
    try {
        Invoke-Checked $venvPython $torchArgs
    }
    catch {
        Write-Warn2 'the CPU index did not answer, trying the normal PyPI index (also CPU on Windows)'
        Invoke-Checked $venvPython @('-m', 'pip', 'install', 'torch==2.6.0', 'torchaudio==2.6.0')
    }
    Write-Ok 'torch ready'

    # ---------------------------------------------------------------- step 4
    Write-Step '4 of 6 - Installing chatterbox-tts 0.1.7 (about 450 MB of packages)'
    Invoke-Checked $venvPython @('-m', 'pip', 'install', 'chatterbox-tts==0.1.7')
    Write-Ok 'chatterbox installed'

    # ---------------------------------------------------------------- step 5
    Write-Step '5 of 6 - Adding support for the newer v3 Arabic weights (optional)'
    $v3Url = 'https://github.com/resemble-ai/chatterbox/archive/ab55923c27757c90cfcc407baa57dc25a7d25217.tar.gz'
    try {
        Invoke-Checked $venvPython @('-m', 'pip', 'install', '--no-deps', '--force-reinstall', $v3Url)
        Write-Ok 'v3 weights support installed'
    }
    catch {
        Write-Warn2 'could not install it (no internet to github.com?). v2 weights will be used instead.'
        Write-Warn2 'Everything still works, just slightly older audio quality.'
    }

    # ---------------------------------------------------------------- step 6
    Write-Step '6 of 6 - Downloading the model (about 3.2 GB, once) and rendering a test sentence'
    if (-not (Test-Path $Script)) {
        throw "cannot find $Script - keep the Audio folder next to this script"
    }
    Invoke-Checked $venvPython @($Script, '--download', '--model-dir', $ModelDir)
    Invoke-Checked $venvPython @($Script, '--model-dir', $ModelDir, '--out', $OutFile)

    $size = [math]::Round((Get-Item $OutFile).Length / 1MB, 2)
    Write-Host ''
    Write-Host 'DONE.' -ForegroundColor Green
    Write-Host "The Arabic voice file is here: $OutFile ($size MB)" -ForegroundColor Green
    Write-Host ''
    Write-Host 'Listen to it. To render another text later, run this one line:'
    Write-Host "   `"$venvPython`" `"$Script`" --text-file data\script.txt --out data\voice.wav"
    Write-Host ''
    Write-Host 'Add --ref Audio\ref_ar.wav (15 seconds of fusha speech) if the accent sounds foreign.'
    return 0
}

try {
    $code = Main
    exit $code
}
catch {
    Write-Host ''
    Write-Host "STOPPED: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host 'Copy the last 15 lines of this window and send them back.' -ForegroundColor Yellow
    exit 1
}
