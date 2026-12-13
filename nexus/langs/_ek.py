"""nexus/langs/_ek.py — 1.8.0'da eklenen 100 dil paketinin ortak yardımcısı.

Ek diller aile gruplarına bölünmüş modüllerde (`ek_*.py`) durur; her modül
`PACKS = {anahtar: LangPack}` tanımlar. `ek()` LangPack'i kısa yoldan kurar:
anahtar kelime / yerleşik ad listeleri boşlukla ayrılmış metin olarak verilebilir,
parametrik şablonlar `params` demetinde sırayla gelir:
(range_print, range_sum, loop_print, loop_sum, cond_mod, cond_notmod, cond_and).
"""

from __future__ import annotations

from typing import Dict, Iterable, Optional, Sequence, Tuple, Union

from ._schema import LangPack

# grup modülü -> o modüldeki dil anahtarları (gösterim sırası)
EK_GROUPS: Dict[str, Tuple[str, ...]] = {
    "ek_sistem": ("ada", "cobol", "dlang", "objectivec", "odin", "vlang", "delphi", "mojo", "crystal", "vala"),
    "ek_fonksiyonel": ("ocaml", "sml", "erlang", "elm", "purescript", "rescript", "gleam", "idris", "lean",
                       "mercury"),
    "ek_lisp": ("commonlisp", "scheme", "racket", "emacslisp", "fennel", "janet", "hy", "logo", "factor",
                "forth"),
    "ek_betik": ("awk", "sed", "tcl", "raku", "groovy", "coffeescript", "livescript", "moonscript", "wren",
                 "pike"),
    "ek_bilim": ("matlab", "octave", "wolfram", "stata", "sas", "jlang", "qkdb", "chapel", "cuda", "harbour"),
    "ek_kabuk": ("fish", "nushell", "makefile", "cmake", "nix", "jq", "vimscript", "autohotkey", "autoit",
                 "applescript"),
    "ek_basic": ("vba", "vbscript", "qbasic", "freebasic", "purebasic", "gml", "foxpro", "ring", "red", "rexx"),
    "ek_kurumsal": ("abap", "apex", "plsql", "tsql", "solidity", "ballerina", "haxe", "hack", "smalltalk",
                    "eiffel"),
    "ek_donanim": ("vhdl", "verilog", "glsl", "arduino", "processing", "pawn", "mql5", "mips", "armasm", "riscv"),
    "ek_diger": ("prolog", "pony", "modula2", "iolang", "postscript", "brainfuck", "plpgsql", "simula",
                 "actionscript", "smallbasic"),
}

EK_KEYS: Tuple[str, ...] = tuple(k for keys in EK_GROUPS.values() for k in keys)
MODULE_OF: Dict[str, str] = {k: g for g, keys in EK_GROUPS.items() for k in keys}

Words = Union[str, Iterable[str]]


def _words(v: Words) -> Tuple[str, ...]:
    return tuple(v.split()) if isinstance(v, str) else tuple(v)


def ek(key: str, name: str, aliases: Sequence[str], weak: Sequence[str] = (), *,
       year: int, creator: str, paradigm: str, typing: str, execution: str, memory: str,
       used_for: str, tooling: str, ext: str, version: str, card: str, pitfalls: Sequence[str],
       run_cmd: str, toolchain: str, comment: str, snippets: Dict[str, str], syntax: Dict[str, str],
       keywords: Words, builtins: Words, signatures: Sequence[str], fence: str = "",
       filename: str = "", index_base: int = 0, omits: Optional[Dict[str, str]] = None,
       notes: Optional[Dict[str, str]] = None, params: Sequence[str] = (),
       extras: Optional[Dict[str, str]] = None) -> LangPack:
    p = tuple(params) + ("",) * (7 - len(params))
    return LangPack(
        key=key, name=name, aliases=tuple(aliases), weak_aliases=tuple(weak), fence=fence or key,
        year=year, creator=creator, paradigm=paradigm, typing=typing, execution=execution, memory=memory,
        used_for=used_for, tooling=tooling, ext=ext, version=version, card=card, pitfalls=tuple(pitfalls),
        filename=filename or ("main" + ext), run_cmd=run_cmd, toolchain=toolchain, comment=comment,
        index_base=index_base, snippets=dict(snippets), omits=dict(omits or {}), notes=dict(notes or {}),
        range_print=p[0], range_sum=p[1], loop_print=p[2], loop_sum=p[3],
        cond_mod=p[4], cond_notmod=p[5], cond_and=p[6],
        syntax=dict(syntax), extras=dict(extras or {}),
        keywords=_words(keywords), builtins=_words(builtins), signatures=tuple(signatures),
    )


def table(*packs: LangPack) -> Dict[str, LangPack]:
    return {p.key: p for p in packs}
