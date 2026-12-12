"""Rich + prompt_toolkit tabanlı terminal arayüzü bileşenleri."""

from __future__ import annotations

import os
import sys
from typing import List, Optional

from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from . import __version__
from .models import MODELS, NexusModel, get_model, ram_note
from .morphology import analyze

console = Console()

LOGO = r"""
 ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
 ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
 ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
 ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
 ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
 ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝"""

COMMANDS = {
    "/calistir": "Son üretilen kodu bu bilgisayarda çalıştırır (/run · -y onaysız)",
    "/diller": "35 programlama dilini ve kurulu derleyicileri listeler (/langs)",
    "/video": "Metinden video üretir: /video gün batımında tekne (MP4; \"gif\" yazarsan GIF de)",
    "/3d": "Metinden 3B model üretir: /3d bir masa ve dört sandalye (OBJ, STL, glTF, HTML)",
    "/muzik": "Makam ve usulle şarkı besteler: /muzik hicaz aksak hüzünlü (MP3/WAV, MIDI, güfte)",
    "/foto": "Fotoğraf üretir (kendi sinir ağı, 32×32 → 256×256 PNG): /foto kedi (/resim)",
    "/sayfa": "Tek dosyalık web sayfası üretir: /sayfa portföy sitesi (/page)",
    "/ac": "Son üretilen dosyayı açar (sayfa, 3B görüntüleyici, video, şarkı, fotoğraf) (/open)",
    "/web": "Webde arar: /web <sorgu> · otomatik web katmanı: /web on | off · bağlantı: /web test",
    "/oku": "Bir web sayfasını okuyup özetler: /oku https://ornek.com (/read)",
    "/sozluk": "Sözlükte arar (60 bin temel + 500 bin ek kelime): /sozluk kitap (/vocab)",
    "/viki": "Yerel Türkçe Vikipedi'de arar (internetsiz): /viki Ankara (/wiki)",
    "/morph": "Kelimeyi kök + eklerine ayırır  (örn: /morph evlendirecekler)",
    "/sinir": "Sinir ağları: durum · /sinir yaz <metin> · /sinir eşle <kelimeler> (/neural)",
    "/models": "Modelleri listeler ve model değiştirir (8 model)",
    "/clear": "Ekranı ve sohbet geçmişini temizler",
    "/help": "Bu yardım ekranını gösterir",
    "/exit": "nexus'tan çıkar (/quit, Ctrl+D)",
}

ALIASES = {"/neural": "/sinir", "/run": "/calistir", "/langs": "/diller", "/page": "/sayfa", "/open": "/ac",
           "/read": "/oku", "/vocab": "/sozluk", "/wiki": "/viki", "/vikipedi": "/viki", "/quit": "/exit",
           "/yardim": "/help", "/modeller": "/models", "/temizle": "/clear", "/cikis": "/exit",
           "/müzik": "/muzik", "/music": "/muzik", "/sarki": "/muzik", "/şarkı": "/muzik", "/song": "/muzik",
           "/fotograf": "/foto", "/fotoğraf": "/foto", "/photo": "/foto", "/resim": "/foto"}


def show_logo() -> None:
    console.print(Text(LOGO, style="bold cyan"))
    console.print(f"  [dim]v{__version__} · yerel AI asistanı · kendi motor · 35 dil · nexus-video · nexus-3d · nexus-musix · nexus-foto[/dim]\n")


def models_table(current: Optional[str] = None) -> Table:
    t = Table(title="nexus Modelleri", border_style="cyan", header_style="bold magenta")
    for col in ("#", "Model", "Tür", "Alt sistemler", "RAM", "Hız", "Derinlik"):
        t.add_column(col)
    for i, m in enumerate(MODELS, 1):
        mark = " ◀" if m.key == current else ""
        t.add_row(
            str(i),
            f"[bold]{m.display}[/bold]{mark}",
            m.kind_label,
            m.subsystems,
            f"~{m.ram_mb} MB",
            m.speed,
            m.depth,
        )
    return t


