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
