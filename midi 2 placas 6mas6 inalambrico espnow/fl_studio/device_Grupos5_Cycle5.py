# name=Grupos5 + Cycle5
# supportedDevices=ESP32-S3 MIDI Controller

"""
Script seguro (anti eco LED). No mutea nada al abrir FL.

CC 30..35  = kits (canales 19-48)  — mute OFF hasta que armes abajo
CC 22      = Cycle5 canales 1-5
CC 20,21,23,24,25 = no se tocan

Cuando ordenes los samples del 19 en adelante:
  1) Pon ENABLE_GROUP_MUTE = True
  2) Guarda este archivo
  3) Cierra y abre FL

MIDI: Input + Output ESP32, mismo Port, Controller type = Grupos5 + Cycle5
Sin Link to controller en CC22 / CC30-35.
"""

import time

import channels
import device
import midi
import ui

# --- ARMADO ---
ENABLE_GROUP_MUTE = True
ENABLE_CYCLE5 = True
# False = no manda MIDI de vuelta (evita eco LED = audio muerto)
SEND_LEDS = False

FIRST_CHANNEL = 18  # canal 19 en FL (indice 0)
GROUP_SIZE = 5
NUM_GROUPS = 6
BASE_CC = 30
CYCLE_CC = 22
CYCLE_FIRST = 0
CYCLE_COUNT = 5
IGNORE_CCS = (20, 21, 23, 24, 25)
MIDI_CH = 0
FEEDBACK_GUARD_MS = 300

active_group = -1
step = 0
_last_cycle_high = None
_last_cycle_ms = 0.0
_ignore_until_ms = 0.0
_last_group_cc = -1
_last_group_ms = 0.0


def _now_ms():
    return time.time() * 1000.0


def _hint(msg):
    try:
        ui.setHintMsg(msg)
    except Exception:
        pass
    print("[Grupos5+Cycle5] " + msg)


def _channel_count():
    try:
        return int(channels.channelCount(1))
    except Exception:
        try:
            return int(channels.channelCount())
        except Exception:
            return 0


def _mute(index, muted):
    muted = 1 if muted else 0
    for call in (
        lambda: channels.muteChannel(index, muted),
        lambda: channels.muteChannel(index, muted, 1),
    ):
        try:
            call()
            return True
        except Exception:
            continue
    return False


def _group_indices(group):
    start = FIRST_CHANNEL + group * GROUP_SIZE
    return list(range(start, start + GROUP_SIZE))


def _send_led(group, on):
    if not SEND_LEDS:
        return
    cc = BASE_CC + group
    val = 127 if on else 0
    try:
        device.midiOutMsg(midi.MIDI_CONTROLCHANGE + MIDI_CH, cc, val)
    except Exception:
        try:
            device.midiOutMsg(
                (midi.MIDI_CONTROLCHANGE + MIDI_CH) + (cc << 8) + (val << 16)
            )
        except Exception:
            pass


def _send_all_leds():
    global _ignore_until_ms
    if not SEND_LEDS:
        return
    _ignore_until_ms = _now_ms() + FEEDBACK_GUARD_MS
    for g in range(NUM_GROUPS):
        _send_led(g, g == active_group)


def _apply_cycle():
    if not ENABLE_CYCLE5:
        return
    n = _channel_count()
    count = min(CYCLE_COUNT, max(0, n - CYCLE_FIRST))
    for i in range(count):
        idx = CYCLE_FIRST + i
        on = step > 0 and i == (step - 1)
        _mute(idx, 0 if on else 1)


def _apply_group(group):
    global active_group
    if group < 0 or group >= NUM_GROUPS:
        return

    first = FIRST_CHANNEL + group * GROUP_SIZE + 1
    last = first + GROUP_SIZE - 1

    if group == active_group:
        _send_all_leds()
        return

    active_group = group

    if not ENABLE_GROUP_MUTE:
        _send_all_leds()
        _hint(
            "Kit %d LED OK (%d-%d). Mute de grupos OFF — ordena samples y arma ENABLE_GROUP_MUTE"
            % (group + 1, first, last)
        )
        return

    n = _channel_count()
    for g in range(NUM_GROUPS):
        muted = 0 if g == group else 1
        for idx in _group_indices(g):
            if 0 <= idx < n:
                _mute(idx, muted)
    _send_all_leds()
    _hint("Grupo %d SONANDO (%d-%d)" % (group + 1, first, last))


def _advance_cycle():
    global step
    if not ENABLE_CYCLE5:
        _hint("Cycle5 desactivado en script")
        return
    step = (step + 1) % (CYCLE_COUNT + 1)
    _apply_cycle()
    if step == 0:
        _hint("Cycle5: canales 1-5 MUTE")
    else:
        _hint("Cycle5: canal %d SONANDO" % step)


def _cc_val(event):
    cc = getattr(event, "controlNum", None)
    val = getattr(event, "controlVal", None)
    if cc is None:
        cc = getattr(event, "data1", -1)
    if val is None:
        val = getattr(event, "data2", 0)
    return int(cc), int(val)


def _cycle_edge(value):
    global _last_cycle_high, _last_cycle_ms
    now = _now_ms()
    high = value >= 64
    if _last_cycle_high is None:
        _last_cycle_high = high
        if high:
            _last_cycle_ms = now
            return True
        return False
    if high and not _last_cycle_high:
        if now - _last_cycle_ms < 100:
            _last_cycle_high = high
            return False
        _last_cycle_high = high
        _last_cycle_ms = now
        return True
    _last_cycle_high = high
    return False


def _group_edge(cc, value):
    global _last_group_cc, _last_group_ms
    now = _now_ms()
    if now < _ignore_until_ms:
        return False
    if value < 64:
        return False
    if cc == _last_group_cc and (now - _last_group_ms) < 150:
        return False
    _last_group_cc = cc
    _last_group_ms = now
    return True


def OnInit():
    global active_group, step, _last_cycle_high, _ignore_until_ms
    active_group = -1
    step = 0
    _last_cycle_high = None
    _ignore_until_ms = 0.0
    # No mutea. No envia LEDs (SEND_LEDS=False).
    arm = "MUTE KITS ON" if ENABLE_GROUP_MUTE else "MUTE KITS OFF"
    _hint("Grupos5+Cycle5 (%s, LEDs OFF). CC30-35 kits, CC22 cycle." % arm)


def OnDeInit():
    print("[Grupos5+Cycle5] off")


def OnRefresh(flags):
    # No reenviar LEDs aqui: eco MIDI = audio muerto.
    return


def _handle(event):
    cc, val = _cc_val(event)

    if cc in IGNORE_CCS:
        event.handled = False
        return False

    if cc == CYCLE_CC:
        event.handled = True
        if _cycle_edge(val):
            _advance_cycle()
        return True

    if BASE_CC <= cc < BASE_CC + NUM_GROUPS:
        event.handled = True
        if _group_edge(cc, val):
            _apply_group(cc - BASE_CC)
        return True

    event.handled = False
    return False


def OnMidiMsg(event):
    st = getattr(event, "status", 0) & 0xF0
    if st not in (0xB0, midi.MIDI_CONTROLCHANGE, 0x00):
        if getattr(event, "controlNum", None) is None and getattr(event, "data1", None) is None:
            return
    _handle(event)


def OnControlChange(event):
    _handle(event)
