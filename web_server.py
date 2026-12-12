"""Nexus Web Sunucusu — Tüm Nexus AI modellerini (mini, core, code, deep) web'e açar.

Sıfır dış bağımlılık (yalnızca Python standart kütüphanesi + yerel nexus paketi).
Tamamen offline ve USB taşınabilir çalışır.
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict

# Yerel nexus paketini her konumdan bulunabilir yap
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

from nexus import __version__ as NEXUS_VERSION  # noqa: E402
from nexus import models as M  # noqa: E402
from nexus import morphology  # noqa: E402
from nexus.answer import AnswerEngine  # noqa: E402

STATIC_DIR = BASE_DIR / "static"

# Her model için tek bir motor ve thread-safe kilit
ENGINES: Dict[str, AnswerEngine] = {}
ENGINE_LOCKS: Dict[str, threading.Lock] = {}

for _m in M.MODELS:
    ENGINES[_m.key] = AnswerEngine(profile=_m)
    ENGINE_LOCKS[_m.key] = threading.Lock()


def serialize_model(m: M.NexusModel) -> Dict[str, Any]:
    return {
        "key": m.key,
        "name": m.name,
        "tagline": m.tagline,
        "ram_mb": m.ram_mb,
        "speed": m.speed,
        "depth": m.depth,
        "subsystems": m.subsystems,
        "description": m.description,
        "use_facts": m.use_facts,
        "use_kb": m.use_kb,
        "use_morph": m.use_morph,
        "use_math": m.use_math,
        "search_depth": m.search_depth,
        "code_bias": m.code_bias,
    }


def run_model(model_key: str, message: str) -> Dict[str, Any]:
    model = M.get_model(model_key) or M.default_model()
    engine = ENGINES[model.key]
    lock = ENGINE_LOCKS[model.key]

    t0 = time.perf_counter()
    stripped = message.strip()
    if stripped.lower().startswith("/morph "):
        word = stripped[7:].strip()
        reply = morphology.format_analysis(word) if word else "Kullanım: /morph <kelime>"
    else:
        with lock:
            reply = engine.answer(message)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "model": model.key,
        "tagline": model.tagline,
        "subsystems": model.subsystems,
        "ram_mb": model.ram_mb,
        "reply": reply,
        "elapsed_ms": elapsed_ms,
    }


def analyze_word(word: str, language: str = "auto") -> Dict[str, Any]:
    res = morphology.analyze(word, language=language)
    return {
        "word": res.word,
        "language": res.language,
        "lemma": res.lemma,
        "known_root": res.known_root,
        "notes": res.notes,
        "morphemes": [
            {
                "surface": m.surface,
                "label": m.label,
                "description": m.description,
                "kind": m.kind,
            }
            for m in res.morphemes
        ],
        "formatted": morphology.format_analysis(word, language=language),
    }


class NexusHandler(BaseHTTPRequestHandler):
    server_version = f"NexusWeb/{NEXUS_VERSION}"

    def log_message(self, format: str, *args: Any) -> None:
        # Konsolu temiz tut, sadece hataları veya kısa erişim bilgisini yaz
        sys.stdout.write(f"[{self.log_date_time_string()}] {format % args}\n")

    def _send_json(self, payload: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, file_path: Path) -> None:
        if not file_path.exists():
            self._send_json({"error": "index.html bulunamadı"}, HTTPStatus.NOT_FOUND)
            return
        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self._send_html(STATIC_DIR / "index.html")
        elif path == "/api/models":
            self._send_json({
                "version": NEXUS_VERSION,
                "default": M.DEFAULT_MODEL,
                "models": [serialize_model(m) for m in M.MODELS],
            })
        elif path == "/api/health":
            self._send_json({
                "status": "ok",
                "version": NEXUS_VERSION,
                "models": M.all_keys(),
            })
        else:
            self._send_json({"error": "Bulunamadı"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        try:
            data = self._read_json_body()
        except Exception as exc:
            self._send_json({"error": f"Geçersiz JSON: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/chat":
            message = str(data.get("message", ""))
            model_key = str(data.get("model", M.DEFAULT_MODEL))
            result = run_model(model_key, message)
            self._send_json(result)
        elif path == "/api/chat-all":
            message = str(data.get("message", ""))
            # Yalnız sohbet modelleri (nexus-video / nexus-3d her mesajda dosya üretirdi)
            chat = M.chat_models() if hasattr(M, "chat_models") else M.MODELS
            results = [run_model(m.key, message) for m in chat]
            self._send_json({"message": message, "results": results})
        elif path == "/api/morph":
            word = str(data.get("word", "")).strip()
            language = str(data.get("language", "auto")).strip() or "auto"
            if not word:
                self._send_json({"error": "Kelime boş olamaz"}, HTTPStatus.BAD_REQUEST)
                return
            self._send_json(analyze_word(word, language=language))
        else:
            self._send_json({"error": "Bulunamadı"}, HTTPStatus.NOT_FOUND)


def get_lan_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"


def main() -> None:
    parser = argparse.ArgumentParser(description="Nexus Web Sunucusu")
    parser.add_argument("--host", default="0.0.0.0", help="Dinlenecek IP (varsayılan: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="Port (varsayılan: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="Tarayıcıyı otomatik açma")
    args = parser.parse_args()

    httpd = ThreadingHTTPServer((args.host, args.port), NexusHandler)
    local_url = f"http://localhost:{args.port}"
    lan_ip = get_lan_ip()
    lan_url = f"http://{lan_ip}:{args.port}"

    print("=" * 56)
    print(f"  NEXUS WEB v{NEXUS_VERSION} — Tüm Modeller Aktif")
    print(f"  Modeller : {', '.join(M.all_keys())}")
    print(f"  Yerel    : {local_url}")
    print(f"  Ağ (LAN) : {lan_url}")
    print("  Durdurmak için Ctrl+C")
    print("=" * 56)

    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(local_url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatılıyor...")
        httpd.server_close()


if __name__ == "__main__":
    main()
