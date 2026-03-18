import device
import midi
import mixer

# Prueba reducida a 3 controles
# - CC20: excluyente A (track 1)
# - CC21: excluyente B (track 2)
# - CC22: on/off independiente (track 3)

CHANNEL = 0  # MIDI ch 1 en FL (0-based)
ACCEPT_ANY_CHANNEL = False

CC_EXCL_A = 20
CC_EXCL_B = 21
CC_ONOFF = 22

TRACK_EXCL_A = 1
TRACK_EXCL_B = 2
TRACK_ONOFF = 3

# Guarda la ultima seleccion cuando ambos excluyentes llegan en ON
_last_exclusive_cc = CC_EXCL_A
_excl_a_state = False
_excl_b_state = False


def _send_feedback(cc, is_on):
    value = 127 if is_on else 0
    device.midiOutMsg(midi.MIDI_CONTROLCHANGE + CHANNEL, cc, value)


def _apply_exclusive_logic():
    # Si ambos estan OFF, ambos tracks quedan OFF.
    if (not _excl_a_state) and (not _excl_b_state):
        mixer.muteTrack(TRACK_EXCL_A, 0)
        mixer.muteTrack(TRACK_EXCL_B, 0)
        return

    # Si solo uno esta ON, ese gana.
    if _excl_a_state and (not _excl_b_state):
        mixer.muteTrack(TRACK_EXCL_A, 1)
        mixer.muteTrack(TRACK_EXCL_B, 0)
        return

    if _excl_b_state and (not _excl_a_state):
        mixer.muteTrack(TRACK_EXCL_A, 0)
        mixer.muteTrack(TRACK_EXCL_B, 1)
        return

    # Si ambos llegan ON, mantiene el ultimo seleccionado.
    if _last_exclusive_cc == CC_EXCL_A:
        mixer.muteTrack(TRACK_EXCL_A, 1)
        mixer.muteTrack(TRACK_EXCL_B, 0)
    else:
        mixer.muteTrack(TRACK_EXCL_A, 0)
        mixer.muteTrack(TRACK_EXCL_B, 1)


def _send_all_feedback():
    _send_feedback(CC_EXCL_A, mixer.isTrackMuted(TRACK_EXCL_A))
    _send_feedback(CC_EXCL_B, mixer.isTrackMuted(TRACK_EXCL_B))
    _send_feedback(CC_ONOFF, mixer.isTrackMuted(TRACK_ONOFF))


def OnInit():
    _send_all_feedback()


def OnRefresh(flags):
    _send_all_feedback()


def OnMidiMsg(event):
    global _last_exclusive_cc, _excl_a_state, _excl_b_state

    if (event.status & 0xF0) != midi.MIDI_CONTROLCHANGE:
        return

    event_channel = event.status & 0x0F
    if (not ACCEPT_ANY_CHANNEL) and event_channel != CHANNEL:
        return

    is_on = event.data2 >= 64

    if event.data1 == CC_EXCL_A:
        _excl_a_state = is_on
        if is_on:
            _last_exclusive_cc = CC_EXCL_A
        _apply_exclusive_logic()
        _send_feedback(CC_EXCL_A, mixer.isTrackMuted(TRACK_EXCL_A))
        _send_feedback(CC_EXCL_B, mixer.isTrackMuted(TRACK_EXCL_B))
        event.handled = True
        return

    if event.data1 == CC_EXCL_B:
        _excl_b_state = is_on
        if is_on:
            _last_exclusive_cc = CC_EXCL_B
        _apply_exclusive_logic()
        _send_feedback(CC_EXCL_A, mixer.isTrackMuted(TRACK_EXCL_A))
        _send_feedback(CC_EXCL_B, mixer.isTrackMuted(TRACK_EXCL_B))
        event.handled = True
        return

    if event.data1 == CC_ONOFF:
        mixer.muteTrack(TRACK_ONOFF, 1 if is_on else 0)
        _send_feedback(CC_ONOFF, mixer.isTrackMuted(TRACK_ONOFF))
        event.handled = True
