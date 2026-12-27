@echo off
setlocal
title Dreaming AI
cd /d "%~dp0"

echo.
echo  The AI now lives through one week, sleeps seven nights and takes three exams.
echo  Leave this window open. If it stops, double-click the file again: it goes on where it stopped.
echo.

set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1 && set "PY=python"
if not defined PY (
  echo  Python 3.10 or newer is missing. Install it from https://www.python.org/downloads/
  echo  and tick "Add python.exe to PATH". Then open this file again.
  goto end
)

where ollama >nul 2>&1
if errorlevel 1 (
  echo  Ollama is missing. Install it from https://ollama.com/download
  echo  Then open this file again.
  goto end
)
ollama list >nul 2>&1
if errorlevel 1 (
  echo  Ollama is not running. Open Ollama from the Start menu, then open this file again.
  goto end
)

ollama show local-ai >nul 2>&1
if errorlevel 1 (
  echo  Getting the free AI model. If you do not have it yet, this downloads about 1.9 GB, once.
  ollama create local-ai -f Modelfile
  if errorlevel 1 goto end
)

%PY% experiment.py

:end
echo.
pause
