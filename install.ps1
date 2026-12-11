# nexus kurulum scripti (Windows PowerShell)
# Kullanım: irm https://raw.githubusercontent.com/satitem/nexus/main/install.ps1 | iex
$ErrorActionPreference = "Stop"
$Repo = if ($env:NEXUS_REPO) { $env:NEXUS_REPO } else { "https://github.com/satitem/nexus.git" }

function Info($m) { Write-Host "==> $m" -ForegroundColor Cyan }

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if (-not $py) {
    Write-Error "Python 3.8+ gerekli: https://www.python.org/downloads/"
    exit 1
}

Info "Python: $(& $py.Source --version)"
Info "nexus kuruluyor..."

& $py.Source -m pip install --user --upgrade nexus-ai
if ($LASTEXITCODE -ne 0) {
    & $py.Source -m pip install --user --upgrade "git+$Repo"
}

Info "Kurulum tamam! Yeni bir terminal açıp 'nexus' yazın."
