# Diagnóstico TX Serial Port - 2026-03-18

## Problema
**TX no puede ser detectada en ningun puerto COM de Windows.**

## Puertos testeados
| Puerto | Tipo | Probado | Resultado | Estado Windows |
|--------|------|---------|-----------|---|
| COM4 | ESP32-S3 (VID_303A) | ✓ | "doesn't exist" | No encontrado |
| COM5 | ESP32-S3 (VID_303A) | ✓ | "doesn't exist" | No encontrado |
| COM10 | ESP32-S3 (VID_303A) | ✓ | "doesn't exist" | En registro pero inactivo |
| COM14 | ESP32-S3 (VID_303A) | ✓ | "doesn't exist" | No encontrado |
| COM6 | CH343 USB Serial | ✓ | "doesn't exist" | No encontrado |
| COM11 | CH343 USB Serial | ✓ | "doesn't exist" | No encontrado |
| COM8 | Intel Management | - | Sí existe pero es Intel SOL | No es TX |

## Diagnóstico de Hardware
**Problema raíz: TX no aparece en Windows como dispositivo USB.**

### Posibles causas
1. **Cable USB desconectado o defectuoso**
   - Verificar conexión física del cable a TX
   - Intentar cable diferente
   - Probar en otro puerto USB del laptop

2. **TX sin alimentación**
   - Verificar que TX tiene 5V/GND
   - Mirar si hay LED encendido en TX
   - Medir voltaje con multímetro

3. **TX en BOOTLOADER mode**
   - Necesita: Puente BOOT a GND + presionar RESET
   - Esperar unos segundos sin soltar
   - Luego soltar BOOT primero
   - Intentar upload nuevamente

4. **Drivers USB no instalados**
   - Si aparece "Dispositivo desconocido" en Gestor de Dispositivos
   - Instalar drivers de CH340/PL2303 según chipset
   - O drivers Espressif ESP32

## Recomendaciones
1. **Verifica el hardware:**
   ```
   - ¿TX está enchufada?
   - ¿Cable está conectado a TX?
   - ¿TX tiene alimentación (LED)?
   ```

2. **Test bootloader mode:**
   ```
   - Mantén pulsado BOOT (GND)
   - Presiona RESET una vez
   - Espera 3 segundos
   - Suelta BOOT
   - Intenta upload
   ```

3. **Test en Gestor de Dispositivos:**
   ```
   - Abre Gestor de Dispositivos (Windows)
   - Busca "Dispositivos desconocidos"
   - Si aparece algo llamado "USB Device" → falta driver
   ```

## Estado actual
- ✅ RX en master funciona como USB  
- ✅ Firmware TX compilado correctamente
- ❌ TX no es accesible desde Windows
- ⏸️ RX upload bloqueado hasta que TX esté resolvida

## Próxima sesión
Necesita: Verificar conexión física y alimentación de TX antes de continuar.
