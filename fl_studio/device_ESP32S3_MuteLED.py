import device
import midi
import mixer
import transport

# Mapeo de tonos exclusivos: 6 tracks de guitarra
BASE_TRACK = 1
COUNT = 6
BASE_CC = 20
CHANNEL = 0
ACCEPT_ANY_CHANNEL = True

# Nota del teclado para arrancar la pista con sample trigger
START_NOTE = 60          # C4, cambia si usas otra tecla
START_NOTE_CHANNEL = 0
START_VELOCITY = 1

# BPM de referencia
TARGET_BPM = 112

selected_track = -1


def _cc_to_track(cc):
    if cc < BASE_CC or cc >= BASE_CC + COUNT:
        return -1
    return BASE_TRACK + (cc - BASE_CC)


def _track_to_cc(track):
    return BASE_CC + (track - BASE_TRACK)


def _send_feedback(track, value):
    cc = _track_to_cc(track)
    device.midiOutMsg(midi.MIDI_CONTROLCHANGE + CHANNEL, cc, value)


def _send_all_feedback():
    for track in range(BASE_TRACK, BASE_TRACK + COUNT):
        value = 127 if track == selected_track else 0
        _send_feedback(track, value)


def _select_tone(track):
    global selected_track
    if track < BASE_TRACK or track >= BASE_TRACK + COUNT:
        return

    selected_track = track

    for t in range(BASE_TRACK, BASE_TRACK + COUNT):
        mixer.muteTrack(t, 0 if t == track else 1)

    _send_all_feedback()


def _start_playback():
    try:
        transport.play()
    except Exception:
        pass

    try:
        transport.setSongTempo(TARGET_BPM)
    except Exception:
        pass


def OnInit():
    _send_all_feedback()


def OnRefresh(flags):
    _send_all_feedback()


def OnMidiMsg(event):
    event_channel = event.status & 0x0F
    event_type = event.status & 0xF0

    if not ACCEPT_ANY_CHANNEL and event_channel != CHANNEL:
        return

    if event_type == midi.MIDI_CONTROLCHANGE:
        track = _cc_to_track(event.data1)
        if track >= 0 and event.data2 >= 64:
            _select_tone(track)
            event.handled = True
            return
        return

    if event_type == midi.MIDI_NOTEON and event.data2 > 0:
        if event.data1 == START_NOTE:
            _start_playback()
            event.handled = True
            return

    if event_type == midi.MIDI_NOTEOFF or (event_type == midi.MIDI_NOTEON and event.data2 == 0):
        if event.data1 == START_NOTE:
            event.handled = True
            return
