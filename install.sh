#!/usr/bin/env bash
# nexus kurulum scripti (Linux / macOS / Windows Git-Bash & WSL)
# Kullanım: curl -sSL https://raw.githubusercontent.com/satitem/nexus/main/install.sh | bash
set -euo pipefail

REPO_URL="${NEXUS_REPO:-https://github.com/satitem/nexus.git}"
info() { printf '\033[36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[33m!!\033[0m %s\n' "$*"; }

PY=$(command -v python3 || command -v python || true)
[ -z "$PY" ] && { warn "Python 3.8+ gerekli: https://www.python.org/downloads/"; exit 1; }
info "Python: $($PY --version)"

info "nexus kuruluyor..."
if $PY -m pip install --user --upgrade nexus-ai 2>/dev/null; then :; else
  $PY -m pip install --user --upgrade "git+${REPO_URL}"
fi

info "Kurulum tamam! Terminalde 'nexus' yazın."
info "'nexus' bulunamazsa PATH'e ekleyin: export PATH=\"$HOME/.local/bin:$PATH\""
