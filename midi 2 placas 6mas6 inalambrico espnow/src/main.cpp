#include <Arduino.h>
#include <WiFi.h>
#include <esp_now.h>
#include <esp_sleep.h>
#include <esp_wifi.h>

#if defined(ROLE_RX)
#include "USB.h"
#include "esp32-hal-tinyusb.h"
#endif

#if !defined(ROLE_TX) && !defined(ROLE_RX)
#define ROLE_RX 1
#endif

static constexpr uint8_t MOMENTARY_PINS[6] = {4, 5, 6, 7, 15, 16};
static constexpr uint8_t MOMENTARY_CCS[6] = {30, 31, 32, 33, 34, 35};
static constexpr uint8_t TOGGLE_PINS[6] = {8, 9, 10, 11, 12, 13};
static constexpr uint8_t TOGGLE_CCS[6] = {20, 21, 22, 23, 24, 25};
static constexpr uint8_t EXCLUSIVE_TOGGLE_PINS[6] = {14, 17, 18, 19, 20, 21};
static constexpr uint8_t EXCLUSIVE_TOGGLE_CCS[6] = {36, 37, 38, 39, 40, 41};
static constexpr uint8_t MIDI_CHANNEL = 1;
static constexpr uint32_t DEBOUNCE_MS = 20;

struct EspNowStatePacket {
  uint8_t version;
  uint8_t seq;
  uint8_t momentaryMask;
  uint8_t toggleMask;
  uint8_t exclusiveToggleMask;
};

