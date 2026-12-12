"""nexus giriş noktası: `nexus` komutu (terminal sohbeti + tek seferlik komutlar)."""

from __future__ import annotations

import argparse
import os
import sys
import webbrowser
from pathlib import Path
from typing import List, Optional

from . import __version__
from . import models as M
from . import ui
from . import web as W
from .answer import AnswerEngine
from .artifacts import Reply

# Yerel motor bu ifadelerle "bilmiyorum" der; web katmanı açıksa soru web'e sorulur (1.4.2+).
_LOCAL_MISS = ("hazır bir kaydım yok", "hazir bir kaydim yok", "hazır tanım kaydım yok")


def _utf8_console() -> None:
    """Windows konsolu cp1254 olabilir: Türkçe ve simgeler bozulmasın."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


# ---------------------------------------------------------------------- yardımcılar
def _skill(name: str):
    from . import skills
    mod = skills.load(name)
    if mod is None:
        ui.console.print(f"[red]{name} becerisi yüklenemedi:[/red] {skills.errors().get(name, '')}")
    return mod


def _forced(engine: AnswerEngine, flag: str, mod, text: str) -> Optional[Reply]:
    """Beceriyi (video/3d/sayfa) mesajı istek sayarak çağırır."""
    old = engine.state.get(flag)
    engine.state[flag] = True
    try:
        return mod.handle(text, engine.state)
    finally:
        engine.state[flag] = old


def _offline() -> bool:
    return os.environ.get("NEXUS_OFFLINE", "").strip().lower() in ("1", "true", "evet", "yes")


def _is_local_miss(reply: Reply) -> bool:
    if reply.source != "engine":
        return False
    try:
        if W.is_miss(reply.text):
            return True
    except Exception:
        pass
    return any(m in (reply.text or "") for m in _LOCAL_MISS)


def _ask_web(text: str, note: str) -> Optional[str]:
    """Otomatik web katmanı (web.py): bulursa gösterilecek Markdown'ı döner, bulamazsa None."""
    ui.console.print("[dim]%s[/dim]" % note)
    try:
        found = W.lookup(text)
    except Exception as exc:
        ui.console.print("[yellow]Web katmanı hata verdi: %s[/yellow]" % exc)
        return None
    if found is None:
        err = W.last_error()
        detail = " (hata: %s)" % err if err else ""
        ui.console.print("[dim]Web’den sonuç gelmedi%s — yerel cevapla devam ediyorum.[/dim]\n" % detail)
        return None
    return W.render(found)


def _last_path(engine: AnswerEngine) -> Optional[str]:
    r = engine.last_reply
    if r is not None:
        for art in reversed(r.artifacts or []):
            files = art.files or {}
            for key in ("html", "mp4", "gif", "mp3", "wav", "png"):
                if files.get(key):
                    return files[key]
            if art.path:
                return art.path
    for key in ("webgen.last", "3d.last", "video.last", "music.last", "photo.last"):
        if engine.state.get(key):
            return engine.state[key]
    return None


def open_path(path: str) -> bool:
    """Dosyayı varsayılan uygulamayla (HTML'yi tarayıcıda) açar."""
    p = Path(path)
    if not p.exists():
        return False
    try:
        if p.suffix.lower() in (".html", ".htm"):
            return bool(webbrowser.open(p.resolve().as_uri()))
        if hasattr(os, "startfile"):
            os.startfile(str(p))          # type: ignore[attr-defined]
            return True
        return bool(webbrowser.open(p.resolve().as_uri()))
    except Exception:
        return False


