"""nexus giriş noktası: `nexus` komutu."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import __version__
from . import models as M
from . import ui
from .answer import AnswerEngine


def chat_loop(model: M.NexusModel) -> None:
    engine = AnswerEngine(profile=model)
    try:
        prompt = ui.make_prompt_session() if sys.stdin.isatty() else None
    except Exception:
        prompt = None

    ui.console.print("[dim]Yardım için /help · çıkmak için /exit[/dim]\n")

    while True:
        try:
            text = ui.read_input(prompt, model.key).strip()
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
                ui.show_logo()
            elif cmd == "/models":
                new_model = ui.select_model(model.key)
                if new_model:
                    model = new_model
                    engine = AnswerEngine(profile=model)
                    ui.console.print(f"[green]✓ Aktif model:[/green] [bold]{model.key}[/bold]\n")
            else:
                ui.console.print(f"[yellow]Bilinmeyen komut: {cmd} — /help yazın[/yellow]")
            continue

        try:
            ui.stream_reply(engine.stream(text))
        except KeyboardInterrupt:
            ui.console.print("\n[dim](yanıt durduruldu)[/dim]")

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

    model = M.get_model(args.model) if args.model else None
    if args.model and not model:
        ui.console.print(f"[yellow]Bilinmeyen model: {args.model}[/yellow]")

    if model is None:
        model = ui.select_model()

    if model is None:
        model = M.default_model()
        ui.console.print(f"[dim]Varsayılan model seçildi: {model.key}[/dim]\n")

    chat_loop(model)
    return 0


if __name__ == "__main__":
    sys.exit(main())
