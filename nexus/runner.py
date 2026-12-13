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
    "groovy", "matlab", "processing-java", "MARS", "RARS", "haxe --interp", "ponyc", "mlton",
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
    default_stdin: bytes = b""        # kullanıcı girdi vermezse (ör. sed'in en az bir satıra ihtiyacı var)
    stderr_as_stdout: bool = False    # program çıktısını stderr'e yazan araçlar (ör. cmake message)


Builder = Callable[[Path, str], Optional[Plan]]


# --------------------------------------------------------------------------
# Araç bulma
# --------------------------------------------------------------------------

def _expand(pattern: str) -> List[str]:
    return sorted(glob.glob(os.path.expandvars(os.path.expanduser(pattern))))


def _impostor(name: str, path: str) -> bool:
    """Aynı adı taşıyan başka bir program mı? mmc.exe Windows'un Yönetim Konsolu, Git'in factor'ı
    coreutils'in asal çarpan aracı, JDK'nın jconsole'u bir Java izleme penceresidir."""
    if name == "mmc":
        root = (os.environ.get("SystemRoot") or r"C:\Windows").lower()
        return path.lower().startswith(root)
    if name == "jconsole":
        folder = os.path.dirname(path)
        return any(os.path.isfile(os.path.join(folder, j + EXE)) for j in ("javac", "java"))
    if name == "factor":
        try:
            out = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=10,
                                 stdin=subprocess.DEVNULL)
            return "coreutils" in (out.stdout + out.stderr).lower()
        except Exception:
            return False
    return False


@lru_cache(maxsize=None)
def _find(name: str, extra: Tuple[str, ...] = ()) -> Optional[str]:
    """Aracı önce PATH'te, sonra bilinen ek konumlarda arar."""
    path = shutil.which(name)
    if path and not _impostor(name, path):
        return path
    for pattern in extra:
        for hit in reversed(_expand(pattern)):   # en yeni sürüm sonda sıralanır
            if os.path.isfile(hit) and not _impostor(name, hit):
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


# --------------------------------------------------------------------------
# 1.8.0 ek diller (100 dil)
# --------------------------------------------------------------------------

_GIT_USR = (r"%ProgramFiles%\Git\usr\bin", r"%LocalAppData%\Programs\Git\usr\bin")
_GIT_MINGW = (r"%ProgramFiles%\Git\mingw64\bin", r"%LocalAppData%\Programs\Git\mingw64\bin")


def _in(dirs: Sequence[str], *names: str) -> Tuple[str, ...]:
    """Windows'ta Git for Windows gibi PATH'e eklenmeyen klasörlerdeki araçlar."""
    return tuple(d + "\\" + n + ".exe" for d in dirs for n in names) if IS_WINDOWS else ()


def _cc(names: Sequence[str], args: Sequence[str], extra: Tuple[str, ...] = (),
        exe_name: str = "main") -> Builder:
    """Derle + çalıştır: <araç> args ({src} = kaynak, {exe} = çıktı), ardından çıktı dosyası."""
    def build(workdir: Path, filename: str) -> Optional[Plan]:
        for name in names:
            path = _find(name, extra)
            if path:
                exe = str(workdir / (exe_name + EXE))
                argv = [path] + [a.replace("{src}", filename).replace("{exe}", exe) for a in args]
                return Plan(name, [Step(argv, "compile"), Step([exe])])
        return None
    return build


def _when(cond: Callable[[], bool], builder: Builder) -> Builder:
    def build(workdir: Path, filename: str) -> Optional[Plan]:
        return builder(workdir, filename) if cond() else None
    return build


def _plan_opts(builder: Builder, **opts: object) -> Builder:
    """Bir planın default_stdin / stderr_as_stdout / stdout_filter alanlarını ayarlar."""
    def build(workdir: Path, filename: str) -> Optional[Plan]:
        plan = builder(workdir, filename)
        if plan is not None:
            for key, value in opts.items():
                setattr(plan, key, value)
        return plan
    return build


