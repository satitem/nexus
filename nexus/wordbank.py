"""Sıkıştırılmış Türkçe kelime bankası için tembel (lazy) erişim yardımcıları."""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Dict, Generator, List

_DATA_DIR = Path(__file__).resolve().parent / "data" / "wordbank"


def metadata_path() -> Path:
    return _DATA_DIR / "metadata.json"


def load_metadata() -> Dict[str, object]:
    p = metadata_path()
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def shard_paths() -> List[Path]:
    return sorted(_DATA_DIR.glob("wordbank_*.json.gz"))


def iter_records() -> Generator[Dict[str, str], None, None]:
    """Kayıtları parça parça diskten okur; belleğe toplu yükleme yapmaz."""
    for shard in shard_paths():
        with gzip.open(shard, "rt", encoding="utf-8") as f:
            rows = json.load(f)
        for row in rows:
            yield row


def stats() -> Dict[str, int]:
    m = load_metadata()
    return {
        "kelime": int(m.get("kayıt_sayısı", 0) or 0),
        "kök": int(m.get("benzersiz_kök_sayısı", 0) or 0),
        "parça": int(m.get("parça_sayısı", 0) or 0),
    }
