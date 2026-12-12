@echo off
chcp 65001 >nul
setlocal
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
rem Uretilen dosyalar (video, 3B, sayfa) USB'deki "ciktilar" klasorune yazilir.
set "NEXUS_OUT=%~dp0ciktilar"
cd /d "%~dp0"

set "PY_EXE=%~dp0..\PythonPortable\Python314\python.exe"
if not exist "%PY_EXE%" (
    set "PY_EXE=python"
)

echo Nexus Terminal AI baslatiliyor...
"%PY_EXE%" -m nexus.main %*
pause