def _jar(env_name: str, patterns: Sequence[str], args: Sequence[str], toolchain: str) -> Builder:
    """java -jar <jar> args <dosya> — MARS/RARS gibi tek jar'lık benzeticiler."""
    def build(workdir: Path, filename: str) -> Optional[Plan]:
        java = _find("java")
        if not java:
            return None
        jar = os.environ.get(env_name, "")
        if not os.path.isfile(jar):
            hits = [h for p in patterns for h in _expand(p) if os.path.isfile(h)]
            if not hits:
                return None
            jar = hits[-1]
        return Plan(toolchain, [Step([java, "-jar", jar, *args, filename])])
    return build


def _vimscript(workdir: Path, filename: str) -> Optional[Plan]:
    """`echo` çıktısı Ex kipinde stdout'a gitmez; redir ile yakalanıp %print ile yazdırılır."""
    vim = _find("vim", _in(_GIT_USR, "vim") + ((r"%ProgramFiles%\Vim\vim*\vim.exe",) if IS_WINDOWS else ()))
    if not vim:
        return None
    return Plan("vim", [Step([vim, "-Es", "-u", "NONE", "-N", "-c", "set encoding=utf-8",
                              "-c", "redir => g:nx", "-c", "source " + filename, "-c", "redir END",
                              "-c", "put =substitute(g:nx, '^\\n', '', '')", "-c", "1d",
                              "-c", "%print", "-c", "qa!"])])


def _delphi(workdir: Path, filename: str) -> Optional[Plan]:
    exe = str(workdir / (Path(filename).stem + EXE))
    for name in ("dcc64", "dcc32"):
        path = _find(name)
        if path:
            return Plan(name, [Step([path, "-Q", filename], "compile"), Step([exe])])
    fpc = _find("fpc")
    if fpc:
        return Plan("fpc -Mdelphi", [Step([fpc, "-Mdelphi", "-v0", filename], "compile"), Step([exe])])
    return None


def _haxe(workdir: Path, filename: str) -> Optional[Plan]:
    haxe = _find("haxe")
    if not haxe:
        return None
    return Plan("haxe --interp", [Step([haxe, "--main", Path(filename).stem, "--interp"], slow=True)])


def _matlab(workdir: Path, filename: str) -> Optional[Plan]:
    matlab = _find("matlab")
    if not matlab:
        return None
    return Plan("matlab", [Step([matlab, "-batch", Path(filename).stem], slow=True)])


def _processing(workdir: Path, filename: str) -> Optional[Plan]:
    """Processing taslak klasörünün adı ana .pde dosyasıyla aynı olmalı: <workdir>/main/main.pde."""
    pj = _find("processing-java")
    if not pj:
        return None
    sketch = workdir / Path(filename).stem
    src = workdir / filename
    if src.is_file():
        sketch.mkdir(exist_ok=True)
        shutil.move(str(src), str(sketch / filename))
    return Plan("processing-java", [Step([pj, f"--sketch={sketch}", "--run"], slow=True)])


def _vhdl(workdir: Path, filename: str) -> Optional[Plan]:
    ghdl = _find("ghdl")
    if not ghdl:
        return None
    return Plan("ghdl", [Step([ghdl, "-a", filename], "compile"), Step([ghdl, "-e", "main"], "compile"),
                         Step([ghdl, "-r", "main"])])


def _drop_finish(out: str) -> str:
    return "\n".join(ln for ln in out.split("\n") if "$finish called at" not in ln)


def _verilog(workdir: Path, filename: str) -> Optional[Plan]:
    iverilog, vvp = _find("iverilog"), _find("vvp")
    if not iverilog or not vvp:
        return None
    return Plan("iverilog", [Step([iverilog, "-o", "main.vvp", filename], "compile"),
                             Step([vvp, "-n", "main.vvp"])], stdout_filter=_drop_finish)


def _mips(workdir: Path, filename: str) -> Optional[Plan]:
    spim = _find("spim")
    if spim:
        return Plan("spim", [Step([spim, "-quiet", "-file", filename])])
    return _jar("NEXUS_MARS_JAR", ("~/Mars*.jar", "~/Downloads/Mars*.jar", "~/mars/Mars*.jar"),
                ("nc",), "MARS")(workdir, filename)


