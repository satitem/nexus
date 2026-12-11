"""nexus/runner.py — üretilen kodu yerel araç zinciriyle çalıştırır.

Yalnızca kullanıcının açık isteğiyle kullanılır (`/calistir` komutu, web
arayüzünde yerel istemcinin "Çalıştır" düğmesi, `tools/test_langs.py`).

Kod geçici bir klasöre yazılır, o dil için bulunan ilk araç zinciriyle
derlenir/çalıştırılır ve süre sınırı aşılırsa süreç ağacı sonlandırılır.

DİKKAT: Bu bir güvenlik kum havuzu DEĞİLDİR. Çalıştırılan kod, nexus'u
çalıştıran kullanıcının yetkileriyle çalışır. Güvenmediğin kodu çalıştırma.

Kullanım:
    from nexus import runner
    r = runner.run_code("python", 'print("merhaba")')
    print(r.ok, r.stdout)

    python -m nexus.runner            # kurulu araç zincirlerini listeler
"""

from __future__ import annotations

import glob
import locale
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

IS_WINDOWS = os.name == "nt"
EXE = ".exe" if IS_WINDOWS else ""
MAX_OUTPUT = 200_000          # stdout/stderr için karakter sınırı
DEFAULT_TIMEOUT = 10.0        # çalıştırma süresi sınırı (sn)
DEFAULT_COMPILE_TIMEOUT = 180.0

# Belleği çok kullanan araç zincirleri (JVM, .NET, GHC ...). Aynı anda en fazla
# NEXUS_HEAVY_SLOTS (varsayılan 2) tanesi çalışır — süreçler arası kilit dosyalarıyla.
HEAVY_TOOLCHAINS = frozenset({
    "javac", "java", "kotlinc", "scala", "scala-cli", "dotnet", "dotnet fsi",
    "ghc", "runghc", "stack", "clojure", "clj", "lein", "swift", "julia",
})


# --------------------------------------------------------------------------
# Veri yapıları
# --------------------------------------------------------------------------

@dataclass
class RunResult:
    ok: bool                         # program çalıştı ve çıkış kodu 0
    available: bool                  # araç zinciri bulundu mu
    stdout: str = ""
    stderr: str = ""
    returncode: Optional[int] = None
    elapsed: float = 0.0             # toplam süre (sn)
    toolchain: str = ""              # kullanılan araç zinciri ("gcc", "msvc", "node" ...)
    command: str = ""                # gösterim amaçlı komut özeti
    stage: str = ""                  # hatanın aşaması: "compile" | "run" | ""
    timed_out: bool = False
    message: str = ""                # kullanıcıya gösterilecek kısa Türkçe açıklama

    def to_dict(self) -> Dict[str, object]:
        return dict(self.__dict__)


@dataclass
class Step:
    argv: List[str] = field(default_factory=list)
    stage: str = "run"               # "compile" | "run"
    shell_line: Optional[str] = None  # yalnızca Windows: cmd.exe'ye verilecek ham satır
    slow: bool = False               # derleme + çalıştırmayı tek adımda yapan araçlar
    env: Optional[Dict[str, str]] = None   # bu adıma özel ortam (ör. MSVC ortamı)


@dataclass
class Plan:
    toolchain: str
    steps: List[Step]
    stdout_filter: Optional[Callable[[str], str]] = None


Builder = Callable[[Path, str], Optional[Plan]]


# --------------------------------------------------------------------------
# Araç bulma
# --------------------------------------------------------------------------

def _expand(pattern: str) -> List[str]:
    return sorted(glob.glob(os.path.expandvars(os.path.expanduser(pattern))))


@lru_cache(maxsize=None)
def _find(name: str, extra: Tuple[str, ...] = ()) -> Optional[str]:
    """Aracı önce PATH'te, sonra bilinen ek konumlarda arar."""
    path = shutil.which(name)
    if path:
        return path
    for pattern in extra:
        for hit in reversed(_expand(pattern)):   # en yeni sürüm sonda sıralanır
            if os.path.isfile(hit):
                return hit
    return None


