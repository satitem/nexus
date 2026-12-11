@echo off
chcp 65001 >nul
setlocal
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"

set "PY_EXE=%~dp0..\PythonPortable\Python314\python.exe"
if not exist "%PY_EXE%" (
    set "PY_EXE=python"
)

echo Nexus Web baslatiliyor...
"%PY_EXE%" "%~dp0web_server.py" --host 0.0.0.0 --port 8000
pause