def _pawn(workdir: Path, filename: str) -> Optional[Plan]:
    cc, run = _find("pawncc"), _find("pawnrun")
    if not cc or not run:
        return None
    return Plan("pawncc", [Step([cc, filename], "compile"), Step([run, Path(filename).stem + ".amx"])])


def _plpgsql(workdir: Path, filename: str) -> Optional[Plan]:
    """Çalışan bir PostgreSQL sunucusu gerekir: PGHOST / PGDATABASE / PGSERVICE ayarlıysa denenir."""
    psql = _find("psql")
    if not psql or not any(os.environ.get(v) for v in ("PGHOST", "PGDATABASE", "PGSERVICE")):
        return None
    return Plan("psql", [Step([psql, "-qAt", "-v", "ON_ERROR_STOP=1", "-f", filename])])


def _purebasic(workdir: Path, filename: str) -> Optional[Plan]:
    pb = _find("pbcompiler")
    if not pb:
        return None
    exe = str(workdir / ("main" + EXE))
    args = ([filename, "/CONSOLE", "/EXE", exe] if IS_WINDOWS else [filename, "--console", "--executable", exe])
    return Plan("pbcompiler", [Step([pb, *args], "compile"), Step([exe])])


def _smallbasic(workdir: Path, filename: str) -> Optional[Plan]:
    if not IS_WINDOWS:
        return None
    sbc = _find("SmallBasicCompiler", (r"%ProgramFiles(x86)%\Microsoft\Small Basic\SmallBasicCompiler.exe",
                                       r"%ProgramFiles%\Microsoft\Small Basic\SmallBasicCompiler.exe"))
    if not sbc:
        return None
    exe = str(workdir / (Path(filename).stem + ".exe"))
    return Plan("SmallBasicCompiler", [Step([sbc, filename], "compile"), Step([exe])])


_BF_RUNNER = r'''
import sys
code = [c for c in open(sys.argv[1], encoding="utf-8").read() if c in "+-<>[].,"]
jump, stack = {}, []
for i, c in enumerate(code):
    if c == "[":
        stack.append(i)
    elif c == "]":
        if not stack:
            sys.exit("Eslesmeyen ]")
        j = stack.pop(); jump[i] = j; jump[j] = i
if stack:
    sys.exit("Eslesmeyen [")
tape, p, ip, data, pos, out = bytearray(30000), 0, 0, sys.stdin.buffer.read(), 0, bytearray()
while ip < len(code):
    c = code[ip]
    if c == "+": tape[p] = (tape[p] + 1) & 255
    elif c == "-": tape[p] = (tape[p] - 1) & 255
    elif c == ">": p += 1
    elif c == "<": p -= 1
    elif c == ".": out.append(tape[p])
    elif c == ",":
        tape[p] = data[pos] if pos < len(data) else 0
        pos += 1
    elif c == "[" and tape[p] == 0: ip = jump[ip]
    elif c == "]" and tape[p] != 0: ip = jump[ip]
    ip += 1
sys.stdout.buffer.write(bytes(out))
'''


def _brainfuck(workdir: Path, filename: str) -> Optional[Plan]:
    """Yerleşik yorumlayıcı (Python); kurulu bir bf/beef varsa önce o kullanılır."""
    for name in ("bf", "beef"):
        path = _find(name)
        if path:
            return Plan(name, [Step([path, filename])])
    return Plan("brainfuck (python)", [Step([sys.executable, "-B", "-c", _BF_RUNNER, filename])])


def _is_linux_arm64() -> bool:
    import platform
    return sys.platform.startswith("linux") and platform.machine().lower() in ("aarch64", "arm64")


