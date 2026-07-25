CONTINUAR — tx6rx6 (guardado local 25 jul 2026, antes de reiniciar PC)
======================================================================

Repo local
----------
C:\Users\MIGUEL\clon de git tx rx\tx6rx6
Rama: feature/tx-espnow-upload

GitHub
------
https://github.com/mmiiguel2020-code/tx6rx6

Diagnóstico (25 jul)
--------------------
- TX LED + RX LED parpadean al pulsar → ESP-NOW OK.
- Windows ve `ESP32-S3 MIDI Controller`.
- Monitor WinMM (`tools/rx/midi_listen_esp32.py`): **0 mensajes MIDI**.
- Conclusión: radio OK; **USB MIDI del RX no entrega CC** a la PC.
- FL no es la única causa (aunque había scripts en carpeta equivocada).

FL Studio — rutas de scripts
----------------------------
FL usa (factory controllers aquí):
  OneDrive2\Documentos\Image-Line\FL Studio\Settings\Hardware\

También hay copia en:
  Documents\Image-Line\FL Studio\Settings\Hardware\

Script: ESP32-S3 MIDI Controller / ESP32S3_MuteLED
Usuario iba a **reinstalar FL** antes de este reinicio.

Firmware pendiente de subir al RX
---------------------------------
Cambios locales en:
  midi 2 placas 6mas6 inalambrico espnow\src\main.cpp
  - LED RX al recibir (verde si USB montado, rojo si no)
  - Reenvío de estado al remount USB MIDI
  - FastLED también en env esp32s3_rx

Subir RX:
1. Cerrar FL
2. BOOT + RESET + soltar BOOT en placa RX
3. pio run -e esp32s3_rx -t upload
   (desde carpeta midi 2 placas 6mas6 inalambrico espnow)

Prueba sin FL
-------------
python tools/rx/midi_listen_esp32.py
(pulsar TX durante ~20s; debe listar CC)

Cuando vuelvas
--------------
1. Terminar reinstall FL si quedó a medias.
2. Probar mute; si falla → reflash RX en boot.
3. Verificar scripts en carpeta OneDrive2 Hardware.

## Reparar MIDI sin reiniciar PC (25 jul noche)
Escritorio: Reparar ESP32 MIDI.lnk
Script: tools/rx/reparar_esp32_midi.ps1
Bat: tools/rx/Reparar ESP32 MIDI.bat
Commit: cf82375
Uso: LEDs OK pero FL no mutea -> doble clic acceso directo (Admin) -> pulsar TX en prueba -> abrir FL.

