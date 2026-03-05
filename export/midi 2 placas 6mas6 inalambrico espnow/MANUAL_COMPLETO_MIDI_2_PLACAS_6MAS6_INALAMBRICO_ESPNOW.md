# Manual completo — MIDI 2 placas 6mas6 inalámbrico ESP-NOW

Fecha: 2026-03-03  
Proyecto: ESP32-S3 TX + RX para control MIDI en FL Studio

---

## 1) Objetivo del sistema

Este sistema usa **2 placas ESP32-S3**:

- **TX (emisor)**: lee 12 controles físicos (6 momentáneos + 6 toggles) y envía estados por **ESP-NOW**.
- **RX (receptor)**: recibe estados por ESP-NOW y los convierte a **USB MIDI** para FL Studio.

Uso principal:
- Controlar mute de tracks en FL Studio con mapeo estable 6x6.

---

## 2) Arquitectura general

1. El TX escanea botones con debounce.
2. El TX arma un paquete (`momentaryMask`, `toggleMask`) y lo transmite por ESP-NOW.
3. El RX recibe el paquete y lo aplica como CC MIDI USB:
   - Momentáneos: CC 30..35
   - Toggles: CC 20..25
4. FL Studio recibe esos CC en el puerto MIDI del RX.
5. Script de FL enruta CC 20..25 a mute tracks 1..6 y devuelve feedback.

---

## 3) Estado técnico actual (validado)

- Placa: `esp32-s3-devkitc-1`
- Framework: Arduino + TinyUSB
- Entorno: PlatformIO
- Firmware estable con corrección anti-bloqueo FL en RX:
  - El RX procesa paquete recibido fuera del callback (en `loop`) para mayor estabilidad.
  - El RX drena MIDI IN del host para evitar acumulación.
- Nombre USB del RX:
  - `ESP32-S3 MIDI Controller`

---

## 4) Mapeo MIDI definitivo

### 4.1 TX -> RX -> FL

- **Momentáneos**: CC `30,31,32,33,34,35`
- **Toggles**: CC `20,21,22,23,24,25`
- Canal MIDI firmware: `1`

### 4.2 FL Studio script

- CC 20..25 -> Mute tracks 1..6
- `value >= 64` = ON
- `value < 64` = OFF
- Feedback de FL usa los mismos CC 20..25

---

## 5) Conexión física (TX)

Todas las entradas están como `INPUT_PULLUP`:
- Estado activo = pin a GND.
- No requiere resistencias externas para pulsadores/switches simples.

### 5.1 Momentáneos (6)

- BTN1: GPIO4  <-> GND
- BTN2: GPIO5  <-> GND
- BTN3: GPIO6  <-> GND
- BTN4: GPIO7  <-> GND
- BTN5: GPIO15 <-> GND
- BTN6: GPIO16 <-> GND

### 5.2 Toggles (6)

- SW1: GPIO8  <-> GND
- SW2: GPIO9  <-> GND
- SW3: GPIO10 <-> GND
- SW4: GPIO11 <-> GND
- SW5: GPIO12 <-> GND
- SW6: GPIO13 <-> GND

### 5.3 Alimentación recomendada

- **RX**: USB a laptop (MIDI con FL).
- **TX**: USB a cargador de pared (evita conflictos de puertos/dispositivos en Windows).

---

## 6) Archivos clave del proyecto

- Firmware principal: `src/main.cpp`
- Config PlatformIO: `platformio.ini`
- Script FL: `fl_studio/device_ESP32S3_MuteLED.py`
- Guía FL: `fl_studio/FL_STUDIO_SETUP.md`
- Inicio rápido: `SESSION_START.md`
- Historial recuperado: `HISTORIAL_RECUPERADO.md`
- Instrucciones persistentes Copilot: `.github/copilot-instructions.md`

---

## 7) Compilación y carga (PlatformIO)

## 7.1 Compilar

- Todo (env por defecto):
  - `pio run`
- Solo RX:
  - `pio run -e esp32s3_rx`
- Solo TX:
  - `pio run -e esp32s3_tx`

## 7.2 Upload

- RX:
  - `pio run -e esp32s3_rx -t upload`
- TX:
  - `pio run -e esp32s3_tx -t upload`

## 7.3 Monitor serie (opcional)

- `pio device monitor -b 115200`

---

## 8) Flujo recomendado de operación diaria

1. Conectar RX a laptop.
2. Alimentar TX con cargador de pared.
3. Abrir FL Studio.
4. En MIDI Settings habilitar **solo RX** (`ESP32-S3 MIDI Controller`) con mismo Port en Input/Output.
5. Probar toggles 20..25 y momentáneos 30..35.

---

## 9) Configuración FL Studio detallada

1. Copiar script:
   - `device_ESP32S3_MuteLED.py` a:
   - `%USERPROFILE%\\Documents\\Image-Line\\FL Studio\\Settings\\Hardware\\`