# ---------------------------------------------------------------------- komutlar
def handle_command(text: str, engine: AnswerEngine, model: M.NexusModel, prompt) -> Optional[str]:
    """Eğik çizgili komutu işler. Dönüş: "exit", "model:<anahtar>" ya da None."""
    cmd, _, rest = text.partition(" ")
    cmd = ui.ALIASES.get(cmd.lower(), cmd.lower())
    rest = rest.strip()
    if cmd == "/exit":
        return "exit"
    if cmd == "/help":
        ui.show_help()
    elif cmd == "/morph":
        ui.show_morph(rest.split())
    elif cmd == "/clear":
        ui.console.clear()
        ui.show_logo()
        engine.history.clear()
    elif cmd == "/models":
        new_model = ui.select_model(model.key)
        if new_model:
            return "model:" + new_model.key
    elif cmd == "/calistir":
        cg = _skill("codegen")
        if cg is None:
            return None
        last = engine.state.get("codegen.last")
        if not last:
            ui.console.print("[yellow]Çalıştırılacak kod yok.[/yellow] Önce kod iste: \"python'da fibonacci yaz\"")
            return None
        if "-y" not in rest.split():
            if not sys.stdin.isatty():
                ui.console.print("[yellow]Onay için etkileşimli terminal gerekli; `/calistir -y` yaz.[/yellow]")
                return None
            ans = input(f"Kod ({last.get('lang')}) bu bilgisayarda çalıştırılacak. Devam? [e/H] ").strip().lower()
            if ans not in ("e", "evet", "y", "yes"):
                ui.console.print("[dim]İptal edildi.[/dim]")
                return None
        with ui.console.status("çalıştırılıyor…"):
            reply = cg.run_last(engine.state)
        ui.show_reply(reply)
    elif cmd == "/diller":
        cg = _skill("codegen")
        if cg is not None:
            from . import runner
            with ui.console.status("kurulu derleyiciler aranıyor…"):
                tc = runner.available_languages()
            ui.show_reply(Reply(cg.language_table(tc), source="codegen"))
    elif cmd in ("/video", "/3d", "/sayfa", "/muzik", "/foto"):
        if not rest:
            ui.console.print(f"[yellow]Kullanım: {cmd} <istek>[/yellow]")
            return None
        name, flag = {"/video": ("video", "video.force"), "/3d": ("three_d", "3d.force"),
                      "/sayfa": ("webgen", "webgen.force"), "/muzik": ("music", "music.force"),
                      "/foto": ("photo", "photo.force")}[cmd]
        mod = _skill(name)
        if mod is None:
            return None
        if name in ("video", "music", "photo"):
            engine.state[name + ".progress"] = {"video": lambda: ui.ProgressLine("video"),
                                                "music": lambda: ui.ProgressLine("şarkı", "adım"),
                                                "photo": lambda: ui.ProgressLine("fotoğraf", "piksel")}[name]()
        try:
            if name in ("video", "music", "photo"):
                reply = _forced(engine, flag, mod, rest)
            else:
                with ui.console.status("üretiliyor…"):
                    reply = _forced(engine, flag, mod, rest)
        finally:
            engine.state.pop("video.progress", None)
            engine.state.pop("music.progress", None)
            engine.state.pop("photo.progress", None)
        if reply is None:
            ui.console.print("[yellow]Bu istemden bir çıktı üretemedim.[/yellow]")
        else:
            engine.last_reply = reply
            ui.show_reply(reply)
    elif cmd == "/ac":
        path = rest or _last_path(engine)
        if not path:
            ui.console.print("[yellow]Açılacak dosya yok.[/yellow] Önce bir sayfa, 3B model, video, şarkı ya da fotoğraf üret.")
        elif open_path(path):
            ui.console.print(f"[green]Açıldı:[/green] {path}")
        else:
            ui.console.print(f"[red]Açılamadı:[/red] {path}")
    elif cmd == "/web":
        wa = _skill("webaccess")
        if wa is None:
            return None
        low = rest.lower()
        if low in ("test", "dene"):
            ui.console.print("[cyan]Web bağlantı testi:[/cyan]")
            ui.console.print(W.probe())
            ui.console.print()
            return None
        if low in ("", "durum", "status"):
            auto = "açık" if engine.state.get("web.auto") else "kapalı"
            ui.console.print(f"Otomatik web katmanı: {auto} · " + wa.status(engine.state))
            ui.console.print("[dim]Kullanım: /web on · /web off · /web test · /web <sorgu>[/dim]")
            return None
        if low in ("ac", "aç", "on", "1"):
            if _offline():
                ui.console.print("[yellow]--no-web / --offline ile başlatıldı; web açılamaz.[/yellow]")
                return None
            wa.set_enabled(engine.state, True)
            engine.state["web.auto"] = True
            ui.console.print("[green]Web katmanı açık:[/green] yerel kayıtta olmayan sorular internete sorulur.")
            return None
        if low in ("kapat", "off", "0"):
            wa.set_enabled(engine.state, False)
            engine.state["web.auto"] = False
            ui.console.print("[yellow]Web katmanı kapalı (tamamen çevrimdışı).[/yellow]")
            return None
        with ui.console.status("webde aranıyor…"):
            reply = wa.handle("internette ara: " + rest, engine.state)
        ui.show_reply(reply or Reply("Arama yapılamadı.", source="web"))
    elif cmd == "/oku":
        wa = _skill("webaccess")
        if wa is None:
            return None
        if not rest:
            ui.console.print("[yellow]Kullanım: /oku <adres>[/yellow]")
            return None
        with ui.console.status("sayfa okunuyor…"):
            reply = wa.handle(rest + " özetle", engine.state)
        ui.show_reply(reply or Reply("Sayfa okunamadı.", source="web"))
    elif cmd == "/viki":
        from . import wiki
        if not rest:
            ui.console.print("[yellow]Kullanım: /viki <konu>[/yellow]")
            return None
        if not wiki.available():
            ui.console.print("[yellow]Yerel Vikipedi kurulu değil.[/yellow] Kurmak için: "
                             "python tools/build_wiki.py trwiki-latest-pages-articles.xml.bz2")
            return None
        hits = wiki.find(rest, limit=4)
        if not hits:
            ui.console.print(f"[yellow]Yerel Vikipedi'de “{rest}” başlıklı madde bulamadım.[/yellow]")
            return None
        h = hits[0]
        more = ", ".join(x.title for x in hits[1:])
        text = f"**{h.title}**\n\n{h.summary}\n\n" + (f"_İlgili: {more}_\n" if more else "") + \
            "_Kaynak: Vikipedi (yerel kopya, CC BY-SA 4.0)_"
        ui.show_reply(Reply(text, source="wiki"))
    elif cmd == "/sozluk":
        vc = _skill("vocab")
        if vc is not None:
            if not rest:
                reply = vc.handle("kaç kelime biliyorsun", engine.state)
            else:
                reply = vc.handle(f"{rest} kelimesi sözlükte var mı", engine.state)
            ui.show_reply(reply or Reply(f"`{rest}` için sözlük bilgisi bulunamadı.", source="vocab"))
    elif cmd == "/sinir":
        with ui.console.status("sinir ağı çalışıyor…"):
            reply = engine.answer_ex(("/sinir " + rest).strip())
        ui.show_reply(reply)
    else:
        ui.console.print(f"[yellow]Bilinmeyen komut: {cmd} — /help yazın[/yellow]")
    return None


