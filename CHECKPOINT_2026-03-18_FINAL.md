# Checkpoint 2026-03-18 (FINAL): Hardware y TX pendiente

## ✅ Completado
- **USB (src/main.cpp)**: Firmware 2 grupos subido y compilado.
- **Script FL Studio**: Lógica excluyente + on/off implementada.
- **RX (ESP-NOW)**: Lógica de 2 grupos sincronizada en ambas carpetas.
- **Documentación**: Maps de botones y lógica registrados.
- **Commits**: 2 commits registrados (f93728c, ad06205).

## ❌ Pendiente
- **TX (ESP-NOW)**: No se pudo subir firmware a la placa TX.
  - Detalle: Puerto USB de TX no es detectado por Windows.
  - Solución probada: Autodetección, COM10 especificado, reconexión con BOOT.
  - Próximo intento: Verificar drivers USB de la placa TX o usar cable diferente.

## Estado de placas
- **USB (RX)**: Conectada y lista. Firmware 2026-03-18 cargado.
- **TX**: Conectada físicamente pero no detecta puerto COM.

## Próximos pasos
1. **Resolver TX**: 
   - Verificar drivers CH340/PL2303 si aplica.
   - Probar con otro cable USB.
   - Probar en otro puerto USB del laptop.
2. **Validar en FL 25** con RX USB (sin TX aún).
3. **Subir TX** una vez detectada.

## Nota
- RX puede funcionar como USB-only sin TX (ESP-NOW está deshabilitado en configuración).
- TX necesita ESP-NOW para comunicarse con RX.
