# FL Studio + ESP32-S3 (Mute + LED feedback)

## Mapa usado
- CC 20..25 (canal MIDI 1) -> Mute tracks 1..6
- Valor >= 64 -> mute ON
- Valor < 64 -> mute OFF
- FL devuelve el mismo CC 20..25 para feedback a la ESP32

## Firmware ESP32
Ya está configurado para:
- Enviar CC 30..35 con 6 botones momentáneos
- Enviar CC 20..25 con 6 botones toggle físicos
- Recibir CC 20..25 desde FL y actualizar `toggleState` (6 tracks)
- Sin potenciómetros
- Sin control de LED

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
   - `ESP32-S3 MIDI Controller` -> script `ESP32S3_MuteLED` (mutes CC 20..25 / 30..35)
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
