"""nexus giriş noktası: `nexus` komutu."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import __version__
from . import models as M
from . import ui
from . import web as W
from .answer import AnswerEngine, search_with_profile, try_math, try_percent

# Yerel bilgi tabanında "gerçek anahtar eşleşmesi" sayılan alt sınır.
# Sadece gövde kelimesi örtüşmesi 0.6 puan verir; anahtar eşleşmesi 3.0 ve üstü.
_STRONG_MATCH = 3.0

_SMALL_TALK = {
    'merhaba', 'selam', 'selamlar', 'hey', 'hi', 'hello', 'gunaydin',
    'iyi aksamlar', 'iyi geceler', 'tesekkurler', 'tesekkur ederim', 'sagol',
    'eyvallah', 'thanks', 'thank you', 'evet', 'tamam', 'olur', 'peki', 'ok',
    'okay', 'hayir', 'yok', 'olmaz', 'no', 'gorusuruz', 'hosca kal', 'bye',
    'exit', 'cikis', 'nasilsin', 'naber', 'ne haber', 'iyi misin',
}

_FOLD = str.maketrans('çğıöşüâîû', 'cgiosuaiu')


def _fold(text: str) -> str:
    return (text or '').lower().translate(_FOLD)


def _local_strong(text: str) -> bool:
    """Yerel bilgi tabanında güçlü (anahtar) eşleşme var mı?"""
    try:
        hits = search_with_profile(text, limit=1, code_bias=False)
    except Exception:
        return False
    return bool(hits) and hits[0][0] >= _STRONG_MATCH


def _needs_web(text: str) -> bool:
    """Bu girdi web'e sorulmalı mı? Selamlama, aritmetik ve kısa girdiler hariç."""
    t = (text or '').strip()
    if len(t) < 4:
        return False
    if _fold(t).strip(' !?.,') in _SMALL_TALK:
        return False
    try:
        if try_percent(t) or try_math(t):
            return False
    except Exception:
        pass
    return True


def _ask_web(text: str, note: str) -> Optional[str]:
    """Web'e sorar; bulursa gösterilecek Markdown'ı döner, bulamazsa None."""
    ui.console.print('[dim]%s[/dim]' % note)
    try:
        found = W.lookup(text)
    except Exception as exc:
        ui.console.print('[yellow]Web katmanı hata verdi: %s[/yellow]' % exc)
        return None
    if found is None:
        err = W.last_error()
        detail = ' (hata: %s)' % err if err else ''
        ui.console.print('[dim]Web’den sonuç gelmedi%s — yerel motorla devam ediyorum.[/dim]\n' % detail)
        return None
    return W.render(found)


def chat_loop(model: M.NexusModel, web_enabled: bool = True) -> None:
    engine = AnswerEngine(profile=model)
    try:
        prompt = ui.make_prompt_session() if sys.stdin.isatty() else None
    except Exception:
        prompt = None

    ui.console.print('[dim]Yardım için /help · çıkmak için /exit[/dim]\n')
    if web_enabled:
        ui.console.print('[dim]Web katmanı açık: yerel kayıtta olmayan sorular internete '
                         'sorulur (/web off kapatır, /web test bağlantıyı dener)[/dim]\n')

    while True:
        try:
            text = ui.read_input(prompt, model.key).strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not text:
            continue

        if text.startswith('/'):
            cmd, *args = text.split()
            cmd = cmd.lower()
            arg = args[0].lower() if args else ''

            if cmd in ('/exit', '/quit'):
                break
            elif cmd == '/help':
                ui.show_help()
            elif cmd == '/morph':
                ui.show_morph(args)
            elif cmd == '/clear':
                ui.console.clear()
                ui.show_logo()
            elif cmd == '/models':
                new_model = ui.select_model(model.key)
                if new_model:
                    model = new_model
                    engine = AnswerEngine(profile=model)
                    ui.console.print('[green]✓ Aktif model:[/green] [bold]%s[/bold]\n' % model.key)
            elif cmd == '/web':
                if arg in ('test', 'dene', 'durum'):
                    ui.console.print('[cyan]Web bağlantı testi:[/cyan]')
                    ui.console.print(W.probe())
                    ui.console.print()
                    continue
                if arg in ('on', 'aç', 'ac', '1'):
                    web_enabled = True
                elif arg in ('off', 'kapat', '0'):
                    web_enabled = False
                state = 'açık' if web_enabled else 'kapalı'
                ui.console.print('[cyan]Web katmanı %s.[/cyan] Kullanım: /web on · /web off · '
                                 '/web test\n' % state)
            else:
                ui.console.print('[yellow]Bilinmeyen komut: %s — /help yazın[/yellow]' % cmd)
            continue

        if web_enabled and _needs_web(text) and not _local_strong(text):
            rendered = _ask_web(text, 'Yerel kayıtta güçlü eşleşme yok — web’e soruyorum…')
            if rendered:
                ui.console.print()
                ui.console.print(ui.Markdown(rendered))
                ui.console.print()
                engine.history.append((text, rendered))
                continue

        try:
            reply = ui.stream_reply(engine.stream(text))
        except KeyboardInterrupt:
            ui.console.print('\n[dim](yanıt durduruldu)[/dim]')
            continue

        if web_enabled and W.is_miss(reply):
            rendered = _ask_web(text, 'Bilgi tabanımda yok — web’e bakıyorum…')
            if rendered:
                ui.console.print()
                ui.console.print(ui.Markdown(rendered))
                ui.console.print()

    ui.console.print('[cyan]Görüşmek üzere![/cyan]')


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog='nexus',
                                description='Yerel terminal AI asistanı (isteğe bağlı web katmanı)')
    p.add_argument('-m', '--model', help='Model adı veya numarası (1-4)')
    p.add_argument('--morph', nargs='+', metavar='KELIME', help='Morfem analizi yap ve çık')
    p.add_argument('--list', action='store_true', help='Modelleri listele ve çık')
    p.add_argument('--no-web', action='store_true', help='Web katmanını kapat (tamamen offline)')
    p.add_argument('-v', '--version', action='version', version='nexus %s' % __version__)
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
        ui.console.print('[yellow]Bilinmeyen model: %s[/yellow]' % args.model)

    if model is None:
        model = ui.select_model()

    if model is None:
        model = M.default_model()
        ui.console.print('[dim]Varsayılan model seçildi: %s[/dim]\n' % model.key)

    chat_loop(model, web_enabled=not args.no_web)
    return 0


if __name__ == '__main__':
    sys.exit(main())