_EK_BUILDERS: Dict[str, List[Builder]] = {
    # sistem
    "ada": [_cc(("gnatmake",), ("-q", "{src}", "-o", "{exe}"))],
    "cobol": [_cc(("cobc",), ("-x", "-free", "-o", "{exe}", "{src}"))],
    "dlang": [_interp(("rdmd",)), _cc(("ldc2", "dmd"), ("{src}", "-of={exe}")), _cc(("gdc",), ("{src}", "-o", "{exe}"))],
    "objectivec": [_when(lambda: sys.platform == "darwin",
                         _cc(("clang",), ("-fobjc-arc", "{src}", "-framework", "Foundation", "-o", "{exe}")))],
    "odin": [_interp(("odin",), before=("run",), after=("-file",))],
    "vlang": [_interp(("v",), before=("run",))],
    "delphi": [_delphi],
    "mojo": [_interp(("mojo",), before=("run",))],
    "crystal": [_interp(("crystal",), before=("run",))],
    "vala": [_cc(("valac",), ("-o", "{exe}", "{src}"))],
    # fonksiyonel
    "ocaml": [_interp(("ocaml",))],
    "sml": [_cc(("mlton",), ("-output", "{exe}", "{src}")), _interp(("poly",), before=("--script",))],
    "erlang": [_interp(("escript",))],
    "elm": [],
    "purescript": [],
    "rescript": [],
    "gleam": [],
    "idris": [_interp(("idris2",), after=("-x", "main"))],
    "lean": [_interp(("lean",), before=("--run",))],
    "mercury": [_cc(("mmc",), ("--make", "main"))],
    # lisp ailesi
    "commonlisp": [_interp(("sbcl",), before=("--script",)), _interp(("clisp",))],
    "scheme": [_interp(("chibi-scheme",)), _interp(("guile",), before=("--no-auto-compile", "-s"))],
    "racket": [_interp(("racket",))],
    "emacslisp": [_interp(("emacs",), before=("-Q", "--script"))],
    "fennel": [_interp(("fennel",))],
    "janet": [_interp(("janet",))],
    "hy": [_interp(("hy",))],
    "logo": [_interp(("ucblogo", "logo"))],
    "factor": [_interp(("factor",))],
    "forth": [_interp(("gforth",))],
    # betik
    "awk": [_interp(("gawk", "awk"), before=("-f",), extra=_in(_GIT_USR, "gawk", "awk"))],
    "sed": [_plan_opts(_interp(("sed",), before=("-f",), extra=_in(_GIT_USR, "sed")), default_stdin=b"\n")],
    "tcl": [_interp(("tclsh", "tclsh86", "tclsh8.6"), extra=_in(_GIT_MINGW, "tclsh", "tclsh86"))],
    "raku": [_interp(("raku", "perl6"))],
    "groovy": [_interp(("groovy",))],
    "coffeescript": [_interp(("coffee",))],
    "livescript": [_interp(("lsc",))],
    "moonscript": [_interp(("moon",))],
    "wren": [_interp(("wren_cli", "wren"))],
    "pike": [_interp(("pike",))],
    # bilim
    "matlab": [_matlab],
    "octave": [_interp(("octave-cli", "octave"), before=("--quiet", "--no-gui"))],
    "wolfram": [_interp(("wolframscript",), before=("-file",))],
    "stata": [],
    "sas": [],
    "jlang": [_interp(("jconsole", "ijconsole"))],
    "qkdb": [_interp(("q",))],
    "chapel": [_cc(("chpl",), ("{src}", "-o", "{exe}"))],
    "cuda": [_cc(("nvcc",), ("{src}", "-o", "{exe}"))],
    "harbour": [_cc(("hbmk2",), ("-q", "{src}", "-o{exe}"))],
    # kabuk ve araç
    "fish": [_interp(("fish",))],
    "nushell": [_interp(("nu",))],
    "makefile": [_interp(("make", "gmake", "mingw32-make"), before=("-s", "-f"))],
    "cmake": [_plan_opts(_interp(("cmake",), before=("-P",)), stderr_as_stdout=True)],
    "nix": [_interp(("nix",), before=("--extra-experimental-features", "nix-command", "eval", "--raw", "--file"))],
    "jq": [_interp(("jq",), before=("-n", "-r", "-f"))],
    "vimscript": [_vimscript],
    "autohotkey": [_when(lambda: IS_WINDOWS, _interp(
        ("AutoHotkey64", "AutoHotkey", "AutoHotkey32"), before=("/ErrorStdOut",),
        extra=(r"%ProgramFiles%\AutoHotkey\v2\AutoHotkey64.exe", r"%ProgramFiles%\AutoHotkey\v2\AutoHotkey32.exe")))],
    "autoit": [_when(lambda: IS_WINDOWS, _interp(
        ("AutoIt3_x64", "AutoIt3"), extra=(r"%ProgramFiles(x86)%\AutoIt3\AutoIt3_x64.exe",
                                           r"%ProgramFiles(x86)%\AutoIt3\AutoIt3.exe")))],
    "applescript": [_when(lambda: sys.platform == "darwin", _interp(("osascript",)))],
    # basic ailesi
    "vba": [],
    "vbscript": [_when(lambda: IS_WINDOWS, _interp(("cscript",), before=("//nologo",)))],
    "qbasic": [_cc(("qb64", "qb64pe"), ("-x", "{src}", "-o", "{exe}"))],
    "freebasic": [_cc(("fbc",), ("{src}", "-x", "{exe}"))],
    "purebasic": [_purebasic],
    "gml": [],
    "foxpro": [],
    "ring": [_interp(("ring",))],
    "red": [_interp(("red",), before=("--cli",))],
    "rexx": [_interp(("rexx", "regina"))],
    # kurumsal
    "abap": [],
    "apex": [],
    "plsql": [],
    "tsql": [],
    "solidity": [],
    "ballerina": [_interp(("bal",), before=("run",))],
    "haxe": [_haxe],
    "hack": [_interp(("hhvm",))],
    "smalltalk": [_interp(("gst",))],
    "eiffel": [],
    # donanım ve alt düzey
    "vhdl": [_vhdl],
    "verilog": [_verilog],
    "glsl": [],
    "arduino": [],
    "processing": [_processing],
    "pawn": [_pawn],
    "mql5": [],
    "mips": [_mips],
    "armasm": [_when(_is_linux_arm64, _cc(("gcc",), ("-no-pie", "{src}", "-o", "{exe}")))],
    "riscv": [_jar("NEXUS_RARS_JAR", ("~/rars*.jar", "~/Downloads/rars*.jar"), ("nc",), "RARS")],
    # diğer
    "prolog": [_interp(("swipl",))],
    "pony": [_cc(("ponyc",), (".", "-b", "main"))],
    "modula2": [_cc(("gm2",), ("{src}", "-o", "{exe}"))],
    "iolang": [_interp(("io",))],
    "postscript": [_interp(("gs", "gswin64c", "gswin32c"),
                           before=("-q", "-dNODISPLAY", "-dBATCH", "-dNOPAUSE", "-dNOSAFER"),
                           extra=(r"%ProgramFiles%\gs\gs*\bin\gswin64c.exe",) if IS_WINDOWS else ())],
    "brainfuck": [_brainfuck],
    "plpgsql": [_plpgsql],
    "simula": [_cc(("cim",), ("{src}",))],
    "actionscript": [],
    "smallbasic": [_smallbasic],
}

