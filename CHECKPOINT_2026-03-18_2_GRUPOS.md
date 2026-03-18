# Checkpoint 2026-03-18: Dos grupos de botones MIDI

## Estado actual
- Firmware USB ([src/main.cpp](src/main.cpp)): Compilado y subido a placa.
- Script FL Studio ([fl_studio/device_ESP32S3_MuteLED.py](fl_studio/device_ESP32S3_MuteLED.py)): Modo 2 grupos.
- ESP-NOW TX/RX: Sincronizados con lógica de 2 grupos.

## Mapeo físico confirmado
- **Grupo excluyente (1-de-6):**
  - Botones 1..6: IO4, IO5, IO6, IO7, IO15, IO16
  - CC: 30..35
  - Comportamiento: solo 1 LED activo; pulsar otro apaga el anterior; repetir el mismo no cambia.
- **Grupo on/off independiente:**
  - Botones 7..12: IO8, IO9, IO10, IO11, IO12, IO13
  - CC: 20..25
  - Comportamiento: cada pulsación alterna su estado; múltiples pueden quedar ON.

## Lógica implementada
### USB (src/main.cpp)
- `setExclusiveMomentarySelection()`: mantiene selección excluyente sin repetición.
- `handleMomentaryNotes()`: dispara solo al presionar (no al soltar).
- `handleToggleCCs()`: alterna toggleState por pulsación descendente.
- Estado inicial: grupo on/off en OFF (todos los toggles inician en 0).

### FL Studio (device_ESP32S3_MuteLED.py)
- `ENABLE_MOMENTARY_INPUT = True`: CC30..35 habilitados.
- `MOMENTARY_EXCLUSIVE_LATCH = True`: aplica lógica exclusiva.
- `_set_exclusive_track()`: evita repetición del mismo botón.
- CC20..25 procesados como on/off independiente sin exclusividad.

### RX (ESP-NOW)
- `applyPacketToMidi()`: interpreta máscaras de TX.
- Grupo excluyente: busca un solo bit activo en `momentaryMask`, apaga anterior, enciende nuevo.
- Grupo on/off: procesa cada bit de `toggleMask` como independiente.

## Commits registrados
1. `f93728c` — feat: 2 grupos de botones MIDI (excluyente + on/off independiente)
2. `ad06205` — feat: RX con lógica de 2 grupos (excluyente + on/off)

## Próximo paso
1. Probar en FL Studio 25 con el firmware nuevo en la placa.
2. Validar secuencia:
   - Grupo excluyente: pulsar botón 1 → encendido, pulsar botón 2 → apaga 1 y enciende 2, repetir botón 2 → sin cambio.
   - Grupo on/off: pulsar botón 7 → encendido, pulsar botón 8 → ambos encendidos, pulsar botón 7 de nuevo → apagado, botón 8 sigue ON.

## Notas
- Dos archivos nuevos sin seguimiento: `fl_studio/device_AAA_ESP32.py`, `fl_studio/device_ESP32S3_Test3.py` (borrar si no son necesarios).
- Monitor serial disponible si es necesario debugging.
