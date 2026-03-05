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
- MIDI IN (feedback): CC 20..25 actualiza estado de mute para FL
- Sin potenciómetros
- Sin control de LED

## FL Studio
- Script base: fl_studio/device_ESP32S3_MuteLED.py
- Mapeo actual en script:
  - CC 20..25 -> tracks 1..6 (mute)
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