@lru_cache(maxsize=None)
def _find_bash() -> Optional[str]:
    if IS_WINDOWS:
        for pattern in (r"%ProgramFiles%\Git\bin\bash.exe",
                        r"%ProgramFiles%\Git\usr\bin\bash.exe",
                        r"%LocalAppData%\Programs\Git\bin\bash.exe",
                        r"%ProgramFiles(x86)%\Git\bin\bash.exe"):
            for hit in _expand(pattern):
                if os.path.isfile(hit):
                    return hit
        path = shutil.which("bash")
        # System32\bash.exe WSL başlatıcısıdır; WSL kurulu değilse çalışmaz.
        if path and "system32" not in path.lower():
            return path
        return None
    return shutil.which("bash")


_PERL_EXTRA = (r"%ProgramFiles%\Git\usr\bin\perl.exe", r"C:\Strawberry\perl\bin\perl.exe")
_KOTLINC_EXTRA = (
    r"%ProgramFiles%\Android\Android Studio\plugins\Kotlin\kotlinc\bin\kotlinc.bat",
    r"%LocalAppData%\Programs\Android Studio\plugins\Kotlin\kotlinc\bin\kotlinc.bat",
    r"%LocalAppData%\JetBrains\Toolbox\apps\*\*\*\plugins\Kotlin\kotlinc\bin\kotlinc.bat",
    "/Applications/Android Studio.app/Contents/plugins/Kotlin/kotlinc/bin/kotlinc",
    "~/.sdkman/candidates/kotlin/current/bin/kotlinc",
)
_GODOT_EXTRA = (
    r"%ProgramFiles%\Godot\Godot*console*.exe",
    r"%ProgramFiles%\Godot\Godot*.exe",
    r"%UserProfile%\Downloads\Godot_v4*\Godot_v4*console*.exe",
    r"%UserProfile%\Downloads\Godot_v4*\Godot_v4*.exe",
    r"%UserProfile%\scoop\apps\godot\current\godot*.exe",
    "/Applications/Godot.app/Contents/MacOS/Godot",
)


@lru_cache(maxsize=None)
def _find_godot() -> Optional[str]:
    env = os.environ.get("NEXUS_GODOT")
    if env and os.path.isfile(env):
        return env
    for name in ("godot", "godot4", "godot-headless"):
        path = shutil.which(name)
        if path:
            return path
    for pattern in _GODOT_EXTRA:
        hits = [h for h in _expand(pattern) if os.path.isfile(h)]
        if hits:
            console = [h for h in hits if "console" in os.path.basename(h).lower()]
            return (console or hits)[-1]
    return None


