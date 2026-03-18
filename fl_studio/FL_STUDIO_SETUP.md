# FL Studio + ESP32-S3 (Mute + LED feedback)

## Mapa usado
- Grupo excluyente: CC 30..35 (canal MIDI 1) -> tracks 1..6 (solo uno activo)
- Grupo on/off independiente: CC 20..25 (canal MIDI 1) -> tracks 1..6
- FL devuelve CC 20..25 para feedback del grupo on/off

## Firmware ESP32
Ya está configurado para:
- Enviar CC 30..35 con 6 botones momentáneos
- Enviar CC 20..25 con 6 botones toggle físicos
- Recibir CC 20..25 desde FL y actualizar `toggleState` (6 tracks)
- Sin potenciómetros
- Sin control de LED

## Mapa físico de botones
- Grupo excluyentes (CC 30..35):
   - Botón 1: IO4 ↔ GND
   - Botón 2: IO5 ↔ GND
   - Botón 3: IO6 ↔ GND
   - Botón 4: IO7 ↔ GND
   - Botón 5: IO15 ↔ GND
   - Botón 6: IO16 ↔ GND
- Grupo otros 6 (CC 20..25):
   - Botón 7: IO8 ↔ GND
   - Botón 8: IO9 ↔ GND
   - Botón 9: IO10 ↔ GND
   - Botón 10: IO11 ↔ GND
   - Botón 11: IO12 ↔ GND
   - Botón 12: IO13 ↔ GND

## Instalar script en FL Studio
1. Copia `device_ESP32S3_MuteLED.py` a:
   - `%USERPROFILE%\\Documents\\Image-Line\\FL Studio\\Settings\\Hardware\\`
2. Abre FL Studio > Options > MIDI Settings.
3. En **Input**: habilita `ESP32-S3 MIDI Controller`.
4. En **Output**: habilita `ESP32-S3 MIDI Controller`.
5. En Controller type, selecciona `ESP32S3_MuteLED`.
6. Usa el mismo número de **Port** en Input y Output.

## Importante: teclado laptop + teclado HID (piano)
- El script `ESP32S3_MuteLED` ahora escucha solo **canal MIDI 1** (ESP32), para evitar cruces.
- Si usas `tools/hid2midi`, configúralo en otro puerto virtual (ejemplo `HID2MIDI`) y en FL déjalo como **Generic controller** o como entrada de notas, **sin** asignarle `ESP32S3_MuteLED`.
- Mantén puertos separados:
   - `ESP32-S3 MIDI Controller` -> script `ESP32S3_MuteLED` (CC 30..35 excluyente + CC 20..25 on/off)
   - `HID2MIDI` -> notas para piano/SSD5
- Para el teclado de laptop en FL, activa `Typing keyboard to piano` (`Ctrl+T`).

## Prueba rápida
1. Reinicia FL Studio.
2. Presiona un toggle físico (CC20..25) en la ESP32.
3. Verifica que mutea el track correspondiente.
4. Cambia mute con mouse en FL (tracks 1..6): el estado debe volver a la ESP32 por feedback CC.

## Subir firmware
Desde este proyecto:
- `pio run -t upload`

Luego monitor serie (opcional):
- `pio device monitor -b 115200`