# Bu dillerin kodu yerel bir konsol programı olarak çalışmaz (IDE, sunucu, kart ya da GPU gerekir).
_NO_LOCAL_RUN: Dict[str, str] = {
    "elm": "Elm tarayıcıda çalışan HTML/JS üretir; konsol çıktısı yoktur",
    "purescript": "PureScript bir spago projesi içinde derlenir",
    "rescript": "ReScript bir npm projesi içinde derlenip Node ile çalıştırılır",
    "gleam": "Gleam kodu bir `gleam new` projesi içinde çalıştırılır",
    "stata": "Stata toplu kipte çıktıyı .log dosyasına yazar",
    "sas": "SAS çıktısı .log/.lst dosyalarına yazılır",
    "vba": "VBA bir Office uygulamasının (Excel, Word) içinde çalışır",
    "gml": "GML yalnızca GameMaker oyun motorunun içinde çalışır",
    "foxpro": "Visual FoxPro kendi IDE'sinde çalışır",
    "abap": "ABAP bir SAP sisteminde çalışır",
    "apex": "Apex bir Salesforce organizasyonunda çalışır",
    "plsql": "PL/SQL bir Oracle veritabanı sunucusu gerektirir",
    "tsql": "T-SQL bir SQL Server veritabanı gerektirir",
    "solidity": "Solidity sözleşmeleri bir Foundry/Hardhat projesinde derlenir",
    "eiffel": "Eiffel derlemesi bir .ecf proje dosyası ister",
    "glsl": "GLSL ekran kartında çalışır, çıktısı renktir",
    "arduino": "Arduino kodu karta yüklenir, çıktısı Seri Monitör'de görünür",
    "mql5": "MQL5 yalnızca MetaTrader 5 terminalinde çalışır",
    "actionscript": "ActionScript çıktısı (trace) Flash/AIR hata ayıklayıcısında görünür",
}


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
_BUILDERS.update(_EK_BUILDERS)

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
    if lang_key in _NO_LOCAL_RUN:
        msg = f"{name} kodu bu bilgisayarda konsol programı olarak çalıştırılamaz: {_NO_LOCAL_RUN[lang_key]}."
        return msg + (f" Çalıştırma yolu: {cmd}" if cmd else "")
    if lang_key == "armasm" and not _is_linux_arm64():
        return ("ARM64 örnekleri Linux AArch64 (ör. Raspberry Pi 4/5) içindir; bu sistemde çalıştırılamaz. "
                f"Orada: {cmd}")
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
        stdin_bytes = stdin.encode("utf-8") if stdin else plan.default_stdin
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
        if plan.stderr_as_stdout:
            out, err = out + err, ""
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


