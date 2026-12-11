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
from .models import MODELS, RAM_LIMIT_MB, ModelInfo, get_model, ram_warning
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
    "/morph": "Kelimeyi kök + eklerine ayırır  (örn: /morph evlendirecekler)",
    "/models": "Modelleri listeler ve model değiştirir",
    "/clear": "Ekranı ve sohbet geçmişini temizler",
    "/help": "Bu yardım ekranını gösterir",
    "/exit": "nexus'tan çıkar (/quit, Ctrl+D)",
}


def show_logo() -> None:
    console.print(Text(LOGO, style="bold cyan"))
    console.print(f"  [dim]v{__version__} · yerel (offline) AI programlama asistanı · Ollama[/dim]\n")


def models_table(current: Optional[str] = None) -> Table:
    t = Table(title="Yerel Modeller", border_style="cyan", header_style="bold magenta")
    for col in ("#", "Model", "Parametre", "İndirme", "RAM", "Hız", "Kalite", "Açıklama"):
        t.add_column(col)
    for i, m in enumerate(MODELS, 1):
        ram_style = "red" if m.exceeds_ram_limit else "green"
        mark = " ◀" if m.key == current else ""
        t.add_row(str(i), f"[bold]{m.key}[/bold]{mark}", m.params, f"~{m.disk_mb} MB",
                  f"[{ram_style}]~{m.ram_mb} MB[/{ram_style}]", m.speed, m.quality, m.description)
    return t


def show_ollama_missing(binary_installed: bool) -> None:
    if binary_installed:
        body = ("Ollama kurulu ama servis çalışmıyor.\n\n"
                "Başlatmak için:  [bold]ollama serve[/bold]  (ayrı bir terminalde)")
    else:
        body = ("Ollama bulunamadı. nexus modelleri Ollama ile yerelde çalıştırır.\n\n"
                "[bold]Linux:[/bold]   curl -fsSL https://ollama.com/install.sh | sh\n"
                "[bold]macOS:[/bold]   brew install ollama   (veya https://ollama.com/download)\n"
                "[bold]Windows:[/bold] winget install Ollama.Ollama\n\n"
                "Sonra: [bold]ollama serve[/bold] ve [bold]ollama pull smollm2:135m[/bold]")
    console.print(Panel(body, title="⚠ Ollama gerekli", border_style="yellow"))
    console.print("[dim]Ollama olmadan da /morph komutu çalışır.[/dim]\n")


def _arrow_select(default_index: int = 0) -> Optional[int]:
    """Ok tuşlarıyla seçim; Enter onaylar, 1-4 doğrudan seçer, q/Esc iptal."""
    from prompt_toolkit.application import Application
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout import Layout
    from prompt_toolkit.layout.containers import Window
    from prompt_toolkit.layout.controls import FormattedTextControl

    state = {"i": default_index, "result": None}

    def render():
        lines = [("bold", " Model seç (↑/↓, Enter, 1-4 · q iptal)\n")]
        for n, m in enumerate(MODELS):
            sel = n == state["i"]
            warn = "  ⚠ 512MB+" if m.exceeds_ram_limit else ""
            style = "reverse bold" if sel else ""
            lines.append((style, f" {'❯' if sel else ' '} {n + 1}. {m.key:<18} {m.description}{warn} "))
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

    app = Application(layout=Layout(Window(FormattedTextControl(render), always_hide_cursor=True)),
                      key_bindings=kb, full_screen=False)
    return app.run()


def select_model(current: Optional[str] = None) -> Optional[ModelInfo]:
    console.print(models_table(current))
    default = next((i for i, m in enumerate(MODELS) if m.key == current), 0)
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
        warn = ram_warning(model)
        if warn:
            console.print(f"[yellow]{warn}[/yellow]")
        console.print(f"[green]✓ Seçilen model:[/green] [bold]{model.key}[/bold]\n")
    return model


def show_help() -> None:
    t = Table(show_header=False, box=None, padding=(0, 2))
    for cmd, desc in COMMANDS.items():
        t.add_row(f"[bold cyan]{cmd}[/bold cyan]", desc)
    tips = ("\n[dim]Enter: gönder · Alt+Enter / Esc,Enter: yeni satır · ↑/↓: geçmiş · "
            f"RAM hedefi: {RAM_LIMIT_MB} MB[/dim]")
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
        multiline=True, key_bindings=kb, history=history,
        completer=WordCompleter(list(COMMANDS) + ["/quit"], sentence=True),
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
