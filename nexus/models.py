"""Ollama üzerinden yerel model yönetimi.

nexus hiçbir bulut API'si kullanmaz: tüm modeller Ollama ile kullanıcının
bilgisayarında çalışır.
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from typing import Dict, Iterator, List, Optional

try:  # ollama paketi kurulu değilse bile modül import edilebilsin
    import ollama  # type: ignore
except Exception:  # pragma: no cover
    ollama = None  # type: ignore

# Kullanıcının belirlediği bellek bütçesi (MB)
RAM_LIMIT_MB = 512
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")


@dataclass(frozen=True)
class ModelInfo:
    key: str            # Ollama etiketi
    name: str           # Görünen ad
    params: str         # Parametre sayısı
    disk_mb: int        # Yaklaşık indirme boyutu
    ram_mb: int         # Yaklaşık çalışma belleği
    speed: str
    quality: str
    description: str

    @property
    def exceeds_ram_limit(self) -> bool:
        return self.ram_mb > RAM_LIMIT_MB


MODELS: List[ModelInfo] = [
    ModelInfo("smollm2:135m", "SmolLM2 135M", "135M", 270, 300,
              "★★★★★", "★★☆☆☆", "Ultra hafif — 512 MB sınırına rahat sığar"),
    ModelInfo("qwen2:0.5b", "Qwen2 0.5B", "500M", 352, 480,
              "★★★★☆", "★★★☆☆", "Hafif ama yetenekli — çok dilli, Türkçe'yi anlar"),
    ModelInfo("tinyllama:latest", "TinyLlama 1.1B", "1.1B", 638, 800,
              "★★★☆☆", "★★★☆☆", "Dengeli — 512 MB üstü bellek ister"),
    ModelInfo("phi3.5:mini", "Phi-3.5 Mini", "3.8B", 2200, 2800,
              "★★☆☆☆", "★★★★★", "En yetenekli — kod ve akıl yürütmede güçlü (512 MB üstü)"),
]

DEFAULT_MODEL = MODELS[0].key

# Düşük bellek için çalışma seçenekleri: az iş parçacığı, küçük batch.
# num_ctx, sistem promptunun uzunluğuna göre ChatSession içinde hesaplanır.
LOW_MEM_OPTIONS: Dict[str, object] = {
    "num_thread": max(1, min(2, os.cpu_count() or 1)),
    "num_batch": 128,
    "temperature": 0.4,
}
REPLY_TOKEN_BUDGET = 2048  # sohbet geçmişi + yanıt için ayrılan token


def context_size_for(prompt: str) -> int:
    """Sistem promptu + sohbet bütçesini karşılayan en küçük 2'nin kuvveti."""
    need = len(prompt) * 10 // 35 + REPLY_TOKEN_BUDGET  # ~3.5 karakter/token
    size = 2048
    while size < need:
        size *= 2
    return size


def get_model(key_or_index: str) -> Optional[ModelInfo]:
    """'2', 'qwen2:0.5b' veya 'qwen2' gibi girdilerden modeli bulur."""
    s = str(key_or_index).strip().lower()
    if s.isdigit():
        i = int(s) - 1
        return MODELS[i] if 0 <= i < len(MODELS) else None
    for m in MODELS:
        if s in (m.key, m.key.split(":")[0], m.name.lower()):
            return m
    return None


def ram_warning(model: ModelInfo) -> Optional[str]:
    if not model.exceeds_ram_limit:
        return None
    return (f"⚠  {model.name} yaklaşık {model.ram_mb} MB RAM kullanır; "
            f"{RAM_LIMIT_MB} MB sınırını aşar. Sistem yavaşlayabilir.")


def ollama_binary_installed() -> bool:
    return shutil.which("ollama") is not None


def ollama_running() -> bool:
    if ollama is None:
        return False
    try:
        ollama.list()
        return True
    except Exception:
        return False


def installed_models() -> List[str]:
    """Yerelde indirilmiş model etiketleri."""
    if ollama is None:
        return []
    try:
        resp = ollama.list()
    except Exception:
        return []
    items = resp.get("models", []) if isinstance(resp, dict) else getattr(resp, "models", [])
    names = []
    for it in items or []:
        name = (it.get("model") or it.get("name")) if isinstance(it, dict) else (
            getattr(it, "model", None) or getattr(it, "name", None))
        if name:
            names.append(name)
    return names


def is_model_installed(key: str) -> bool:
    names = installed_models()
    base = key if ":" in key else key + ":latest"
    return key in names or base in names


def pull_model(key: str) -> Iterator[dict]:
    """Modeli indirir; ilerleme sözlükleri üretir (status, completed, total)."""
    if ollama is None:
        raise RuntimeError("ollama Python paketi kurulu değil: pip install ollama")
    for part in ollama.pull(key, stream=True):
        if not isinstance(part, dict):
            part = {k: getattr(part, k, None) for k in ("status", "completed", "total")}
        yield part


def _chunk_text(chunk) -> str:
    if isinstance(chunk, dict):
        return (chunk.get("message") or {}).get("content", "") or ""
    msg = getattr(chunk, "message", None)
    return getattr(msg, "content", "") or ""


class ChatSession:
    """Bir model ile sohbet geçmişini tutan oturum."""

    def __init__(self, model_key: str, system_prompt: str, max_history: int = 12):
        self.model_key = model_key
        self.system_prompt = system_prompt
        self.max_history = max_history  # bellek için geçmişi kısa tut
        self.history: List[Dict[str, str]] = []
        self.options = dict(LOW_MEM_OPTIONS, num_ctx=context_size_for(system_prompt))

    def reset(self) -> None:
        self.history.clear()

    def _messages(self) -> List[Dict[str, str]]:
        return [{"role": "system", "content": self.system_prompt}] + self.history[-self.max_history:]

    def stream(self, user_text: str) -> Iterator[str]:
        """Kullanıcı mesajını gönderir, yanıtı parça parça üretir."""
        if ollama is None:
            raise RuntimeError("ollama Python paketi kurulu değil: pip install ollama")
        self.history.append({"role": "user", "content": user_text})
        reply = []
        try:
            for chunk in ollama.chat(model=self.model_key, messages=self._messages(),
                                     stream=True, options=self.options):
                text = _chunk_text(chunk)
                if text:
                    reply.append(text)
                    yield text
        except Exception:
            self.history.pop()  # başarısız mesajı geçmişte bırakma
            raise
        self.history.append({"role": "assistant", "content": "".join(reply)})
