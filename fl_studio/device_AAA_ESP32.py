import device
import midi

def OnInit():
    pass

def OnMidiMsg(event):
    event.handled = False