2. Abrir FL -> `Options > MIDI Settings`.
3. Input: habilitar `ESP32-S3 MIDI Controller`.
4. Output: habilitar `ESP32-S3 MIDI Controller`.
5. Controller type: `ESP32S3_MuteLED`.
6. Usar el mismo Port para Input y Output.

---

## 10) Recuperación de fallos (playbook)

## 10.1 FL Studio se queda en la fruta (splash)

1. Cerrar FL (si hace falta, terminar proceso).
2. Desactivar temporalmente script renombrando:
   - `device_ESP32S3_MuteLED.py` -> `device_ESP32S3_MuteLED.py.off`
3. Abrir FL sin ESP conectadas.
4. Si sigue bloqueado: usar `fldiagnostic.exe` y hacer reset de settings.
5. Reabrir FL y reconectar primero RX.

## 10.2 Upload falla por puerto/timeout

Síntoma: se queda en `Serial port COMx` o `Write timeout`.

Solución:
1. Modo boot manual:
   - Mantener `BOOT`
   - Pulsar `RESET`
   - Soltar `RESET`
   - Esperar 1-2 s
   - Soltar `BOOT`
2. Reintentar upload del env correcto (`esp32s3_rx` o `esp32s3_tx`).

## 10.3 TX no controla FL

1. Confirmar que RX sí aparece en FL como `ESP32-S3 MIDI Controller`.
2. Reflashear TX:
   - `pio run -e esp32s3_tx -t upload`
3. Power cycle: primero RX, luego TX.
4. TX en cargador de pared.

---

## 11) Validación rápida (checklist)

- [ ] FL abre sin congelarse.
- [ ] RX detectado como `ESP32-S3 MIDI Controller`.
- [ ] Input y Output de RX habilitados con mismo Port.
- [ ] Toggle TX muta tracks 1..6.
- [ ] Cambiar mute con mouse en FL no congela el sistema.
- [ ] TX alimentado externamente, RX por USB a laptop.

---

## 12) Guía para modificar mapeos o escalar a otras placas

## 12.1 Cambiar CC

En `src/main.cpp`:
- `MOMENTARY_CCS[6]`
- `TOGGLE_CCS[6]`

Luego sincronizar cambios en:
- `fl_studio/device_ESP32S3_MuteLED.py`
- `fl_studio/FL_STUDIO_SETUP.md`
- `.github/copilot-instructions.md`

## 12.2 Cambiar pines

En `src/main.cpp`:
- `MOMENTARY_PINS[6]`
- `TOGGLE_PINS[6]`

Verificar que sean GPIO válidos en tu variante de ESP32-S3.

## 12.3 Agregar más botones

- Aumentar arrays de pines/CC y lógica de máscara (actualmente 6 bits para cada grupo).
- Si superas 8 por grupo, ampliar estructura de paquete (`EspNowStatePacket`).
- Mantener compatibilidad de versión (`PACKET_VERSION`).

## 12.4 Migrar a otras placas

- Clonar este proyecto y cambiar `board` en `platformio.ini`.
- Revisar soporte TinyUSB/MIDI para la placa objetivo.
- Ajustar flags USB (`ARDUINO_USB_*`) según plataforma.
- Verificar disponibilidad real de GPIO elegidos.

---

## 13) Git, snapshots y recuperación

Comandos útiles:

- Guardar snapshot:
  - `git add -A`
  - `git commit -m "snapshot: estado estable"`
- Ver historial:
  - `git log --oneline --decorate -n 20`
- Volver a commit:
  - `git reset --hard <commit>`

Checkpoint histórico conocido:
- `cdbac4a` (estado estable previo)

---

## 14) Notas de buenas prácticas

- Mantener solución MVP estable antes de agregar features.
- Evitar fijar COM en `platformio.ini` si Windows cambia puertos.
- Probar cambios primero con RX solo, luego integrar TX.
- Documentar cada cambio de mapeo en firmware + FL + instrucciones.

---

## 15) Procedimiento express de recuperación (resumen)

1. FL bloqueado -> desactivar script `.py` temporalmente.
2. Confirmar RX estable en FL.
3. Flashear RX (`esp32s3_rx`) y TX (`esp32s3_tx`) en boot manual si hace falta.
4. RX a laptop, TX a cargador.
5. Reactivar script FL cuando todo esté estable.

---

## 16) Archivos incluidos en este paquete comprimido

- `MANUAL_COMPLETO_MIDI_2_PLACAS_6MAS6_INALAMBRICO_ESPNOW.md`
- `src/main.cpp`
- `platformio.ini`
- `fl_studio/device_ESP32S3_MuteLED.py`
- `fl_studio/FL_STUDIO_SETUP.md`
- `SESSION_START.md`
- `HISTORIAL_RECUPERADO.md`
- `.github/copilot-instructions.md`

---

Fin del manual.