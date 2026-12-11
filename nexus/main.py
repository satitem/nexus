"""nexus giriş noktası: `nexus` komutu."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import __version__
from . import models as M
from . import ui
from .answer import AnswerEngine
from .knowledge import get_system_prompt


def ensure_model(model: M.ModelInfo) -> bool:
    """Model yerelde yoksa indirmeyi önerir."""
    if M.is_model_installed(model.key):
        return True
    ans = input(f"{model.key} yüklü değil (~{model.disk_mb} MB). Şimdi indirilsin mi? [E/h]: ")
    if ans.strip().lower() in ("h", "n", "hayır", "no"):
        ui.console.print(f"[dim]Elle indirmek için: ollama pull {model.key}[/dim]")
        return False
    from rich.progress import BarColumn, DownloadColumn, Progress, TextColumn
    try:
        with Progress(TextColumn("{task.description}"), BarColumn(), DownloadColumn(),
                      console=ui.console) as prog:
            task = prog.add_task(f"İndiriliyor {model.key}", total=None)
            for part in M.pull_model(model.key):
                total, done = part.get("total"), part.get("completed")
                if total:
                    prog.update(task, total=total, completed=done or 0)
                prog.update(task, description=str(part.get("status") or "")[:40])
    except Exception as e:  # ağ hatası vb.
        ui.console.print(f"[red]İndirme başarısız: {e}[/red]")
        return False
    ui.console.print(f"[green]✓ {model.key} hazır.[/green]")
    return True


def chat_loop(model: Optional[M.ModelInfo], ollama_ok: bool) -> None:
    session_chat = M.ChatSession(model.key, get_system_prompt()) if model else None
    engine = AnswerEngine()  # her durumda cevap veren yerel motor
    try:
        prompt = ui.make_prompt_session() if sys.stdin.isatty() else None
    except Exception:
        prompt = None
    ui.console.print("[dim]Yardım için /help · çıkmak için /exit[/dim]\n")

    while True:
        try:
            text = ui.read_input(prompt, model.key if model else "morph-only").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text.startswith("/"):
            cmd, *args = text.split()
            cmd = cmd.lower()
            if cmd in ("/exit", "/quit"):
                break
            elif cmd == "/help":
                ui.show_help()
            elif cmd == "/morph":
                ui.show_morph(args)
            elif cmd == "/clear":
                ui.console.clear()
                if session_chat:
                    session_chat.reset()
                ui.show_logo()
            elif cmd == "/models":
                if not ollama_ok:
                    ui.console.print(ui.models_table())
                    ui.console.print("[yellow]Ollama çalışmıyor; model seçilemez.[/yellow]")
                    continue
                new = ui.select_model(model.key if model else None)
                if new and ensure_model(new):
                    model = new
                    session_chat = M.ChatSession(model.key, get_system_prompt())
            else:
                ui.console.print(f"[yellow]Bilinmeyen komut: {cmd} — /help yazın[/yellow]")
            continue
        if not session_chat:
            # Ollama yok / model seçilmedi: yerel motor yine de cevap verir
            try:
                ui.stream_reply(engine.stream(text))
            except KeyboardInterrupt:
                ui.console.print("\n[dim](yanıt durduruldu)[/dim]")
            continue
        try:
            ui.stream_reply(session_chat.stream(text))
        except KeyboardInterrupt:
            ui.console.print("\n[dim](yanıt durduruldu)[/dim]")
        except Exception as e:
            # model çökerse sessiz kalma: yerel motora düş
            ui.console.print(f"[yellow]Model hatası ({e}); yerel motora geçildi.[/yellow]")
            try:
                ui.stream_reply(engine.stream(text))
            except Exception:
                ui.console.print("[red]Yerel motor da cevap veremedi.[/red]")
    ui.console.print("[cyan]Görüşmek üzere! 👋[/cyan]")


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="nexus", description="Yerel (offline) terminal AI asistanı")
    p.add_argument("-m", "--model", help="Model adı veya numarası (1-4)")
    p.add_argument("--morph", nargs="+", metavar="KELIME", help="Morfem analizi yap ve çık")
    p.add_argument("--list", action="store_true", help="Modelleri listele ve çık")
    p.add_argument("-v", "--version", action="version", version=f"nexus {__version__}")
    args = p.parse_args(argv)

    if args.morph:
        ui.show_morph(args.morph)
        return 0
    if args.list:
        ui.console.print(ui.models_table())
        return 0

    ui.show_logo()
    ollama_ok = M.ollama_running()
    model = None
    if not ollama_ok:
        ui.show_ollama_missing(M.ollama_binary_installed())
    else:
        model = M.get_model(args.model) if args.model else None
        if args.model and not model:
            ui.console.print(f"[yellow]Bilinmeyen model: {args.model}[/yellow]")
        if model is None:
            model = ui.select_model()
            if model is None:
                ui.console.print("[dim]Model seçilmedi — yerel motor modunda devam ediliyor.[/dim]")
        if not ensure_model(model):
            model = None
    chat_loop(model, ollama_ok)
    return 0


if __name__ == "__main__":
    sys.exit(main())