def _arrow_select(default_index: int = 0) -> Optional[int]:
    """Ok tuşlarıyla seçim; Enter onaylar, 1-4 doğrudan seçer, q/Esc iptal."""
    from prompt_toolkit.application import Application
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout import Layout
    from prompt_toolkit.layout.containers import Window
    from prompt_toolkit.layout.controls import FormattedTextControl

    state = {"i": default_index}

    def render():
        lines = [("bold", f" Model seç (↑/↓, Enter, 1-{len(MODELS)} · q iptal)\n")]
        for n, m in enumerate(MODELS):
            sel = n == state["i"]
            style = "reverse bold" if sel else ""
            lines.append((style, f" {'❯' if sel else ' '} {n + 1}. {m.display:<15} {m.tagline} "))
            lines.append(("", "\n"))
        return lines

    kb = KeyBindings()

    @kb.add("up")
    def _(e):
        state["i"] = (state["i"] - 1) % len(MODELS)

    @kb.add("down")
    def _(e):
        state["i"] = (state["i"] + 1) % len(MODELS)

    @kb.add("enter")
    def _(e):
        e.app.exit(result=state["i"])

    for d in range(1, len(MODELS) + 1):
        @kb.add(str(d))
        def _(e, d=d):
            e.app.exit(result=d - 1)

    @kb.add("q")
    @kb.add("escape")
    @kb.add("c-c")
    def _(e):
        e.app.exit(result=None)

    app = Application(
        layout=Layout(Window(FormattedTextControl(render), always_hide_cursor=True)),
        key_bindings=kb,
        full_screen=False,
    )
    return app.run()


def select_model(current: Optional[str] = None) -> Optional[NexusModel]:
    console.print(models_table(current))
    default = next((i for i, m in enumerate(MODELS) if m.key == current), 1) - 1

    if sys.stdin.isatty() and sys.stdout.isatty():
        try:
            idx = _arrow_select(default)
        except Exception:
            idx = None
        model = MODELS[idx] if idx is not None else None
    else:
        choice = input(f"Model numarası [1-{len(MODELS)}] (varsayılan {default + 1}): ").strip()
        model = get_model(choice or str(default + 1))

    if model:
        console.print(f"[green]✓ Seçilen model:[/green] [bold]{model.display}[/bold]")
        console.print(f"[dim]{ram_note(model)}[/dim]\n")

    return model


def show_help() -> None:
    t = Table(show_header=False, box=None, padding=(0, 2))
    for cmd, desc in COMMANDS.items():
        t.add_row(f"[bold cyan]{cmd}[/bold cyan]", desc)
    tips = "\n[dim]Enter: gönder · Alt+Enter / Esc,Enter: yeni satır · ↑/↓: geçmiş[/dim]"
    console.print(Panel.fit(t, title="Komutlar", border_style="cyan", subtitle="nexus"))
    console.print(tips)


def show_morph(words: List[str]) -> None:
    if not words:
        console.print("[yellow]Kullanım: /morph <kelime> [kelime ...][/yellow]")
        return
    for w in words:
        r = analyze(w)
        colors = {"root": "bold green", "prefix": "magenta", "suffix": "cyan", "infix": "yellow"}
        seg = Text()
        for i, m in enumerate(r.morphemes):
            if i:
                seg.append(" + ", style="dim")
            seg.append(m.surface, style=colors.get(m.kind, ""))
        t = Table(show_header=True, header_style="bold", box=None, padding=(0, 2))
        t.add_column("Morfem")
        t.add_column("Tür")
        t.add_column("Açıklama")
        for m in r.morphemes:
            t.add_row(Text(m.surface, style=colors.get(m.kind, "")), m.label, m.description)
        lang = "Türkçe" if r.language == "tr" else "İngilizce"
        body = Text.assemble((r.word, "bold"), " → ", seg, "\n", (f"({r.labels})", "dim"))
        console.print(Panel(body, title=f"/morph · {lang}", border_style="green"))
        console.print(t)
        for note in r.notes:
            console.print(f"  [dim]• {note}[/dim]")
        console.print()


