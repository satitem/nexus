#!/usr/bin/env bash
# nexus kurulum scripti (Linux / macOS / Windows Git-Bash & WSL)
# Kullanım: curl -sSL https://raw.githubusercontent.com/<kullanici>/nexus/main/install.sh | bash
set -euo pipefail

REPO_URL="${NEXUS_REPO:-https://github.com/<kullanici>/nexus.git}"
MODEL="${NEXUS_MODEL:-smollm2:135m}"
info() { printf '\033[36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[33m!!\033[0m %s\n' "$*"; }

# 1) Python
PY=$(command -v python3 || command -v python || true)
[ -z "$PY" ] && { warn "Python 3.8+ gerekli: https://www.python.org/downloads/"; exit 1; }
info "Python: $($PY --version)"

# 2) Ollama
if ! command -v ollama >/dev/null 2>&1; then
  case "$(uname -s)" in
    Linux*)  info "Ollama kuruluyor..."; curl -fsSL https://ollama.com/install.sh | sh ;;
    Darwin*) if command -v brew >/dev/null; then brew install ollama; else warn "Ollama'yı indirin: https://ollama.com/download"; fi ;;
    MINGW*|MSYS*|CYGWIN*) warn "Windows: install.ps1 kullanın veya 'winget install Ollama.Ollama'" ;;
  esac
else
  info "Ollama zaten kurulu."
fi

# 3) nexus
info "nexus kuruluyor..."
if $PY -m pip install --user --upgrade nexus-ai 2>/dev/null; then :; else
  $PY -m pip install --user --upgrade "git+${REPO_URL}"
fi

# 4) İlk model
if command -v ollama >/dev/null 2>&1; then
  (ollama list >/dev/null 2>&1) || { info "Ollama servisi başlatılıyor..."; (ollama serve >/dev/null 2>&1 &); sleep 3; }
  info "İlk model indiriliyor: $MODEL (~270 MB)"
  ollama pull "$MODEL" || warn "Model indirilemedi; daha sonra: ollama pull $MODEL"
fi

info "Kurulum tamam! Terminalde 'nexus' yazın."
info "'nexus' bulunamazsa PATH'e ekleyin: export PATH=\"\$HOME/.local/bin:\$PATH\""
