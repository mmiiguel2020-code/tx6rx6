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

## Prueba rápida
1. Reinicia FL Studio.
2. Presiona una tecla del teclado asignada al script (por defecto C4 / MIDI note 60) para iniciar la pista.
3. Verifica que la canción empieza a reproducirse en loop a 112 BPM.
4. Presiona un toggle físico (CC20..25) en la ESP32 para seleccionar un tono de guitarra.
5. Solo un tono debe quedar activo a la vez: el script mutea los otros 5 tonos automáticamente.
6. El LED correspondiente al tone activo debe encenderse en la ESP32.

## Cómo funciona ahora
- La tecla del teclado dispara el inicio de la pista en FL Studio.
- Los samples de guitarra se asignan a 6 tracks exclusivas en el mixer.
- El TRX MIDI envía CC20..25 para elegir el tono activo.
- El tono activo acompaña la pista en tiempo, y los demás tonos quedan apagados.

## Configuración recomendada en FL Studio
1. Asigna los 6 samples de guitarra a 6 canales/mixer tracks independientes.
2. Deja la pista de batería en un canal separado.
3. Usa la tecla C4 (o cambia `START_NOTE` en el script) para iniciar la reproducción.
4. Asegúrate de que el proyecto está en 112 BPM.
5. Verifica que tu controlador MIDI está en el mismo Port Input/Output.

## Subir firmware
Desde este proyecto:
- `pio run -t upload`

Luego monitor serie (opcional):
- `pio device monitor -b 115200`
