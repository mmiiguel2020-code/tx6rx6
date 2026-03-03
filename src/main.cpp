// ====================================================================
// ESP32-S3 USB MIDI Controller — Native TinyUSB (NO Adafruit library)
//
// Usa la API nativa del framework Arduino-ESP32 v2.0.17:
//   tinyusb_enable_interface()  → registra interfaz MIDI
//   tud_midi_stream_write()     → envía mensajes MIDI
//   neopixelWrite()             → LED RGB integrado
// ====================================================================
#include <Arduino.h>
#include "USB.h"               // ESPUSB: USB.begin() dispara tinyusb_init()
#include "esp32-hal-tinyusb.h" // tinyusb_enable_interface, tinyusb_get_free_*
                               // (incluye tusb.h → TUD_MIDI_DESCRIPTOR, tud_midi_*)

// ====================================================================
// Registro de interfaz MIDI (se ejecuta ANTES de tinyusb_init)
// ====================================================ok================
static uint16_t _midi_descriptor_cb(uint8_t *dst, uint8_t *itf) {
  uint8_t itfnum = *itf;
  *itf += 2;  // MIDI ocupa 2 interfaces: Audio Control + MIDI Streaming

  uint8_t ep_out = tinyusb_get_free_duplex_endpoint();
  if (!ep_out) return 0;
  uint8_t ep_in = 0x80 | ep_out;

  uint8_t desc[] = { TUD_MIDI_DESCRIPTOR(itfnum, 0, ep_out, ep_in, 64) };
  memcpy(dst, desc, sizeof(desc));
  return sizeof(desc);
}

// Se ejecuta durante inicialización estática, antes de app_main → antes de tinyusb_init
__attribute__((constructor))
static void _register_midi_interface() {
  tinyusb_enable_interface(USB_INTERFACE_MIDI, TUD_MIDI_DESC_LEN, _midi_descriptor_cb);
}

// ====================================================================
// Configuración MIDI
// ====================================================================
static constexpr uint8_t MIDI_CHANNEL = 1; // 1..16

// 6 botones momentáneos (Note On 127 / Note Off 0)
static constexpr uint8_t NOTE_PINS[6]    = {4, 5, 6, 7, 15, 16};
static constexpr uint8_t NOTE_NUMBERS[6] = {60, 61, 62, 63, 64, 65};
bool notePressed[6] = {};
static constexpr uint8_t NOTE_COUNT = sizeof(NOTE_PINS) / sizeof(NOTE_PINS[0]);

// 6 botones toggle físicos y 8 estados de mute con feedback desde FL
static constexpr uint8_t TOGGLE_PINS[6] = {8, 9, 10, 11, 12, 13};
static constexpr uint8_t TOGGLE_CCS[8]  = {20, 21, 22, 23, 24, 25, 26, 27};
bool togglePhysicalPressed[6] = {};
bool toggleState[8] = {};
static constexpr uint8_t TOGGLE_PHYSICAL_COUNT = sizeof(TOGGLE_PINS) / sizeof(TOGGLE_PINS[0]);
static constexpr uint8_t TOGGLE_STATE_COUNT = sizeof(TOGGLE_CCS) / sizeof(TOGGLE_CCS[0]);

// 3 potenciómetros (0..127)
static constexpr uint8_t POT_PINS[3] = {1, 2, 17};
static constexpr uint8_t POT_CCS[3]  = {1, 7, 11};
uint8_t potLastValue[3] = {255, 255, 255}; // 255 fuerza primer envío
static constexpr uint8_t POT_DEADBAND = 4;

// Debounce
static constexpr uint32_t DEBOUNCE_MS = 20;
uint32_t noteLastChangeMs[NOTE_COUNT] = {};
uint32_t toggleLastChangeMs[TOGGLE_PHYSICAL_COUNT] = {};

// Lectura de potes
static constexpr uint32_t POT_SCAN_MS = 8;
uint32_t lastPotScan = 0;

// LED RGB nativo (GPIO48 en la mayoría de ESP32-S3)
#ifdef PIN_NEOPIXEL
static constexpr uint8_t RGB_LED_PIN = PIN_NEOPIXEL;
#else
static constexpr uint8_t RGB_LED_PIN = 48;
#endif

// ====================================================================
// Funciones MIDI (TinyUSB nativo)
// ====================================================================
static inline void sendMidi3(uint8_t status, uint8_t d1, uint8_t d2) {
  uint8_t msg[3] = {status, d1, d2};
  tud_midi_stream_write(0, msg, 3);
}

void sendNoteOn(uint8_t note, uint8_t velocity) {
  sendMidi3(0x90 | (MIDI_CHANNEL - 1), note, velocity);
}

void sendNoteOff(uint8_t note, uint8_t velocity) {
  sendMidi3(0x80 | (MIDI_CHANNEL - 1), note, velocity);
}

void sendCC(uint8_t cc, uint8_t value) {
  sendMidi3(0xB0 | (MIDI_CHANNEL - 1), cc, value);
}

// ====================================================================
// LED
// ====================================================================
void setLedOff()    { neopixelWrite(RGB_LED_PIN, 0, 0, 0); }
void setLedGreen()  { neopixelWrite(RGB_LED_PIN, 0, 50, 0); }
void setLedBlue()   { neopixelWrite(RGB_LED_PIN, 0, 0, 50); }
void setLedYellow() { neopixelWrite(RGB_LED_PIN, 40, 40, 0); }

