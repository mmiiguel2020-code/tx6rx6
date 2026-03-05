@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python no encontrado en PATH.
  pause
  exit /b 1
)

set "SCRIPT=%~dp0hid_to_midi.py"
set "PORT_NAME=HID2MIDI"

echo Esperando puerto MIDI virtual "%PORT_NAME%"...
:wait_port
set "PORT_OK="
for /f "delims=" %%P in ('python "%SCRIPT%" --list-only 2^>nul ^| findstr /I "%PORT_NAME%"') do set "PORT_OK=1"

if not defined PORT_OK (
  echo Aun no aparece "%PORT_NAME%". Abre loopMIDI y crealo. Reintentando en 2s...
  timeout /t 2 /nobreak >nul
  goto wait_port
)

echo Iniciando puente HID -^> MIDI...
python "%SCRIPT%" --port "%PORT_NAME%" --channel 10 --base-note 36 --print-map

echo.
echo Proceso finalizado.
pause