static constexpr uint8_t PACKET_VERSION = 2;
static constexpr uint8_t ESP_NOW_CHANNEL = 1;
static constexpr uint8_t BROADCAST_MAC[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

#if defined(ROLE_TX)
bool momentaryPhysicalPressed[6] = {};
bool momentaryState[6] = {};
bool togglePhysicalPressed[6] = {};
bool toggleState[6] = {};
bool exclusiveTogglePhysicalPressed[6] = {};
bool exclusiveToggleState[6] = {};
uint32_t momentaryLastChangeMs[6] = {};
uint32_t toggleLastChangeMs[6] = {};
uint32_t exclusiveToggleLastChangeMs[6] = {};
EspNowStatePacket txPacket = {PACKET_VERSION, 0, 0, 0};
uint32_t lastTxMs = 0;
uint32_t lastUserActivityMs = 0;
uint32_t lastScanMs = 0;
static constexpr uint32_t TX_HEARTBEAT_MS = 1000;
static constexpr uint32_t TX_IDLE_DEEP_SLEEP_MS = 300000;
static constexpr uint32_t TX_SCAN_INTERVAL_MS = 5;

void initButtons() {
  for (uint8_t i = 0; i < 6; i++) {
    pinMode(MOMENTARY_PINS[i], INPUT_PULLUP);
    momentaryPhysicalPressed[i] = (digitalRead(MOMENTARY_PINS[i]) == LOW);
    momentaryState[i] = false;
  }
  for (uint8_t i = 0; i < 6; i++) {
    pinMode(TOGGLE_PINS[i], INPUT_PULLUP);
    togglePhysicalPressed[i] = (digitalRead(TOGGLE_PINS[i]) == LOW);
  }
  for (uint8_t i = 0; i < 6; i++) {
    pinMode(EXCLUSIVE_TOGGLE_PINS[i], INPUT_PULLUP);
    exclusiveTogglePhysicalPressed[i] = (digitalRead(EXCLUSIVE_TOGGLE_PINS[i]) == LOW);
    exclusiveToggleState[i] = false;
  }
}

bool scanButtons(uint32_t nowMs) {
  bool changed = false;

  for (uint8_t i = 0; i < 6; i++) {
    bool pressedNow = (digitalRead(MOMENTARY_PINS[i]) == LOW);
    if (pressedNow != momentaryPhysicalPressed[i] && nowMs - momentaryLastChangeMs[i] >= DEBOUNCE_MS) {
      momentaryLastChangeMs[i] = nowMs;
      momentaryPhysicalPressed[i] = pressedNow;

      if (pressedNow && !momentaryState[i]) {
        for (uint8_t j = 0; j < 6; j++) {
          momentaryState[j] = (j == i);
        }
        changed = true;
      }
    }
  }

  for (uint8_t i = 0; i < 6; i++) {
    bool pressedNow = (digitalRead(TOGGLE_PINS[i]) == LOW);
    if (pressedNow != togglePhysicalPressed[i] && nowMs - toggleLastChangeMs[i] >= DEBOUNCE_MS) {
      toggleLastChangeMs[i] = nowMs;
      togglePhysicalPressed[i] = pressedNow;
      if (pressedNow) {
        toggleState[i] = !toggleState[i];
        changed = true;
      }
    }
  }

  for (uint8_t i = 0; i < 6; i++) {
    bool pressedNow = (digitalRead(EXCLUSIVE_TOGGLE_PINS[i]) == LOW);
    if (pressedNow != exclusiveTogglePhysicalPressed[i] && nowMs - exclusiveToggleLastChangeMs[i] >= DEBOUNCE_MS) {
      exclusiveToggleLastChangeMs[i] = nowMs;
      exclusiveTogglePhysicalPressed[i] = pressedNow;

      if (pressedNow) {
        if (exclusiveToggleState[i]) {
          exclusiveToggleState[i] = false;
        } else {
          for (uint8_t j = 0; j < 6; j++) {
            exclusiveToggleState[j] = false;
          }
          exclusiveToggleState[i] = true;
        }
        changed = true;
      }
    }
  }

  return changed;
}

void updatePacketFromState() {
  uint8_t mMask = 0;
  uint8_t tMask = 0;
  uint8_t exclusiveMask = 0;

  for (uint8_t i = 0; i < 6; i++) {
    if (momentaryState[i]) {
      mMask |= (1u << i);
    }
    if (toggleState[i]) {
      tMask |= (1u << i);
    }
    if (exclusiveToggleState[i]) {
      exclusiveMask |= (1u << i);
    }
  }

  txPacket.version = PACKET_VERSION;
  txPacket.seq++;
  txPacket.momentaryMask = mMask;
  txPacket.toggleMask = tMask;
  txPacket.exclusiveToggleMask = exclusiveMask;
}

uint64_t buildWakeMaskFromButtons() {
  uint64_t wakeMask = 0;
  for (uint8_t i = 0; i < 6; i++) {
    wakeMask |= (1ULL << MOMENTARY_PINS[i]);
    wakeMask |= (1ULL << TOGGLE_PINS[i]);
    wakeMask |= (1ULL << EXCLUSIVE_TOGGLE_PINS[i]);
  }
  return wakeMask;
}

void enterDeepSleepIfIdle(uint32_t nowMs) {
  if (nowMs - lastUserActivityMs < TX_IDLE_DEEP_SLEEP_MS) {
    return;
  }

  uint64_t wakeMask = buildWakeMaskFromButtons();
  esp_sleep_disable_wakeup_source(ESP_SLEEP_WAKEUP_ALL);
  esp_sleep_enable_ext1_wakeup(wakeMask, ESP_EXT1_WAKEUP_ANY_LOW);
  delay(5);
  esp_deep_sleep_start();
}
#endif

#if defined(ROLE_RX)
static uint16_t midiDescriptorCb(uint8_t *dst, uint8_t *itf) {
  uint8_t itfnum = *itf;
  *itf += 2;

  uint8_t epOut = tinyusb_get_free_duplex_endpoint();
  if (!epOut) {
    return 0;
  }

  uint8_t epIn = 0x80 | epOut;
  uint8_t desc[] = {TUD_MIDI_DESCRIPTOR(itfnum, 0, epOut, epIn, 64)};
  memcpy(dst, desc, sizeof(desc));
  return sizeof(desc);
}

__attribute__((constructor))
static void registerMidiInterface() {
  tinyusb_enable_interface(USB_INTERFACE_MIDI, TUD_MIDI_DESC_LEN, midiDescriptorCb);
}

bool rxMomentaryState[6] = {};
bool rxToggleState[6] = {};
bool rxExclusiveToggleState[6] = {};
bool rxEspNowReady = false;
portMUX_TYPE rxPacketMux = portMUX_INITIALIZER_UNLOCKED;
volatile bool rxPacketPending = false;
EspNowStatePacket rxPendingPacket = {PACKET_VERSION, 0, 0, 0};

static inline void sendMidi3(uint8_t status, uint8_t d1, uint8_t d2) {
  uint8_t msg[3] = {status, d1, d2};
  tud_midi_stream_write(0, msg, 3);
}

void sendCC(uint8_t cc, uint8_t value) {
  sendMidi3(0xB0 | (MIDI_CHANNEL - 1), cc, value);
}

void applyPacketToMidi(const EspNowStatePacket &packet) {
  // Grupo excluyente (CC30..35): solo un botón activo a la vez.
  uint8_t selectedMomentary = 0xFF;
  for (uint8_t i = 0; i < 6; i++) {
    if (packet.momentaryMask & (1u << i)) {
      selectedMomentary = i;
      break;
    }
  }

  // Detectar cambio en la selección excluyente.
  uint8_t lastSelectedMomentary = 0xFF;
  for (uint8_t i = 0; i < 6; i++) {
    if (rxMomentaryState[i]) {
      lastSelectedMomentary = i;
      break;
    }
  }

  if (selectedMomentary != lastSelectedMomentary) {
    // Apagar el anterior.
    if (lastSelectedMomentary < 6) {
      rxMomentaryState[lastSelectedMomentary] = false;
      if (tud_midi_mounted()) {
        sendCC(MOMENTARY_CCS[lastSelectedMomentary], 0);
      }
    }
    // Encender el nuevo.
    if (selectedMomentary < 6) {
      rxMomentaryState[selectedMomentary] = true;
      if (tud_midi_mounted()) {
        sendCC(MOMENTARY_CCS[selectedMomentary], 127);
      }
    }
  }

  // Grupo on/off independiente (CC20..25): cada bit es independiente.
  for (uint8_t i = 0; i < 6; i++) {
    bool toggleOn = (packet.toggleMask & (1u << i)) != 0;
    if (toggleOn != rxToggleState[i]) {
      rxToggleState[i] = toggleOn;
      if (tud_midi_mounted()) {
        sendCC(TOGGLE_CCS[i], toggleOn ? 127 : 0);
      }
    }
  }

  // Grupo exclusivo on/off (CC26..31): solo un botón puede estar activo.
  for (uint8_t i = 0; i < 6; i++) {
    bool exclusiveOn = (packet.exclusiveToggleMask & (1u << i)) != 0;
    if (exclusiveOn != rxExclusiveToggleState[i]) {
      rxExclusiveToggleState[i] = exclusiveOn;
      if (tud_midi_mounted()) {
        sendCC(EXCLUSIVE_TOGGLE_CCS[i], exclusiveOn ? 127 : 0);
      }
    }
  }
}
#endif

void initEspNow() {
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  esp_wifi_set_promiscuous(true);
  esp_wifi_set_channel(ESP_NOW_CHANNEL, WIFI_SECOND_CHAN_NONE);
  esp_wifi_set_promiscuous(false);

  if (esp_now_init() != ESP_OK) {
    return;
  }

  esp_now_peer_info_t peerInfo = {};
  memcpy(peerInfo.peer_addr, BROADCAST_MAC, 6);
  peerInfo.channel = ESP_NOW_CHANNEL;
  peerInfo.encrypt = false;

  if (!esp_now_is_peer_exist(BROADCAST_MAC)) {
    esp_now_add_peer(&peerInfo);
  }
}

#if defined(ROLE_RX)
void onEspNowRx(const uint8_t *mac, const uint8_t *data, int len) {
  (void)mac;
  if (len != sizeof(EspNowStatePacket)) {
    return;
  }

  EspNowStatePacket packet;
  memcpy(&packet, data, sizeof(packet));
  if (packet.version != PACKET_VERSION) {
    return;
  }

  portENTER_CRITICAL(&rxPacketMux);
  rxPendingPacket = packet;
  rxPacketPending = true;
  portEXIT_CRITICAL(&rxPacketMux);
}
#endif

void setup() {
#if defined(ROLE_RX)
  USB.productName("ESP32-S3 MIDI Controller");
  USB.manufacturerName("ESP32S3");
  USB.begin();
  initEspNow();
  esp_now_register_recv_cb(onEspNowRx);
  rxEspNowReady = true;
#else
  initEspNow();
#endif

#if defined(ROLE_TX)
  initButtons();
  lastUserActivityMs = millis();
  updatePacketFromState();
  esp_now_send(BROADCAST_MAC, reinterpret_cast<const uint8_t *>(&txPacket), sizeof(txPacket));
  lastTxMs = millis();
#endif
}

void loop() {
#if defined(ROLE_TX)
  uint32_t now = millis();
  if (now - lastScanMs >= TX_SCAN_INTERVAL_MS) {
    lastScanMs = now;
    bool changed = scanButtons(now);
    if (changed) {
      lastUserActivityMs = now;
      updatePacketFromState();
      esp_now_send(BROADCAST_MAC, reinterpret_cast<const uint8_t *>(&txPacket), sizeof(txPacket));
      lastTxMs = now;
    }
  }

  if (now - lastTxMs >= TX_HEARTBEAT_MS) {
    updatePacketFromState();
    esp_now_send(BROADCAST_MAC, reinterpret_cast<const uint8_t *>(&txPacket), sizeof(txPacket));
    lastTxMs = now;
  }

  enterDeepSleepIfIdle(now);

  delay(1);
#else
  uint8_t midiIn[16];
  while (tud_midi_available()) {
    tud_midi_stream_read(midiIn, sizeof(midiIn));
  }

  bool hasPendingPacket = false;
  EspNowStatePacket packetToApply;
  portENTER_CRITICAL(&rxPacketMux);
  if (rxPacketPending) {
    packetToApply = rxPendingPacket;
    rxPacketPending = false;
    hasPendingPacket = true;
  }
  portEXIT_CRITICAL(&rxPacketMux);

  if (hasPendingPacket && tud_midi_mounted()) {
    applyPacketToMidi(packetToApply);
  }

  delay(1);
#endif
}
