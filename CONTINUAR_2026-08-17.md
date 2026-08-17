CONTINUAR — 17 ago 2026 (audio OK, sin scripts FL)
==================================================

FIRMWARE (activo)
-----------------
Carpeta: midi 2 placas 6mas6 inalambrico espnow\
- Grupo 4 (5 botones excluyentes): CC 25,70,71,72,73 LED cian
- Independientes: CC 74-80
- Kits / pareja / trio: igual que antes
Ver MAPA_BOTONES.txt

FL STUDIO (critico)
-------------------
Causa de saturacion con sesion vacia: driver de audio en
OUT 1-2 DirectSound (buffer ~223), NO el ESP32.
Arreglo: Options > Audio > UMC ASIO Driver, buffer ~512, 48 kHz.

MIDI:
- Controller type = (none)  [ESP32 no debe aparecer en type]
- Input ESP32 ON
- Output ESP32 OFF (sin numero de port; ojo a fila
  '2 - ESP32-S3 MIDI Controller')
- NO scripts device_*.py del ESP32
- NO Override Global Links (no hace falta)
- Link to controller por proyecto: OK

Proyecto vivo: el usuario guarda copia en carpeta nueva.
Referencia limpia: Desktop\SESION NUEVA\LIVE LISTO BUENO.flp
(NO usar LIVE LISTO editado a binario).

Carpeta herramientas limpia (local, no este repo):
  Documents\esp32-live\
