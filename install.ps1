# nexus kurulum scripti (Windows PowerShell)
# Kullanım: irm https://raw.githubusercontent.com/<kullanici>/nexus/main/install.ps1 | iex
$ErrorActionPreference = "Stop"
$Model = if ($env:NEXUS_MODEL) { $env:NEXUS_MODEL } else { "smollm2:135m" }
$Repo  = if ($env:NEXUS_REPO)  { $env:NEXUS_REPO }  else { "https://github.com/<kullanici>/nexus.git" }

function Info($m) { Write-Host "==> $m" -ForegroundColor Cyan }

# 1) Python
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if (-not $py) { Info "Python kuruluyor (winget)..."; winget install -e --id Python.Python.3.12; $py = Get-Command python }
Info "Python: $(& $py.Source --version)"

# 2) Ollama
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Info "Ollama kuruluyor (winget)..."
    winget install -e --id Ollama.Ollama
    $env:Path += ";$env:LOCALAPPDATA\Programs\Ollama"
} else { Info "Ollama zaten kurulu." }

# 3) nexus
Info "nexus kuruluyor..."
& $py.Source -m pip install --user --upgrade nexus-ai
if ($LASTEXITCODE -ne 0) { & $py.Source -m pip install --user --upgrade "git+$Repo" }

# 4) İlk model
try { ollama pull $Model } catch { Write-Warning "Model indirilemedi; daha sonra: ollama pull $Model" }

Info "Kurulum tamam! Yeni bir terminal açıp 'nexus' yazın."