def make_prompt_session():
    from prompt_toolkit import PromptSession
    from prompt_toolkit.completion import WordCompleter
    from prompt_toolkit.history import FileHistory
    from prompt_toolkit.key_binding import KeyBindings

    kb = KeyBindings()

    @kb.add("escape", "enter")
    def _(event):
        event.current_buffer.insert_text("\n")

    @kb.add("enter")
    def _(event):
        event.current_buffer.validate_and_handle()

    hist_path = os.path.join(os.path.expanduser("~"), ".nexus_history")
    try:
        history = FileHistory(hist_path)
    except OSError:
        history = None

    return PromptSession(
        multiline=True,
        key_bindings=kb,
        history=history,
        completer=WordCompleter(list(COMMANDS) + list(ALIASES), sentence=True),
        prompt_continuation=lambda width, n, soft: "… ".rjust(width),
    )


def read_input(session, model_key: str) -> str:
    if session is None:
        return input(f"[{model_key}] › ")
    from prompt_toolkit.formatted_text import HTML
    return session.prompt(HTML(f"<ansicyan><b>nexus</b></ansicyan> <ansigray>({model_key})</ansigray> <b>›</b> "))


def stream_reply(chunks) -> str:
    """Akan yanıtı Markdown (kod blokları Pygments ile renklendirilir) olarak gösterir."""
    text = ""
    console.print("[bold magenta]nexus[/bold magenta] [dim]›[/dim]")
    with Live(Text("düşünüyor…", style="dim"), console=console, refresh_per_second=8,
              vertical_overflow="visible") as live:
        for chunk in chunks:
            text += chunk
            live.update(Markdown(text, code_theme="monokai"))
    console.print()
    return text


# ---------------------------------------------------------------------- v1.5.0 yanıt gösterimi
_KIND_NAMES = {"code": "Kod", "3d": "3B model", "web": "Web sayfası", "video": "Video", "audio": "Şarkı",
               "image": "Fotoğraf", "file": "Dosya"}
_FILE_NAMES = {"html": "HTML", "gif": "GIF", "mp4": "MP4", "png": "PNG", "obj": "OBJ", "mtl": "MTL",
               "stl": "STL", "gltf": "glTF", "frames": "Kareler", "mp3": "MP3", "wav": "WAV", "mid": "MIDI",
               "lrc": "Güfte (.lrc)", "txt": "Güfte + nota",
               **{"png%d" % i: "PNG %d" % i for i in range(1, 10)}}


def show_reply(reply) -> None:
    """Reply'yi Markdown olarak, ürettiği dosyaları da tablo olarak gösterir."""
    console.print("[bold magenta]nexus[/bold magenta] [dim]›[/dim]")
    console.print(Markdown(reply.text or "", code_theme="monokai"))
    rows = []
    for art in getattr(reply, "artifacts", []) or []:
        for k, p in (art.files or {}).items():
            if str(p) not in (reply.text or ""):      # metinde zaten yazılı yolları tekrar etme
                rows.append((_KIND_NAMES.get(art.kind, art.kind), _FILE_NAMES.get(k, k), str(p)))
    if rows:
        t = Table(show_header=True, header_style="bold", box=None, padding=(0, 2))
        t.add_column("Çıktı")
        t.add_column("Biçim")
        t.add_column("Dosya")
        for kind, fmt, path in rows:
            uri = path
            try:
                from pathlib import Path as _P
                uri = _P(path).resolve().as_uri()
            except Exception:
                pass
            t.add_row(kind, fmt, Text(path, style=f"link {uri}"))
        console.print(t)
        console.print("[dim]Açmak için /ac[/dim]")
    console.print()


class ProgressLine:
    """Video gibi uzun işler için tek satırlık ilerleme göstergesi (çağrılabilir)."""

    def __init__(self, label: str = "video", unit: str = "kare") -> None:
        self.label = label
        self.unit = unit

    def __call__(self, i: int, n: int) -> None:
        width = 24
        fill = int(width * i / max(1, n))
        f = console.file
        f.write(f"\r  {self.label}: [{'#' * fill}{'.' * (width - fill)}] {i}/{n} {self.unit}")
        if i >= n:
            f.write("\n")
        f.flush()
