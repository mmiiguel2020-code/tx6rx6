# Instrucciones del proyecto (persistentes para Copilot)

## Objetivo actual
Controlador USB MIDI para ESP32-S3 con integración en FL Studio.

## Estado técnico
- Placa: esp32-s3-devkitc-1
- Framework: Arduino + TinyUSB
- Entorno: PlatformIO
- Puerto serial: usar autodetección (no fijar COM mientras cambia en Windows)

## Firmware
- Archivo principal: src/main.cpp
- MIDI OUT:
  - CC de botones momentáneos: 30..35
  - CC de toggles físicos on/off: 20..25
- Mapa físico actual de botones:
  - Grupo excluyentes (6):
    - Botón 1: IO4 ↔ GND
    - Botón 2: IO5 ↔ GND
    - Botón 3: IO6 ↔ GND
    - Botón 4: IO7 ↔ GND
    - Botón 5: IO15 ↔ GND
    - Botón 6: IO16 ↔ GND
  - Grupo otros 6:
    - Botón 7: IO8 ↔ GND
    - Botón 8: IO9 ↔ GND
    - Botón 9: IO10 ↔ GND
    - Botón 10: IO11 ↔ GND
    - Botón 11: IO12 ↔ GND
    - Botón 12: IO13 ↔ GND
- Lógica de grupos:
  - CC 30..35: grupo excluyente (solo uno activo; repetir el mismo botón no cambia)
  - CC 20..25: grupo on/off independiente (cada botón alterna su propio estado)
- MIDI IN (feedback): CC 20..25 actualiza estado de mute para FL
- Sin potenciómetros
- Sin control de LED

## FL Studio
- Script base: fl_studio/device_ESP32S3_MuteLED.py
- Mapeo actual en script:
  - CC 20..25 -> tracks 1..6 (mute)
  - Feedback de FL -> mismo CC de regreso al controlador

## Git Workflow (desde 2026-03-18)
**REGLA: TODO se registra en git. Cada tarea = rama + commit.**

### Cierre de sesión
- Antes de cerrar VS Code o apagar la laptop, ejecutar la tarea `Checkpoint: Save Session Before Close`.
- Esa tarea genera/actualiza `SESSION_CHECKPOINT.md`, hace `git add -A` y crea un commit automático de checkpoint.
- No cerrar la sesión de trabajo dejando cambios sin checkpoint en git.
- Alternativa rápida: ejecutar `checkpoint_and_close.bat` desde la raíz del repo.
- Si ya hay remoto configurado, usar `Checkpoint: Save Session + Push` para guardar y subir en un solo paso.

### Branches activas
- `feature/tx-espnow-upload` - Subida de TX (bloqueado por puerto COM)
- `feature/rx-espnow-upload` - Subida de RX (depende de TX)
- `feature/fl-studio-script-2groups` - Script FL actualizado
- `master` - Rama principal (merges validados)

### Flujo de trabajo
1. Crear rama para tarea: `git checkout -b feature/descripcion`
2. Hacer cambios
3. Commit descriptivo: `git commit -m "feat/fix: descripción del cambio"`
4. Merge a master solo después de validación: `git merge feature/...`

### Flujo TX
- Trabajar TX en `feature/tx-espnow-upload`.
- Para subir TX y dejar registro git aunque falle, usar la tarea `TX: Upload With Git Checkpoint`.
- Esa tarea intenta `pio run -e esp32s3_tx -t upload` dentro de `midi 2 placas 6mas6 inalambrico espnow` y luego crea checkpoint con resultado `OK` o `FAILED`.

### Commits recientes
- ee750d9: session: 2026-03-18 diagnosing TX serial port issue
- ad06205: feat: RX con lógica de 2 grupos
- f93728c: feat: 2 grupos de botones MIDI

## Reglas para cambios futuros
- Mantener solución simple y estable (MVP).
- No romper mapeos CC existentes sin documentar.
- Cuando se cambie mapeo, actualizar también:
  - fl_studio/FL_STUDIO_SETUP.md
  - este archivo de instrucciones.
  - **Registrar en git: `git commit -m "docs: updated mapeo in FL_STUDIO_SETUP.md"`**

## Comandos frecuentes
- Compilar: `pio run`
- Subir: `pio run -t upload`
- Monitor: `pio device monitor -b 115200`
- Checkpoint antes de cerrar: `powershell -ExecutionPolicy Bypass -File .\tools\checkpoint\save_session.ps1 -Note "cierre de sesion"`
- Checkpoint + push: `powershell -ExecutionPolicy Bypass -File .\tools\checkpoint\save_and_push_session.ps1 -Note "cierre de sesion"`
- TX con checkpoint git: `powershell -ExecutionPolicy Bypass -File .\tools\tx\upload_tx_with_git.ps1 -Note "subida TX"`
- Git status: `git status`
- Commit: `git commit -am "mensaje descriptivo"`
- Ver historial: `git log --oneline -10`
