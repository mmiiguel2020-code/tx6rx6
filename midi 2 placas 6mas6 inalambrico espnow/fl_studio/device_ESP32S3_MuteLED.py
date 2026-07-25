# name=ESP32S3_MuteLED
# supportedDevices=ESP32-S3 MIDI Controller
# receiveFrom=ESP32-S3 MIDI Controller

import device
import midi
import mixer

BASE_TRACK = 1
BASE_CC = 20
COUNT = 6
CHANNEL = 0
MOMENTARY_BASE_CC = 30
ACCEPT_ANY_CHANNEL = True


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
    print("ESP32S3_MuteLED: script cargado OK")
    _send_all_feedback()


def OnRefresh(flags):
    _send_all_feedback()


def OnMidiIn(event):
    # Algunos builds de FL llaman OnMidiIn en vez de OnMidiMsg
    OnMidiMsg(event)


def OnMidiMsg(event):
    if (event.status & 0xF0) != midi.MIDI_CONTROLCHANGE:
        return

    event_channel = event.status & 0x0F
    if (not ACCEPT_ANY_CHANNEL) and event_channel != CHANNEL:
        return

    track = _cc_to_track(event.data1)
    if track >= 0:
        muted = 1 if event.data2 >= 64 else 0
        mixer.muteTrack(track, muted)
        _send_feedback(track)
        print("ESP32 toggle CC", event.data1, "-> track", track, "mute", muted)
        event.handled = True
        return

    track = _momentary_cc_to_track(event.data1)
    if track >= 0:
        muted = 1 if event.data2 >= 64 else 0
        mixer.muteTrack(track, muted)
        _send_feedback(track)
        print("ESP32 momentary CC", event.data1, "-> track", track, "mute", muted)
        event.handled = True
