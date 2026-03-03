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
  - Notes: 60..65 desde botones momentáneos
  - CC de toggles físicos: 20..25
  - Potes: CC 1, 7, 11
- MIDI IN (feedback): CC 20..27 actualiza estado de mute para FL
- LED RGB integrado:
  - Amarillo: botón toggle físicamente presionado
  - Azul: existe algún mute activo por feedback FL
  - Verde: botón momentáneo presionado

## FL Studio
- Script base: fl_studio/device_ESP32S3_MuteLED.py
- Mapeo actual en script:
  - CC 20..27 -> tracks 1..8 (mute)
  - Feedback de FL -> mismo CC de regreso al controlador

## Reglas para cambios futuros
- Mantener solución simple y estable (MVP).
- No romper mapeos CC existentes sin documentar.
- Cuando se cambie mapeo, actualizar también:
  - fl_studio/FL_STUDIO_SETUP.md
  - este archivo de instrucciones.

## Comandos frecuentes
- Compilar: pio run
- Subir: pio run -t upload
- Monitor: pio device monitor -b 115200