def chat_loop(model: M.NexusModel, web_enabled: bool = True) -> None:
    engine = AnswerEngine(profile=model)
    engine.state["web.auto"] = bool(web_enabled) and not _offline()
    if not engine.state["web.auto"]:
        engine.state["web.enabled"] = False
    try:
        prompt = ui.make_prompt_session() if sys.stdin.isatty() else None
    except Exception:
        prompt = None

    ui.console.print("[dim]Yardım için /help · çıkmak için /exit[/dim]\n")
    if engine.state["web.auto"]:
        ui.console.print("[dim]Web katmanı açık: yerel kayıtta olmayan sorular internete sorulur "
                         "(/web off kapatır, /web test bağlantıyı dener)[/dim]\n")
    if model.kind != "chat":
        ui.console.print(f"[cyan]{model.name}[/cyan]: her mesaj bir istem. Örnek: "
                         + " · ".join(f'"{e}"' for e in model.examples[:3]) + "\n")

    while True:
        try:
            text = ui.read_input(prompt, model.key).strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text.startswith("/"):
            res = handle_command(text, engine, model, prompt)
            if res == "exit":
                break
            if res and res.startswith("model:"):
                new = M.get_model(res[6:])
                if new is not None:
                    model = new
                    state = engine.state
                    engine = AnswerEngine(profile=model, state=state)
                    ui.console.print(f"[green]✓ Aktif model:[/green] [bold]{model.key}[/bold]\n")
            continue
        # Video üretimi her modelde istenebilir: ilerleme satırı yalnızca video üretilirken yazılır.
        engine.state["video.progress"] = ui.ProgressLine("video")
        try:
            reply = engine.answer_ex(text)
            if engine.state.get("web.auto") and model.kind == "chat" and _is_local_miss(reply):
                rendered = _ask_web(text, "Bilgi tabanımda yok — web’e bakıyorum…")
                if rendered:
                    reply = Reply(rendered, source="web")
                    engine.history.append((text, rendered))
            ui.show_reply(reply)
        except KeyboardInterrupt:
            ui.console.print("\n[dim](yanıt durduruldu)[/dim]")
        finally:
            engine.state.pop("video.progress", None)

    ui.console.print("[cyan]Görüşmek üzere! 👋[/cyan]")


