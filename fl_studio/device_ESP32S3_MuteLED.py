import device
import midi
import mixer

BASE_TRACK = 1
BASE_CC = 20
COUNT = 6
CHANNEL = 0
MOMENTARY_BASE_CC = 30
ACCEPT_ANY_CHANNEL = False
ENABLE_MOMENTARY_INPUT = False


def _cc_to_track(cc):
    if cc < BASE_CC or cc >= BASE_CC + COUNT:
        return -1
    return BASE_TRACK + (cc - BASE_CC)


def _track_to_cc(track):
    return BASE_CC + (track - BASE_TRACK)


def _momentary_cc_to_track(cc):
    if cc < MOMENTARY_BASE_CC or cc >= MOMENTARY_BASE_CC + COUNT:
        return -1
    return BASE_TRACK + (cc - MOMENTARY_BASE_CC)


def _send_feedback(track):
    cc = _track_to_cc(track)
    value = 127 if mixer.isTrackMuted(track) else 0
    device.midiOutMsg(midi.MIDI_CONTROLCHANGE + CHANNEL, cc, value)


def _send_all_feedback():
    for track in range(BASE_TRACK, BASE_TRACK + COUNT):
        _send_feedback(track)


def OnInit():
    _send_all_feedback()


def OnRefresh(flags):
    _send_all_feedback()


def OnMidiMsg(event):
    if (event.status & 0xF0) != midi.MIDI_CONTROLCHANGE:
        return

    event_channel = event.status & 0x0F
    if (not ACCEPT_ANY_CHANNEL) and event_channel != CHANNEL:
        return

    # Safe mode: only physical toggle CCs (20..25) affect FL mute.
    track = _cc_to_track(event.data1)
    if track >= 0:
        mixer.muteTrack(track, 1 if event.data2 >= 64 else 0)
        _send_feedback(track)
        event.handled = True
        return

    if ENABLE_MOMENTARY_INPUT:
        track = _momentary_cc_to_track(event.data1)
        if track >= 0:
            mixer.muteTrack(track, 1 if event.data2 >= 64 else 0)
            _send_feedback(track)
            event.handled = True