# --------------------------------------------------------------------------
# Sözdizimi denetimi — kod ÇALIŞTIRILMAZ
# --------------------------------------------------------------------------
# nexus-code ağının yazdığı adaylar yalnızca ayrıştırılır ya da derlenir; hiçbiri yürütülmez.
# Derlerken kod yürütebilen diller (Haskell TemplateHaskell, Nim/Zig/D derleme zamanı, Elixir,
# Clojure/Lisp derlemesi, Perl BEGIN blokları, Crystal makroları ...) bu yüzden listede yoktur.
_COMPILE_ONLY = frozenset({"java", "kotlin", "c", "cpp", "csharp", "vbnet", "rust", "fortran", "pascal"})
_JAVA_PUBLIC = re.compile(r"^\s*public\s+(?:(?:final|abstract)\s+)*(?:class|interface|enum|record)\s+(\w+)", re.M)


@dataclass
class SyntaxCheck:
    ok: Optional[bool]        # True: geçti · False: hata · None: bu dil için denetleyici yok
    tool: str = ""
    message: str = ""


def _syntax_steps(lang_key: str, workdir: Path, filename: str) -> Optional[Tuple[str, List[Step]]]:
    if lang_key in ("c", "cpp"):
        # bağlamadan (link) yalnızca derleme: main'siz bir işlev ya da kitaplık kodu da denetlenebilir
        names = ("gcc", "clang", "cc") if lang_key == "c" else ("g++", "clang++", "c++")
        std = "-std=gnu11" if lang_key == "c" else "-std=gnu++17"
        for name in names:
            path = _find(name)
            if path:
                return f"{name} -fsyntax-only", [Step([path, "-fsyntax-only", std, filename], "compile")]
        msvc = _msvc_env()
        if msvc:
            cl, env_items = msvc
            fl = ["/D_CRT_SECURE_NO_WARNINGS"] if lang_key == "c" else ["/std:c++17", "/EHsc"]
            return "msvc /Zs", [Step([cl, "/nologo", "/utf-8", "/Zs", *fl, filename], "compile",
                                     env=dict(env_items))]
        zig = _find("zig")
        if zig:
            sub = "cc" if lang_key == "c" else "c++"
            return f"zig {sub} -fsyntax-only", [Step([zig, sub, "-fsyntax-only", std, filename], "compile")]
        return None
    if lang_key in _COMPILE_ONLY:
        plan = _plan_for(lang_key, workdir, filename)
        steps = [s for s in plan.steps if s.stage == "compile"] if plan else []
        return (plan.toolchain, steps) if steps else None
    simple = {
        "javascript": (("node",), ["--check"]),
        "typescript": (("tsc",), ["--noEmit", "--skipLibCheck", "--target", "es2020"]),
        "php": (("php",), ["-l"]),
        "ruby": (("ruby",), ["-c"]),
        "lua": (("luac", "luac5.4", "luac54", "luac5.3", "luac53"), ["-p"]),
        "go": (("gofmt",), ["-e", "-l"]),
        "swift": (("swiftc",), ["-parse"]),
    }
    if lang_key in simple:
        names, args = simple[lang_key]
        for name in names:
            path = _find(name)
            if path:
                return name + " " + args[0], [Step([path, *args, filename], "compile")]
        return None
    if lang_key == "bash":
        bash = _find_bash()
        return ("bash -n", [Step([bash, "-n", filename], "compile")]) if bash else None
    if lang_key == "powershell":
        ps = _find("pwsh") or _find("powershell")
        if not ps:
            return None
        script = ("$e=$null; [void][System.Management.Automation.Language.Parser]::ParseFile("
                  f"'{workdir / filename}', [ref]$null, [ref]$e); "
                  "if ($e.Count) { $e | ForEach-Object { $_.Message }; exit 1 }")
        return "PowerShell ayrıştırıcı", [Step([ps, "-NoProfile", "-NonInteractive", "-Command", script], "compile")]
    return None