void updateLedFromButtons() {
  bool anyNoteHeld = false;
  bool anyToggleHeld = false;
  bool anyToggleActive = false;
  for (uint8_t i = 0; i < NOTE_COUNT; i++) if (notePressed[i]) { anyNoteHeld = true; break; }
  for (uint8_t i = 0; i < TOGGLE_PHYSICAL_COUNT; i++) if (togglePhysicalPressed[i]) { anyToggleHeld = true; break; }
  for (uint8_t i = 0; i < TOGGLE_STATE_COUNT; i++) if (toggleState[i]) { anyToggleActive = true; break; }

  if (anyToggleHeld) setLedYellow();
  else if (anyToggleActive) setLedBlue();
  else if (anyNoteHeld) setLedGreen();
  else setLedOff();
}

// ====================================================================
// Configuración de pines
// ====================================================================
void setupButtons() {
  for (uint8_t i = 0; i < NOTE_COUNT; i++) {
    pinMode(NOTE_PINS[i], INPUT_PULLUP);
    notePressed[i] = (digitalRead(NOTE_PINS[i]) == LOW);
  }
  for (uint8_t i = 0; i < TOGGLE_PHYSICAL_COUNT; i++) {
    pinMode(TOGGLE_PINS[i], INPUT_PULLUP);
    togglePhysicalPressed[i] = (digitalRead(TOGGLE_PINS[i]) == LOW);
  }
}

void setupPots() {
  analogReadResolution(12); // 0..4095
  for (uint8_t i = 0; i < 3; i++) {
    pinMode(POT_PINS[i], INPUT);
  }
}

// ====================================================================
// Handlers
// ====================================================================
void handleMomentaryNotes(uint32_t nowMs) {
  for (uint8_t i = 0; i < NOTE_COUNT; i++) {
    bool pressedNow = (digitalRead(NOTE_PINS[i]) == LOW);
    if (pressedNow != notePressed[i]) {
      if (nowMs - noteLastChangeMs[i] >= DEBOUNCE_MS) {
        noteLastChangeMs[i] = nowMs;
        notePressed[i] = pressedNow;
        if (pressedNow) sendNoteOn(NOTE_NUMBERS[i], 127);
        else            sendNoteOff(NOTE_NUMBERS[i], 0);
      }
    }
  }
}

void handleToggleCCs(uint32_t nowMs) {
  for (uint8_t i = 0; i < TOGGLE_PHYSICAL_COUNT; i++) {
    bool pressedNow = (digitalRead(TOGGLE_PINS[i]) == LOW);
    if (pressedNow != togglePhysicalPressed[i]) {
      if (nowMs - toggleLastChangeMs[i] >= DEBOUNCE_MS) {
        toggleLastChangeMs[i] = nowMs;
        togglePhysicalPressed[i] = pressedNow;
        if (pressedNow) {
          toggleState[i] = !toggleState[i];
          sendCC(TOGGLE_CCS[i], toggleState[i] ? 127 : 0);
        }
      }
    }
  }
}

void handlePots(uint32_t nowMs) {
  if (nowMs - lastPotScan < POT_SCAN_MS) return;
  lastPotScan = nowMs;
  for (uint8_t i = 0; i < 3; i++) {
    uint16_t raw = analogRead(POT_PINS[i]);
    uint8_t value = (uint8_t)((raw * 127UL) / 4095UL);
    if (potLastValue[i] == 255 || abs((int)value - (int)potLastValue[i]) >= POT_DEADBAND) {
      potLastValue[i] = value;
      sendCC(POT_CCS[i], value);
    }
  }
}

void handleIncomingMidi() {
  while (tud_midi_available()) {
    uint8_t packet[4];
    if (!tud_midi_packet_read(packet)) break;

    uint8_t status = packet[1];
    uint8_t data1 = packet[2];
    uint8_t data2 = packet[3];

    uint8_t messageType = status & 0xF0;
    uint8_t channel = (status & 0x0F) + 1;
    if (channel != MIDI_CHANNEL) continue;

    if (messageType == 0xB0) {
      for (uint8_t i = 0; i < TOGGLE_STATE_COUNT; i++) {
        if (data1 == TOGGLE_CCS[i]) {
          toggleState[i] = (data2 >= 64);
          break;
        }
      }
    }
  }
}

// ====================================================================
// Arduino entry points
// ====================================================================
void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println("ESP32-S3 MIDI Controller boot");

  // Iniciar stack USB (dispara tinyusb_init con la interfaz MIDI ya registrada)
  USB.productName("ESP32-S3 MIDI Controller");
  USB.manufacturerName("ESP32S3");
  USB.begin();

  // Flash LED para confirmar que el firmware arrancó
  setLedGreen();
  delay(300);
  setLedYellow();
  delay(300);
  setLedOff();

  setupButtons();
  setupPots();

  // Esperar a que el host USB monte el dispositivo MIDI (máx 5 seg)
  uint32_t waitStart = millis();
  while (!tud_midi_mounted()) {
    delay(10);
    if (millis() - waitStart > 5000) break;
  }

  // Estado inicial de los CC toggle (todos en 0)
  for (uint8_t i = 0; i < TOGGLE_STATE_COUNT; i++) {
    sendCC(TOGGLE_CCS[i], 0);
  }

  // Estado inicial de potenciómetros
  for (uint8_t i = 0; i < 3; i++) {
    uint16_t raw = analogRead(POT_PINS[i]);
    uint8_t value = (uint8_t)((raw * 127UL) / 4095UL);
    potLastValue[i] = value;
    sendCC(POT_CCS[i], value);
  }
}

void loop() {
  if (!tud_midi_mounted()) return;

  handleIncomingMidi();

  uint32_t now = millis();
  handleMomentaryNotes(now);
  handleToggleCCs(now);
  handlePots(now);
  updateLedFromButtons();

  delay(1);
}