# ---------------------------------------------------------------------- tek seferlik komutlar
def _one_shot(model_key: str, flag: Optional[str], skill: Optional[str], text: str,
              **video_opts) -> int:
    engine = AnswerEngine(profile=M.get_model(model_key) or M.default_model())
    if skill == "video" and video_opts:
        from . import video
        res = video.generate(text, progress=ui.ProgressLine("video"), **video_opts)
        engine.state["video.last"] = str(res.files.get("mp4") or res.files.get("gif"))
        lines = [f"**nexus-video · {res.spec.title}**", "",
                 f"`{res.seconds:g} sn · {res.width}×{res.height} · {res.frames} kare · {res.fps} fps · "
                 f"{res.elapsed:.1f} sn`"]
        lines += [f"- {k}: `{v}`" for k, v in res.files.items()] + [f"_{n}_" for n in res.notes]
        ui.show_reply(Reply("\n".join(lines), source="video"))
        return 0 if res.files else 1
    if skill:
        mod = _skill(skill)
        if mod is None:
            return 1
        reply = _forced(engine, flag, mod, text) if flag else mod.handle(text, engine.state)
    else:
        reply = engine.answer_ex(text)
    if reply is None:
        ui.console.print("[yellow]Bu istemden bir çıktı üretemedim.[/yellow]")
        return 1
    ui.show_reply(reply)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    _utf8_console()
    p = argparse.ArgumentParser(prog="nexus", description="Yerel terminal AI asistanı (kendi motoru)")
    p.add_argument("-m", "--model", help="Model adı veya numarası (1-8)")
    p.add_argument("--morph", nargs="+", metavar="KELIME", help="Morfem analizi yap ve çık")
    p.add_argument("--list", action="store_true", help="Modelleri listele ve çık")
    p.add_argument("--diller", action="store_true", help="35 dili ve kurulu derleyicileri listele")
    p.add_argument("--kod", metavar="ISTEK", help="nexus-code ile tek bir kod isteği yanıtla")
    p.add_argument("--video", metavar="ISTEK", help="video üret (nexus-video) ve çık")
    p.add_argument("--saniye", type=float, help="--video (en çok 12) ya da --muzik (en çok 180) için süre")
    p.add_argument("--gif", action="store_true", help="--video için MP4'e ek olarak GIF de üret")
    p.add_argument("--mp4", action="store_true", help=argparse.SUPPRESS)  # eski: MP4 artık varsayılan
    p.add_argument("--3d", dest="model3d", metavar="ISTEK", help="3B model üret (nexus-3d) ve çık")
    p.add_argument("--muzik", metavar="ISTEK", help="şarkı üret (nexus-musix: WAV/MP3/MIDI/güfte) ve çık")
    p.add_argument("--foto", metavar="ISTEK", help="fotoğraf üret (nexus-foto: PNG) ve çık")
    p.add_argument("--sayfa", metavar="ISTEK", help="web sayfası üret ve çık")
    p.add_argument("--offline", "--no-web", dest="offline", action="store_true",
                   help="web katmanını tamamen kapat (tamamen çevrimdışı)")
    p.add_argument("--cikti", metavar="KLASOR", help="üretilen dosyaların klasörü (NEXUS_OUT)")
    p.add_argument("-v", "--version", action="version", version=f"nexus {__version__}")
    args = p.parse_args(argv)

    if args.offline:
        os.environ["NEXUS_OFFLINE"] = "1"
    if args.cikti:
        os.environ["NEXUS_OUT"] = str(Path(args.cikti).expanduser())

    if args.morph:
        ui.show_morph(args.morph)
        return 0
    if args.list:
        ui.console.print(ui.models_table())
        return 0
    if args.diller:
        from . import codegen, runner
        with ui.console.status("kurulu derleyiciler aranıyor…"):
            tc = runner.available_languages()
        ui.show_reply(Reply(codegen.language_table(tc), source="codegen"))
        return 0
    if args.video:
        opts = {"seconds": args.saniye, "formats": ("mp4", "png") + (("gif",) if args.gif else ())}
        return _one_shot("nexus-video", "video.force", "video", args.video, **opts)
    if args.model3d:
        return _one_shot("nexus-3d", "3d.force", "three_d", args.model3d)
    if args.muzik:
        if args.saniye:
            args.muzik += " %d saniye" % int(args.saniye)
        return _one_shot("nexus-musix", "music.force", "music", args.muzik)
    if args.foto:
        return _one_shot("nexus-foto", "photo.force", "photo", args.foto)
    if args.sayfa:
        return _one_shot("nexus-core", "webgen.force", "webgen", args.sayfa)
    if args.kod:
        return _one_shot("nexus-code", None, None, args.kod)

    ui.show_logo()
    model = M.get_model(args.model) if args.model else None
    if args.model and not model:
        ui.console.print(f"[yellow]Bilinmeyen model: {args.model}[/yellow]")
    if model is None:
        model = ui.select_model()
    if model is None:
        model = M.default_model()
        ui.console.print(f"[dim]Varsayılan model seçildi: {model.key}[/dim]\n")

    chat_loop(model, web_enabled=not args.offline)
    return 0


if __name__ == "__main__":
    sys.exit(main())