@lru_cache(maxsize=None)
def has_syntax_checker(lang_key: str) -> bool:
    """Bu dil için bu bilgisayarda (çalıştırmadan) sözdizimi denetleyicisi var mı?"""
    if lang_key in ("python", "brainfuck"):
        return True
    tmp = Path(tempfile.mkdtemp(prefix="nexus-probe-"))
    try:
        return _syntax_steps(lang_key, tmp, _filename_for(lang_key)) is not None
    except Exception:
        return False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_syntax(lang_key: str, code: str, timeout: float = 90.0) -> SyntaxCheck:
    """Kodu çalıştırmadan derler/ayrıştırır. Denetleyici yoksa ok=None."""
    text = code.replace("\r\n", "\n")
    if lang_key == "python":
        try:
            compile(text, "main.py", "exec")
            return SyntaxCheck(True, "python compile()")
        except (SyntaxError, ValueError) as exc:
            return SyntaxCheck(False, "python compile()", f"{type(exc).__name__}: {exc}")
    if lang_key == "brainfuck":
        depth = 0
        for ch in text:
            depth += (ch == "[") - (ch == "]")
            if depth < 0:
                break
        ok = depth == 0
        return SyntaxCheck(ok, "köşeli ayraç denetimi", "" if ok else "[ ] dengesiz")
    if lang_key not in _BUILDERS and lang_key not in ("typescript",):
        return SyntaxCheck(None)
    filename = _filename_for(lang_key)
    if lang_key == "java":
        m = _JAVA_PUBLIC.search(text)
        if m:
            filename = m.group(1) + ".java"
    workdir = Path(tempfile.mkdtemp(prefix="nexus-check-"))
    try:
        if not text.endswith("\n"):
            text += "\n"
        with open(workdir / filename, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        got = _syntax_steps(lang_key, workdir, filename)
        if got is None:
            return SyntaxCheck(None)
        tool, steps = got
        with _HeavySlot(tool in HEAVY_TOOLCHAINS):
            for step in steps:
                rc, out, err, timed_out = _exec(step, workdir, timeout, b"")
                if timed_out:
                    return SyntaxCheck(False, tool, "denetim süre sınırını aştı")
                if rc != 0:
                    msg = (err.strip() or out.strip()).replace(str(workdir), "").strip()
                    return SyntaxCheck(False, tool, msg[:600])
        return SyntaxCheck(True, tool)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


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
