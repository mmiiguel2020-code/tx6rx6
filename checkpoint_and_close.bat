@echo off
setlocal
set NOTE=
set /p NOTE=Nota para el checkpoint antes de cerrar [cierre de sesion]: 
if "%NOTE%"=="" set NOTE=cierre de sesion
powershell -ExecutionPolicy Bypass -File "%~dp0tools\checkpoint\save_session.ps1" -Note "%NOTE%"
if errorlevel 1 (
  echo.
  echo Fallo el checkpoint. Revisa la terminal antes de cerrar.
  pause
  exit /b 1
)
echo.
echo Checkpoint completado. Ya puedes cerrar VS Code o apagar la laptop.
pause