@lru_cache(maxsize=None)
def _find_vcvars() -> Optional[str]:
    """MSVC ortam betiği (vcvars64.bat)."""
    if not IS_WINDOWS:
        return None
    vswhere = os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe")
    if os.path.isfile(vswhere):
        try:
            out = subprocess.run(
                [vswhere, "-latest", "-products", "*", "-requires",
                 "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath"],
                capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
            for root in out:
                cand = os.path.join(root.strip(), "VC", "Auxiliary", "Build", "vcvars64.bat")
                if os.path.isfile(cand):
                    return cand
        except Exception:
            pass
    for pattern in (r"%ProgramFiles%\Microsoft Visual Studio\*\*\VC\Auxiliary\Build\vcvars64.bat",
                    r"%ProgramFiles(x86)%\Microsoft Visual Studio\*\*\VC\Auxiliary\Build\vcvars64.bat"):
        hits = _expand(pattern)
        if hits:
            return hits[-1]
    return None


@lru_cache(maxsize=None)
def _msvc_env() -> Optional[Tuple[str, Tuple[Tuple[str, str], ...]]]:
    """vcvars64.bat ortamını bir kez yakalar: (cl.exe yolu, ortam değişkenleri)."""
    vcvars = _find_vcvars()
    if not vcvars:
        return None
    comspec = os.environ.get("ComSpec") or "cmd.exe"
    try:
        out = subprocess.run(f'"{comspec}" /d /s /c ""{vcvars}" >nul 2>&1 && set"',
                             capture_output=True, timeout=120).stdout
    except Exception:
        return None
    env: Dict[str, str] = {}
    for line in _decode_console(out).splitlines():
        if "=" in line and not line.startswith("="):
            key, _, value = line.partition("=")
            env[key] = value
    path = env.get("PATH") or env.get("Path") or ""
    cl = shutil.which("cl", path=path)
    if not cl:
        return None
    return cl, tuple(sorted(env.items()))


@lru_cache(maxsize=None)
def _node_version(node: str) -> Tuple[int, int]:
    try:
        out = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=20).stdout
        m = re.search(r"v(\d+)\.(\d+)", out)
        return (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    except Exception:
        return (0, 0)


@lru_cache(maxsize=None)
def _dotnet_sdk_major() -> int:
    """Kurulu en yüksek .NET SDK ana sürümü (yoksa 0)."""
    dotnet = _find("dotnet")
    if not dotnet:
        return 0
    try:
        out = subprocess.run([dotnet, "--list-sdks"], capture_output=True, text=True, timeout=60).stdout
        majors = [int(m.group(1)) for m in re.finditer(r"^(\d+)\.\d+\.\d+", out, re.M)]
        return max(majors) if majors else 0
    except Exception:
        return 0


# --------------------------------------------------------------------------
# Plan kurucular
# --------------------------------------------------------------------------

def _interp(names: Sequence[str], before: Sequence[str] = (), after: Sequence[str] = (),
            extra: Tuple[str, ...] = ()) -> Builder:
    """Tek adımlı yorumlayıcı: <araç> [before] <dosya> [after]."""
    def build(workdir: Path, filename: str) -> Optional[Plan]:
        for name in names:
            path = _find(name, extra)
            if path:
                return Plan(name, [Step([path, *before, filename, *after])])
        return None
    return build


def _python(workdir: Path, filename: str) -> Optional[Plan]:
    return Plan("python", [Step([sys.executable, "-B", filename])])


def _typescript(workdir: Path, filename: str) -> Optional[Plan]:
    node = _find("node")
    if node:
        ver = _node_version(node)
        if ver >= (22, 18):
            return Plan("node", [Step([node, filename])])
        if ver >= (22, 6):
            return Plan("node", [Step([node, "--experimental-strip-types", filename])])
    for name, before in (("bun", ["run"]), ("deno", ["run"]), ("tsx", []), ("ts-node", [])):
        path = _find(name)
        if path:
            return Plan(name, [Step([path, *before, filename])])
    return None


def _java(workdir: Path, filename: str) -> Optional[Plan]:
    java = _find("java")
    if not java:
        return None
    javac = _find("javac")
    stem = Path(filename).stem
    if javac:
        return Plan("javac", [Step([javac, "-encoding", "UTF-8", filename], "compile"),
                              Step([java, "-cp", ".", stem])])
    return Plan("java", [Step([java, filename], slow=True)])   # Java 11+: tek dosya kaynak başlatma


def _kotlin(workdir: Path, filename: str) -> Optional[Plan]:
    kotlinc = _find("kotlinc", _KOTLINC_EXTRA)
    java = _find("java")
    if not kotlinc or not java:
        return None
    return Plan("kotlinc", [Step([kotlinc, "-J-Xmx1024m", filename, "-include-runtime", "-d", "main.jar"],
                                 "compile"),
                            Step([java, "-jar", "main.jar"])])


def _scala(workdir: Path, filename: str) -> Optional[Plan]:
    cli = _find("scala-cli")
    if cli:
        return Plan("scala-cli", [Step([cli, "run", "-q", filename], slow=True)])
    scala = _find("scala")
    if scala:
        return Plan("scala", [Step([scala, filename], slow=True)])
    return None


def _native(compilers: Sequence[str], flags: Sequence[str], msvc_flags: Optional[str]) -> Builder:
    """Derlenen diller (C, C++): gcc/clang benzeri sürücü ya da MSVC."""
    def build(workdir: Path, filename: str) -> Optional[Plan]:
        exe = str(workdir / ("main" + EXE))
        for name in compilers:
            path = _find(name)
            if path:
                tail = [] if IS_WINDOWS else ["-lm"]
                return Plan(name, [Step([path, *flags, filename, "-o", exe, *tail], "compile"),
                                   Step([exe])])
        msvc = _msvc_env() if msvc_flags is not None else None
        if msvc:
            cl, env_items = msvc
            return Plan("msvc", [Step([cl, "/nologo", "/utf-8", *msvc_flags.split(), filename,
                                       "/Fe:main.exe"], "compile", env=dict(env_items)),
                                 Step([exe])])
        zig = _find("zig")
        if zig:
            sub = "c++" if "++" in compilers[0] else "cc"
            return Plan("zig " + sub, [Step([zig, sub, *flags, filename, "-o", exe], "compile"),
                                       Step([exe])])
        return None
    return build


_PROJ_TEMPLATE = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net{major}.0</TargetFramework>
    <RootNamespace>NexusApp</RootNamespace>
    <AssemblyName>nexusapp</AssemblyName>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>disable</Nullable>
    <InvariantGlobalization>true</InvariantGlobalization>
    <SatelliteResourceLanguages>en</SatelliteResourceLanguages>
    <EnableDefaultCompileItems>false</EnableDefaultCompileItems>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="{filename}" />
  </ItemGroup>
</Project>
"""


def _dotnet_project(proj_ext: str) -> Builder:
    """C# / VB.NET / F#: geçici proje üretir, derler ve çıkan DLL'i çalıştırır."""
    def build(workdir: Path, filename: str) -> Optional[Plan]:
        dotnet = _find("dotnet")
        major = _dotnet_sdk_major()
        if not dotnet or major < 6:
            return None
        proj = workdir / ("nexusapp" + proj_ext)
        text = _PROJ_TEMPLATE.format(major=major, filename=filename)
        if proj_ext != ".csproj":
            text = text.replace("    <ImplicitUsings>enable</ImplicitUsings>\n", "")
        proj.write_text(text, encoding="utf-8")
        return Plan("dotnet", [
            Step([dotnet, "build", proj.name, "-nologo", "-v", "q", "-o", "out"]
                 + (["--disable-build-servers"] if major >= 7 else [])
                 + ["-nodeReuse:false", "-p:UseSharedCompilation=false",
                    "-p:TreatWarningsAsErrors=false"], "compile"),
            Step([dotnet, str(workdir / "out" / "nexusapp.dll")]),
        ])
    return build


def _csharp_fallback(workdir: Path, filename: str) -> Optional[Plan]:
    mcs, mono = _find("mcs"), _find("mono")
    if mcs and mono:
        return Plan("mono", [Step([mcs, "-out:main.exe", filename], "compile"),
                             Step([mono, str(workdir / "main.exe")])])
    return None


def _fsharp(workdir: Path, filename: str) -> Optional[Plan]:
    dotnet = _find("dotnet")
    if dotnet and _dotnet_sdk_major() >= 6:
        return Plan("dotnet fsi", [Step([dotnet, "fsi", "--quiet", "--nologo", filename], slow=True)])
    return None


def _rust(workdir: Path, filename: str) -> Optional[Plan]:
    rustc = _find("rustc")
    if not rustc:
        return None
    exe = str(workdir / ("main" + EXE))
    return Plan("rustc", [Step([rustc, "--edition", "2021", filename, "-o", exe], "compile"),
                          Step([exe])])


def _swift(workdir: Path, filename: str) -> Optional[Plan]:
    swiftc = _find("swiftc")
    if swiftc:
        exe = str(workdir / ("main" + EXE))
        return Plan("swiftc", [Step([swiftc, filename, "-o", exe], "compile"), Step([exe])])
    swift = _find("swift")
    if swift:
        return Plan("swift", [Step([swift, filename], slow=True)])
    return None


def _strip_godot_banner(out: str) -> str:
    lines = out.split("\n")
    while lines and (lines[0].startswith("Godot Engine v") or not lines[0].strip()):
        lines.pop(0)
    return "\n".join(lines)


def _gdscript(workdir: Path, filename: str) -> Optional[Plan]:
    godot = _find_godot()
    if not godot:
        return None
    return Plan("godot", [Step([godot, "--headless", "--no-header", "--path", str(workdir),
                                "--script", filename], slow=True)],
                stdout_filter=_strip_godot_banner)


def _haskell(workdir: Path, filename: str) -> Optional[Plan]:
    for name in ("runghc", "runhaskell"):
        path = _find(name)
        if path:
            return Plan(name, [Step([path, filename], slow=True)])
    stack = _find("stack")
    if stack:
        return Plan("stack", [Step([stack, "runghc", filename], slow=True)])
    return None


def _clojure(workdir: Path, filename: str) -> Optional[Plan]:
    for name in ("clojure", "clj"):
        path = _find(name)
        if path:
            return Plan(name, [Step([path, "-M", filename], slow=True)])
    bb = _find("bb")
    if bb:
        return Plan("babashka", [Step([bb, filename])])
    return None


def _nim(workdir: Path, filename: str) -> Optional[Plan]:
    nim = _find("nim")
    if not nim:
        return None
    exe = str(workdir / ("main" + EXE))
    return Plan("nim", [Step([nim, "c", "--hints:off", "--verbosity:0", f"-o:{exe}", filename], "compile"),
                        Step([exe])])


def _fortran(workdir: Path, filename: str) -> Optional[Plan]:
    exe = str(workdir / ("main" + EXE))
    for name in ("gfortran", "flang", "flang-new", "ifx", "ifort"):
        path = _find(name)
        if path:
            return Plan(name, [Step([path, filename, "-o", exe], "compile"), Step([exe])])
    return None


def _pascal(workdir: Path, filename: str) -> Optional[Plan]:
    fpc = _find("fpc")
    if not fpc:
        return None
    exe = str(workdir / (Path(filename).stem + EXE))
    return Plan("fpc", [Step([fpc, "-v0", filename], "compile"), Step([exe])])


def _assembly(workdir: Path, filename: str) -> Optional[Plan]:
    """Şablonlar Linux x86-64 + NASM içindir (sistem çağrıları Linux'a özgü)."""
    if not sys.platform.startswith("linux"):
        return None
    nasm, ld = _find("nasm"), _find("ld")
    if not nasm or not ld:
        return None
    exe = str(workdir / "main")
    return Plan("nasm", [Step([nasm, "-felf64", filename, "-o", "main.o"], "compile"),
                         Step([ld, "main.o", "-o", exe], "compile"),
                         Step([exe])])


_SQL_RUNNER = r'''
import sqlite3, sys
con = sqlite3.connect(":memory:")
buf = ""
def run(stmt):
    cur = con.execute(stmt)
    if cur.description is not None:
        for row in cur:
            print("|".join("" if v is None else str(v) for v in row))
with open(sys.argv[1], encoding="utf-8") as f:
    for line in f:
        buf += line
        if sqlite3.complete_statement(buf):
            if buf.strip():
                run(buf)
            buf = ""
if buf.strip():
    run(buf)
con.commit()
'''


def _sql(workdir: Path, filename: str) -> Optional[Plan]:
    """SQLite lehçesi: Python'un gömülü sqlite3 modülüyle çalışır (ek kurulum gerekmez)."""
    return Plan("sqlite3 (python)", [Step([sys.executable, "-B", "-c", _SQL_RUNNER, filename])])


def _bash(workdir: Path, filename: str) -> Optional[Plan]:
    bash = _find_bash()
    return Plan("bash", [Step([bash, filename])]) if bash else None


def _powershell(workdir: Path, filename: str) -> Optional[Plan]:
    for name in ("pwsh", "powershell"):
        path = _find(name)
        if path:
            return Plan(name, [Step([path, "-NoProfile", "-NonInteractive", "-ExecutionPolicy",
                                     "Bypass", "-File", filename])])
    return None


def _batch(workdir: Path, filename: str) -> Optional[Plan]:
    if not IS_WINDOWS:
        return None
    comspec = os.environ.get("ComSpec") or _find("cmd") or "cmd.exe"
    return Plan("cmd", [Step([comspec, "/d", "/c", ".\\" + filename])])


_BUILDERS: Dict[str, List[Builder]] = {
    "python": [_python],
    "javascript": [_interp(("node",)), _interp(("bun",), before=("run",)), _interp(("deno",), before=("run",))],
    "typescript": [_typescript],
    "java": [_java],
    "kotlin": [_kotlin],
    "scala": [_scala],
    "c": [_native(("gcc", "clang", "cc", "tcc"), ("-std=c11",), "/W3 /D_CRT_SECURE_NO_WARNINGS")],
    "cpp": [_native(("g++", "clang++", "c++"), ("-std=c++17",), "/std:c++17 /EHsc /W3")],
    "csharp": [_dotnet_project(".csproj"), _csharp_fallback],
    "fsharp": [_fsharp],
    "vbnet": [_dotnet_project(".vbproj")],
    "go": [_interp(("go",), before=("run",))],
    "rust": [_rust],
    "swift": [_swift],
    "php": [_interp(("php",))],
    "ruby": [_interp(("ruby",))],
    "dart": [_interp(("dart",), before=("run",))],
    "lua": [_interp(("lua", "lua5.4", "lua54", "lua5.3", "lua53", "luajit"))],
    "luau": [_interp(("luau",)), _interp(("lune",), before=("run",))],
    "gdscript": [_gdscript],
    "r": [_interp(("Rscript",), before=("--vanilla",))],
    "julia": [_interp(("julia",))],
    "perl": [_interp(("perl",), extra=_PERL_EXTRA)],
    "haskell": [_haskell],
    "elixir": [_interp(("elixir",))],
    "clojure": [_clojure],
    "zig": [_interp(("zig",), before=("run",))],
    "nim": [_nim],
    "fortran": [_fortran],
    "pascal": [_pascal],
    "assembly": [_assembly],
    "sql": [_sql],
    "bash": [_bash],
    "powershell": [_powershell],
    "batch": [_batch],
}

# Paket yüklenemese de çalışabilmek için varsayılan dosya adları
_DEFAULT_FILENAMES: Dict[str, str] = {
    "python": "main.py", "javascript": "main.js", "typescript": "main.ts", "java": "Main.java",
    "kotlin": "main.kt", "scala": "main.scala", "c": "main.c", "cpp": "main.cpp",
    "csharp": "main.cs", "fsharp": "main.fsx", "vbnet": "main.vb", "go": "main.go",
    "rust": "main.rs", "swift": "main.swift", "php": "main.php", "ruby": "main.rb",
    "dart": "main.dart", "lua": "main.lua", "luau": "main.luau", "gdscript": "main.gd",
    "r": "main.R", "julia": "main.jl", "perl": "main.pl", "haskell": "main.hs",
    "elixir": "main.exs", "clojure": "main.clj", "zig": "main.zig", "nim": "main.nim",
    "fortran": "main.f90", "pascal": "main.pas", "assembly": "main.asm", "sql": "main.sql",
    "bash": "main.sh", "powershell": "main.ps1", "batch": "main.bat",
}


def supported_languages() -> List[str]:
    return list(_BUILDERS)


def _filename_for(lang_key: str) -> str:
    try:
        from . import langs
        pack = langs.get(lang_key)
        if pack is not None and pack.filename:
            return pack.filename
    except Exception:
        pass
    return _DEFAULT_FILENAMES.get(lang_key, "main.txt")


def _plan_for(lang_key: str, workdir: Path, filename: str) -> Optional[Plan]:
    for builder in _BUILDERS.get(lang_key, []):
        plan = builder(workdir, filename)
        if plan is not None:
            return plan
    return None


@lru_cache(maxsize=None)
def toolchain_for(lang_key: str) -> Optional[str]:
    """Bu dil için kullanılacak araç zincirinin adı; kurulu değilse None."""
    tmp = Path(tempfile.mkdtemp(prefix="nexus-probe-"))
    try:
        plan = _plan_for(lang_key, tmp, _filename_for(lang_key))
        return plan.toolchain if plan else None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def available_languages() -> Dict[str, Optional[str]]:
    """dil anahtarı -> araç zinciri adı (kurulu değilse None)."""
    return {key: toolchain_for(key) for key in _BUILDERS}


# --------------------------------------------------------------------------
# Süreç çalıştırma
# --------------------------------------------------------------------------

def _decode_console(data: bytes) -> str:
    """UTF-8 değilse Windows'ta önce OEM (konsol), sonra ANSI kod sayfasını dener."""
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        pass
    if IS_WINDOWS:
        for codec in ("oem", "mbcs"):
            try:
                return data.decode(codec)
            except (UnicodeDecodeError, LookupError):
                continue
    return data.decode(locale.getpreferredencoding(False) or "utf-8", errors="replace")


def _decode(data: bytes) -> str:
    if not data:
        return ""
    text = _decode_console(data)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if len(text) > MAX_OUTPUT:
        text = text[:MAX_OUTPUT] + "\n… (çıktı kısaltıldı)"
    return text


def _kill_tree(proc: "subprocess.Popen[bytes]") -> None:
    try:
        if IS_WINDOWS:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           capture_output=True, timeout=20)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def _child_env() -> Dict[str, str]:
    env = dict(os.environ)
    env.update({
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_NOLOGO": "1",
        "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
        "DOTNET_CLI_UI_LANGUAGE": "en",
        # Arka planda RAM tutan derleme sunucuları / düğümleri bırakma.
        "DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER": "1",
        "MSBUILDDISABLENODEREUSE": "1",
        "UseSharedCompilation": "false",
        "VSLANG": "1033",
        "NO_COLOR": "1",
    })
    return env


