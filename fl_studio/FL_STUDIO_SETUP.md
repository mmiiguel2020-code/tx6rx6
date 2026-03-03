# FL Studio + ESP32-S3 (Mute + LED feedback)

## Mapa usado
- CC 20..27 (canal MIDI 1) -> Mute tracks 1..8
- Valor >= 64 -> mute ON
- Valor < 64 -> mute OFF
- FL devuelve el mismo CC 20..27 para feedback a la ESP32

## Firmware ESP32
Ya está configurado para:
- Enviar CC 20..25 con 6 botones toggle físicos
- Recibir CC 20..27 desde FL y actualizar `toggleState` (8 tracks)
- LED RGB integrado:
  - Amarillo: botón toggle físicamente presionado
  - Azul: hay al menos un mute activo en tracks 1..8 (feedback de FL)
  - Verde: nota momentánea presionada

## Instalar script en FL Studio
1. Copia `device_ESP32S3_MuteLED.py` a:
   - `%USERPROFILE%\\Documents\\Image-Line\\FL Studio\\Settings\\Hardware\\`
2. Abre FL Studio > Options > MIDI Settings.
3. En **Input**: habilita `ESP32-S3 MIDI Controller`.
4. En **Output**: habilita `ESP32-S3 MIDI Controller`.
5. En Controller type, selecciona `ESP32S3_MuteLED`.
6. Usa el mismo número de **Port** en Input y Output.

## Prueba rápida
1. Reinicia FL Studio.
2. Presiona un toggle físico (CC20..25) en la ESP32 para tracks 1..6.
3. Verifica que mutea el track correspondiente.
4. Cambia mute con mouse en FL (tracks 1..8): el estado debe volver a la ESP32 (LED azul si hay mutes activos).

## Subir firmware
Desde este proyecto:
- `pio run -t upload`

Luego monitor serie (opcional):
- `pio device monitor -b 115200`
