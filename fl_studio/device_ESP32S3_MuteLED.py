import device
import midi
import mixer

BASE_TRACK = 1
BASE_CC = 20
COUNT = 8
CHANNEL = 0


def _cc_to_track(cc):
    if cc < BASE_CC or cc >= BASE_CC + COUNT:
        return -1
    return BASE_TRACK + (cc - BASE_CC)


def _track_to_cc(track):
    return BASE_CC + (track - BASE_TRACK)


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
    if event.status != (midi.MIDI_CONTROLCHANGE + CHANNEL):
        return

    track = _cc_to_track(event.data1)
    if track < 0:
        return

    mixer.muteTrack(track, 1 if event.data2 >= 64 else 0)
    _send_feedback(track)
    event.handled = True