def _exec(step: Step, cwd: Path, timeout: float, stdin_data: bytes) -> Tuple[Optional[int], str, str, bool]:
    env = _child_env()
    if step.env:
        env.update(step.env)
        env["VSLANG"] = "1033"
    kwargs: Dict[str, object] = dict(cwd=str(cwd), env=env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if IS_WINDOWS:
        kwargs["creationflags"] = 0x00000200 | 0x08000000   # NEW_PROCESS_GROUP | NO_WINDOW
        if step.shell_line is not None:
            comspec = os.environ.get("ComSpec") or "cmd.exe"
            cmd: object = f'"{comspec}" /d /s /c "{step.shell_line}"'
        else:
            cmd = step.argv
    else:
        kwargs["start_new_session"] = True
        cmd = step.argv
    try:
        proc = subprocess.Popen(cmd, **kwargs)   # type: ignore[arg-type]
    except OSError as exc:
        return None, "", f"{type(exc).__name__}: {exc}", False
    timed_out = False
    try:
        out, err = proc.communicate(input=stdin_data, timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        _kill_tree(proc)
        try:
            out, err = proc.communicate(timeout=10)
        except Exception:
            out, err = b"", b""
    return proc.returncode, _decode(out), _decode(err), timed_out


class _HeavySlot:
    """Ağır araç zincirleri için süreçler arası sayaçlı kilit (kilit dosyaları)."""

    def __init__(self, enabled: bool, max_wait: float = 900.0) -> None:
        self.enabled = enabled
        self.max_wait = max_wait
        self._fh = None

    @staticmethod
    def _try_lock(fh) -> bool:
        try:
            if IS_WINDOWS:
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            return False

    def __enter__(self) -> "_HeavySlot":
        if not self.enabled:
            return self
        try:
            slots = max(1, int(os.environ.get("NEXUS_HEAVY_SLOTS", "2")))
        except ValueError:
            slots = 2
        deadline = time.monotonic() + self.max_wait
        base = Path(tempfile.gettempdir())
        while True:
            for i in range(slots):
                try:
                    fh = open(base / f"nexus-heavy-slot-{i}.lock", "a+b")
                except OSError:
                    return self            # kilit dosyası açılamıyorsa beklemeden devam
                if self._try_lock(fh):
                    self._fh = fh
                    return self
                fh.close()
            if time.monotonic() > deadline:
                return self                # çok beklendi: kilitsiz devam
            time.sleep(0.25)

    def __exit__(self, *exc: object) -> None:
        fh, self._fh = self._fh, None
        if fh is None:
            return
        try:
            if IS_WINDOWS:
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        finally:
            fh.close()


def _display(plan: Plan) -> str:
    parts = []
    for step in plan.steps:
        if step.shell_line is not None:
            parts.append(step.shell_line.split("&&")[-1].strip())
        else:
            parts.append(" ".join(os.path.basename(a) if i == 0 else a
                                  for i, a in enumerate(step.argv)))
    return " && ".join(parts)


def missing_message(lang_key: str) -> str:
    name, need, cmd = lang_key, "", ""
    try:
        from . import langs
        pack = langs.get(lang_key)
        if pack is not None:
            name, need, cmd = pack.name, pack.toolchain, pack.run_cmd
    except Exception:
        pass
    if lang_key == "assembly" and not sys.platform.startswith("linux"):
        return ("Assembly örnekleri Linux x86-64 (NASM) içindir; bu sistemde çalıştırılamaz. "
                "Linux'ta: nasm -felf64 main.asm && ld main.o -o main && ./main")
    if lang_key == "batch" and not IS_WINDOWS:
        return "Batch betikleri yalnızca Windows'ta (cmd.exe) çalışır."
    msg = f"{name} için kurulu bir araç zinciri bulunamadı."
    if need:
        msg += f" Gerekli: {need}."
    if cmd:
        msg += f" Kurduktan sonra: `{cmd}`"
    return msg


def run_code(lang_key: str, code: str, stdin: str = "", timeout: float = DEFAULT_TIMEOUT,
             compile_timeout: float = DEFAULT_COMPILE_TIMEOUT, keep_dir: bool = False,
             filename: Optional[str] = None) -> RunResult:
    """Kodu geçici klasörde çalıştırır. Araç zinciri yoksa available=False döner."""
    if lang_key not in _BUILDERS:
        return RunResult(False, False, message=f"Bilinmeyen dil: {lang_key}")
    filename = filename or _filename_for(lang_key)
    workdir = Path(tempfile.mkdtemp(prefix="nexus-run-"))
    started = time.perf_counter()
    try:
        newline = "\r\n" if lang_key == "batch" else "\n"
        text = code.replace("\r\n", "\n")
        if not text.endswith("\n"):
            text += "\n"
        with open(workdir / filename, "w", encoding="utf-8", newline=newline) as f:
            f.write(text)
        plan = _plan_for(lang_key, workdir, filename)
        if plan is None:
            return RunResult(False, False, message=missing_message(lang_key))
        result = RunResult(False, True, toolchain=plan.toolchain, command=_display(plan))
        stdin_bytes = stdin.encode("utf-8")
        with _HeavySlot(plan.toolchain in HEAVY_TOOLCHAINS):
            _run_plan(plan, workdir, result, stdin_bytes, timeout, compile_timeout)
        result.elapsed = round(time.perf_counter() - started, 3)
        return result
    finally:
        if not keep_dir:
            shutil.rmtree(workdir, ignore_errors=True)


def _run_plan(plan: Plan, workdir: Path, result: RunResult, stdin_bytes: bytes,
              timeout: float, compile_timeout: float) -> None:
    """Planın adımlarını sırayla yürütür; sonucu `result` içine yazar."""
    for step in plan.steps:
        is_compile = step.stage == "compile"
        limit = compile_timeout if is_compile else (timeout + compile_timeout if step.slow else timeout)
        rc, out, err, timed_out = _exec(step, workdir, limit, b"" if is_compile else stdin_bytes)
        result.returncode = rc
        result.timed_out = timed_out
        if is_compile:
            if rc != 0 or timed_out:
                result.stage = "compile"
                result.stdout, result.stderr = "", (err + ("\n" if err and out else "") + out).strip("\n")
                result.message = ("Derleme süre sınırını aştı." if timed_out else "Derleme hatası.")
                break
            continue
        if plan.stdout_filter is not None:
            out = plan.stdout_filter(out)
        result.stdout, result.stderr = out, err
        if timed_out:
            result.stage = "run"
            result.message = f"Süre sınırı aşıldı ({limit:g} sn); süreç sonlandırıldı."
        elif rc != 0:
            result.stage = "run"
            result.message = f"Program {rc} çıkış koduyla bitti."
        else:
            result.ok = True


def normalize_output(text: str) -> str:
    """Karşılaştırma için: satır sonu boşlukları ve baş/son boş satırlar atılır."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    return "\n".join(lines).strip("\n")


def _main(argv: Optional[List[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    found = available_languages()
    ok = [k for k, v in found.items() if v]
    print(f"Kurulu araç zinciri bulunan diller: {len(ok)}/{len(found)}")
    for key, tool in found.items():
        print(f"  {'✓' if tool else '·'} {key:<12} {tool or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(_main())
