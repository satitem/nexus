"""tools/test_langs.py — dil paketlerindeki örnek kodları gerçek araç zincirleriyle doğrular.

Her dil paketinin (nexus/langs/<dil>.py) sabit görev kodlarını ve parametrik
şablonlarını, o dilin derleyicisi/yorumlayıcısı kuruluysa çalıştırır ve çıktıyı
beklenen çıktıyla (Task.expected / PARAM_TESTS) karşılaştırır.

    python tools/test_langs.py                    # tüm diller
    python tools/test_langs.py --lang rust go     # seçili diller
    python tools/test_langs.py --lang c --task hello fibonacci
    python tools/test_langs.py --validate-only    # yalnızca şema denetimi
    python tools/test_langs.py --list             # kurulu araç zincirleri
    python tools/test_langs.py --json rapor.json  # makinece okunur rapor

Çıkış kodu: şema ihlali ya da başarısız test varsa 1, yoksa 0.
Araç zinciri kurulu olmayan diller ATLANIR (başarısızlık sayılmaz).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

from nexus import langs, runner  # noqa: E402
from nexus.langs import PARAM_TESTS, TASKS, expected_for, render_param  # noqa: E402

Case = Tuple[str, str, str, str]   # (dil, test adı, kod, beklenen)


def build_cases(pack, task_filter: Optional[List[str]], with_param: bool) -> List[Case]:
    cases: List[Case] = []
    for task in TASKS:
        if task_filter and task.key not in task_filter:
            continue
        code = pack.snippets.get(task.key)
        if code:
            cases.append((pack.key, task.key, code, expected_for(pack, task)))
    if with_param:
        for n, (tpl, a, b, cond, expected) in enumerate(PARAM_TESTS, 1):
            if task_filter and tpl not in task_filter:
                continue
            code = render_param(pack, tpl, a, b, cond)
            if code is not None:
                cases.append((pack.key, f"{tpl}#{n}", code, expected))
    return cases


def run_case(case: Case, timeout: float) -> Dict[str, object]:
    lang, name, code, expected = case
    r = runner.run_code(lang, code, timeout=timeout)
    got = runner.normalize_output(r.stdout)
    passed = bool(r.ok and got == expected)
    return {
        "lang": lang, "test": name, "passed": passed, "available": r.available,
        "toolchain": r.toolchain, "elapsed": r.elapsed, "stage": r.stage,
        "expected": expected, "got": got, "stderr": r.stderr[-2000:], "message": r.message,
        "returncode": r.returncode, "timed_out": r.timed_out,
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="nexus dil paketlerini araç zincirleriyle test eder")
    ap.add_argument("--lang", nargs="+", metavar="DIL", help="yalnızca bu diller (anahtar ya da takma ad)")
    ap.add_argument("--task", nargs="+", metavar="GOREV", help="yalnızca bu görevler / şablonlar")
    ap.add_argument("--no-param", action="store_true", help="parametrik şablonları atla")
    ap.add_argument("--validate-only", action="store_true", help="yalnızca şema denetimi")
    ap.add_argument("--list", action="store_true", help="kurulu araç zincirlerini listele ve çık")
    ap.add_argument("--jobs", type=int, default=4, help="eşzamanlı çalıştırma sayısı (varsayılan 4)")
    ap.add_argument("--timeout", type=float, default=30.0, help="program başına süre sınırı (sn)")
    ap.add_argument("--json", metavar="DOSYA", help="sonuçları JSON olarak yaz")
    ap.add_argument("-v", "--verbose", action="store_true", help="geçen testleri de tek tek yaz")
    args = ap.parse_args(argv)

    if args.list:
        return runner._main([])

    packs = langs.all_packs()
    if args.lang:
        chosen = []
        for name in args.lang:
            pack = langs.find(name)
            if pack is None:
                print(f"! bilinmeyen ya da yüklenemeyen dil: {name}")
                return 1
            chosen.append(pack)
        packs = chosen

    selected = {p.key for p in packs}
    problems = [p for p in langs.problems() if p.split(":", 1)[0] in selected or not args.lang]
    if args.lang:
        problems = [p for p in problems if p.split(":", 1)[0] in selected]
    if problems:
        print(f"ŞEMA SORUNLARI ({len(problems)}):")
        for p in problems:
            print("  -", p)
    else:
        print(f"Şema denetimi: {len(packs)} paket sorunsuz.")
    if args.validate_only:
        return 1 if problems else 0

    results: List[Dict[str, object]] = []
    skipped: List[str] = []
    t0 = time.perf_counter()
    for pack in packs:
        tool = runner.toolchain_for(pack.key)
        cases = build_cases(pack, args.task, not args.no_param)
        if not tool:
            skipped.append(pack.key)
            print(f"\n[{pack.key}] ATLANDI — araç zinciri kurulu değil ({len(cases)} test çalıştırılmadı)")
            continue
        print(f"\n[{pack.key}] araç: {tool} · {len(cases)} test")
        with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            done = list(pool.map(lambda c: run_case(c, args.timeout), cases))
        for res in done:
            results.append(res)
            if res["passed"]:
                if args.verbose:
                    print(f"  ✓ {res['test']:<16} {res['elapsed']:.2f} sn")
                continue
            print(f"  ✗ {res['test']}  ({res['message'] or 'çıktı farklı'})")
            print("      beklenen: " + repr(res["expected"]))
            print("      gelen   : " + repr(res["got"]))
            if res["stderr"]:
                tail = str(res["stderr"]).strip().splitlines()[-12:]
                for line in tail:
                    print("      stderr  | " + line)
        ok = sum(1 for r in done if r["passed"])
        print(f"  => {ok}/{len(done)} geçti")
        missing = [t.key for t in TASKS if not pack.has(t.key)]
        if missing and not args.task:
            print(f"  (pakette olmayan görevler: {', '.join(missing)})")

    passed = sum(1 for r in results if r["passed"])
    failed = len(results) - passed
    print("\n" + "=" * 60)
    print(f"Toplam: {passed} geçti, {failed} kaldı, {len(skipped)} dil atlandı "
          f"({time.perf_counter() - t0:.1f} sn)")
    if skipped:
        print("Atlanan diller (araç zinciri yok): " + ", ".join(skipped))
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"passed": passed, "failed": failed, "skipped": skipped, "problems": problems,
             "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if (failed or problems) else 0


if __name__ == "__main__":
    sys.exit(main())
