# Inicio rápido de sesión

Cuando abras VS Code de nuevo, usa este prompt al iniciar chat:

Quiero continuar este proyecto ESP32-S3 MIDI + FL Studio. Lee .github/copilot-instructions.md y FL_STUDIO_SETUP.md, verifica platformio.ini y src/main.cpp, luego dime el estado actual y siguiente paso recomendado.

## Qué revisar primero

1. Confirmar puerto actual: pio device list
2. Compilar: pio run
3. Subir: pio run -t upload
4. Monitor (opcional): pio device monitor -b 115200

## Qué ya está hecho

- Firmware con MIDI IN + MIDI OUT
- Script FL Studio copiado y listo
- Mapeo de mute con feedback LED

## Si vuelve a fallar upload

- Entrar en modo boot (mantener BOOT, tocar RESET, soltar BOOT)
- Reintentar upload
- Evitar puertos COM fijos mientras Windows cambia la enumeración

## Historial recuperado

- Ver resumen cronológico: [HISTORIAL_RECUPERADO.md](HISTORIAL_RECUPERADO.md)

## Estado estable validado (2026-03-03)

- RX USB en laptop, TX alimentado con cargador de pared.
- En FL Studio habilitar solo el RX (`ESP32-S3 MIDI Controller`) en Input/Output con el mismo Port.
- Si FL se traba al iniciar, desactivar temporalmente `device_ESP32S3_MuteLED.py` (renombrar a `.off`) y abrir FL sin dispositivos conectados.
- Firmware a usar:
	- RX: `pio run -e esp32s3_rx -t upload`
	- TX: `pio run -e esp32s3_tx -t upload`
- Si falla upload por puerto serie, usar modo boot manual (BOOT + RESET) y reintentar.
