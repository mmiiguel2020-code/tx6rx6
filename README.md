# ESP32-S3 USB MIDI Controller

Controlador MIDI USB nativo para ESP32-S3 usando TinyUSB sin librerías externas de Adafruit.

## 🚀 Características

- **6 botones momentáneos** (CC 30-35) - Envían 127 al presionar, 0 al soltar
- **6 botones toggle** (CC 20-25) - Estados on/off con memoria
- **TinyUSB nativo** - Sin dependencias externas
- **Debounce robusto** - 20ms para botones mecánicos
- **MIDI bidireccional** - Envía y recibe mensajes CC
- **Configuración flexible** - Canal MIDI, pines y CC personalizables

## 🔧 Hardware

- **ESP32-S3** (recomendado con USB nativo)
- **6 botones momentáneos** conectados a pines 4, 5, 6, 7, 15, 16
- **6 botones toggle** conectados a pines 8, 9, 10, 11, 12, 13
- **Pull-up resistors** internos del ESP32

## 📋 Requisitos

- **Arduino IDE** o **PlatformIO**
- **Framework Arduino-ESP32** v2.0.17+
- **TinyUSB** incluido en el framework

## 🛠️ Instalación

1. Clona este repositorio:
   ```bash
   git clone https://github.com/tu-usuario/esp32-s3-midi-controller.git
   ```

2. Abre el proyecto en Arduino IDE o PlatformIO

3. Configura el board ESP32-S3

4. Compila y sube el código

## 🎛️ Uso

1. Conecta el ESP32-S3 a tu computadora
2. El dispositivo aparecerá como "ESP32-S3 MIDI Controller"
3. Los botones enviarán mensajes CC al canal MIDI 1
4. Puedes recibir mensajes CC para controlar los estados de los toggles

## 📊 Mapeo MIDI

### Botones Momentáneos (presionar/soltar)
- Pin 4 → CC 30
- Pin 5 → CC 31
- Pin 6 → CC 32
- Pin 7 → CC 33
- Pin 15 → CC 34
- Pin 16 → CC 35

### Botones Toggle (on/off)
- Pin 8 → CC 20
- Pin 9 → CC 21
- Pin 10 → CC 22
- Pin 11 → CC 23
- Pin 12 → CC 24
- Pin 13 → CC 25

## 🔍 FL Studio Integration

Incluye script de Python para integración con FL Studio:
- `fl_studio/device_ESP32S3_MuteLED.py` - Control de LEDs de mute

## 📝 Notas Técnicas

- Usa API nativa de TinyUSB del framework Arduino-ESP32
- Registro temprano de interfaz MIDI con `__attribute__((constructor))`
- Debounce de 20ms para estabilidad
- Compatible con cualquier DAW que soporte MIDI CC

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## 🙏 Agradecimientos

- Framework Arduino-ESP32 por TinyUSB nativo
- Comunidad ESP32 por el soporte continuo