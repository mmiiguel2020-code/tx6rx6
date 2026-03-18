// ====================================================================
// ESP32-S3 USB MIDI Controller — Native TinyUSB (NO Adafruit library)
//
// Usa la API nativa del framework Arduino-ESP32 v2.0.17:
//   tinyusb_enable_interface()  → registra interfaz MIDI
//   tud_midi_stream_write()     → envía mensajes MIDI
// ====================================================================
#include <Arduino.h>
#include "USB.h"               // ESPUSB: USB.begin() dispara tinyusb_init()
#include "esp32-hal-tinyusb.h" // tinyusb_enable_interface, tinyusb_get_free_*
                               // (incluye tusb.h → TUD_MIDI_DESCRIPTOR, tud_midi_*)

// ====================================================================
// Registro de interfaz MIDI (se ejecuta ANTES de tinyusb_init)
// ====================================================================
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

// Grupo excluyente (6 botones): CC30..35, solo 1 activo a la vez
static constexpr uint8_t NOTE_PINS[6]    = {4, 5, 6, 7, 15, 16};
static constexpr uint8_t MOMENTARY_CCS[6] = {30, 31, 32, 33, 34, 35};
bool notePressed[6] = {};
static constexpr uint8_t NOTE_COUNT = sizeof(NOTE_PINS) / sizeof(NOTE_PINS[0]);
static constexpr uint8_t NO_SELECTION = 0xFF;
uint8_t selectedMomentaryIndex = NO_SELECTION;

// Grupo on/off independiente (6 botones): CC20..25
static constexpr uint8_t TOGGLE_PINS[6] = {8, 9, 10, 11, 12, 13};
static constexpr uint8_t TOGGLE_CCS[6]  = {20, 21, 22, 23, 24, 25};
bool togglePhysicalPressed[6] = {};
bool toggleState[6] = {};
static constexpr uint8_t TOGGLE_PHYSICAL_COUNT = sizeof(TOGGLE_PINS) / sizeof(TOGGLE_PINS[0]);
static constexpr uint8_t TOGGLE_STATE_COUNT = sizeof(TOGGLE_CCS) / sizeof(TOGGLE_CCS[0]);

// Debounce
static constexpr uint32_t DEBOUNCE_MS = 20;
uint32_t noteLastChangeMs[NOTE_COUNT] = {};
uint32_t toggleLastChangeMs[TOGGLE_PHYSICAL_COUNT] = {};

// ====================================================================
// Funciones MIDI (TinyUSB nativo)
// ====================================================================
static inline void sendMidi3(uint8_t status, uint8_t d1, uint8_t d2) {
  uint8_t msg[3] = {status, d1, d2};
  tud_midi_stream_write(0, msg, 3);
}

void sendCC(uint8_t cc, uint8_t value) {
  sendMidi3(0xB0 | (MIDI_CHANNEL - 1), cc, value);
}

void setExclusiveMomentarySelection(uint8_t selectedIndex) {
  if (selectedIndex >= NOTE_COUNT) return;

  // Repetir el mismo botón no cambia estado.
  if (selectedMomentaryIndex == selectedIndex) return;

  if (selectedMomentaryIndex < NOTE_COUNT) {
    sendCC(MOMENTARY_CCS[selectedMomentaryIndex], 0);
  }

  selectedMomentaryIndex = selectedIndex;
  sendCC(MOMENTARY_CCS[selectedMomentaryIndex], 127);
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
    toggleState[i] = false;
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

        // Excluyente: solo actúa al presionar, nunca al soltar.
        if (pressedNow) setExclusiveMomentarySelection(i);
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

        // Independiente: toggle por pulsación (flanco de bajada).
        if (pressedNow) {
          toggleState[i] = !toggleState[i];
          sendCC(TOGGLE_CCS[i], toggleState[i] ? 127 : 0);
        }
      }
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
  // Iniciar stack USB (dispara tinyusb_init con la interfaz MIDI ya registrada)
  USB.productName("ESP32-S3 MIDI Controller");
  USB.manufacturerName("ESP32S3");
  USB.begin();

  setupButtons();

  // Esperar a que el host USB monte el dispositivo MIDI (máx 5 seg)
  uint32_t waitStart = millis();
  while (!tud_midi_mounted()) {
    delay(10);
    if (millis() - waitStart > 5000) break;
  }

  // Estado inicial del grupo on/off independiente: todo en OFF.
  for (uint8_t i = 0; i < TOGGLE_STATE_COUNT; i++) {
    sendCC(TOGGLE_CCS[i], 0);
  }

}

void loop() {
  if (!tud_midi_mounted()) return;

  handleIncomingMidi();

  uint32_t now = millis();
  handleMomentaryNotes(now);
  handleToggleCCs(now);

  delay(1);
}
