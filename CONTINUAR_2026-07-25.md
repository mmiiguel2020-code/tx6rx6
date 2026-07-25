CONTINUAR — tx6rx6 (guardado local 25 jul 2026, antes de reiniciar laptop)
==========================================================================

Repo local
----------
C:\Users\MIGUEL\clon de git tx rx\tx6rx6

GitHub
------
https://github.com/mmiiguel2020-code/tx6rx6

Síntoma al cerrar sesión
------------------------
- Windows SÍ reconoce RX como `ESP32-S3 MIDI Controller` (USB MIDI OK).
- TX: al pulsar botón, LED azul parpadea → TX vivo y envía.
- RX: no confirma recepción / no mutea en FL.
- Conclusión: el corte está en enlace ESP-NOW TX→RX (o RX no aplica paquetes),
  NO en el reconocimiento USB. Ser MIDI en Windows ≠ radio OK.
- FL Studio se bugueó durante la prueba.
- AutoHotkey activo era PlayCumbia-FL-Hold0.ahk (solo tecla 9) → no toca MIDI.
- loopMIDI NO instalado tras el restablecimiento de Windows (solo hace falta
  para LiveStructures / presets tocada, no para TX/RX USB directo).

Firmware de trabajo
-------------------
Carpeta:
  midi 2 placas 6mas6 inalambrico espnow\

Subir:
  RX (USB a laptop):  pio run -e esp32s3_rx -t upload
  TX (cargador/otra USB): pio run -e esp32s3_tx -t upload

Si falla upload: BOOT + RESET, soltar BOOT, reintentar.

Cuando vuelvas — checklist
--------------------------
1. Abrir FL solo después de probar radio.
2. Power-cycle RX (USB) + TX (alimentación).
3. Si TX LED sí y mute no → reflash RX y luego TX con el mismo firmware.
4. En FL: habilitar SOLO RX Input+Output, mismo Port, script ESP32S3_MuteLED.
5. Desactivar temporalmente LiveStructures en ese puerto si estorba.

Proyecto relacionado
--------------------
Documents\presets tocada\  (LiveStructures / click Channel Rack)
Escritorio: Presets tocada.lnk
