"""Monitor MIDI WinMM: lista puertos y escucha ESP32-S3 ~20s."""
import ctypes
import ctypes.wintypes as w
import sys
import time

winmm = ctypes.WinDLL("winmm")

CALLBACK_FUNCTION = 0x30000
MIM_DATA = 0x3C3
MAXPNAMELEN = 32


class MIDIINCAPS(ctypes.Structure):
    _fields_ = [
        ("wMid", w.WORD),
        ("wPid", w.WORD),
        ("vDriverVersion", w.DWORD),
        ("szPname", w.WCHAR * MAXPNAMELEN),
        ("dwSupport", w.DWORD),
    ]


MidiInProc = ctypes.WINFUNCTYPE(
    None, w.HANDLE, w.UINT, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
)

messages = []


@MidiInProc
def midi_callback(handle, msg, instance, param1, param2):
    if msg != MIM_DATA:
        return
    data = param1
    status = data & 0xFF
    d1 = (data >> 8) & 0xFF
    d2 = (data >> 16) & 0xFF
    messages.append((time.time(), status, d1, d2))


def list_inputs():
    n = winmm.midiInGetNumDevs()
    caps = MIDIINCAPS()
    ports = []
    for i in range(n):
        winmm.midiInGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps))
        ports.append((i, caps.szPname))
    return ports


def main():
    ports = list_inputs()
    print("Puertos MIDI IN:")
    if not ports:
        print("  (ninguno)")
        return 2
    for i, name in ports:
        print(f"  [{i}] {name}")

    target = None
    for i, name in ports:
        if "ESP32" in name.upper():
            target = i
            break
    if target is None:
        print("\nNo se encontro ESP32-S3 MIDI Controller en MIDI IN.")
        return 3

    print(f"\nEscuchando [{target}] {ports[target][1]} durante 20s...")
    print("Pulsa botones del TX ahora.\n")

    handle = w.HANDLE()
    err = winmm.midiInOpen(
        ctypes.byref(handle),
        target,
        midi_callback,
        0,
        CALLBACK_FUNCTION,
    )
    if err != 0:
        print(f"midiInOpen fallo, codigo={err}")
        return 4

    winmm.midiInStart(handle)
    t0 = time.time()
    last_count = 0
    try:
        while time.time() - t0 < 20:
            if len(messages) > last_count:
                for ts, status, d1, d2 in messages[last_count:]:
                    kind = status & 0xF0
                    ch = (status & 0x0F) + 1
                    if kind == 0xB0:
                        print(f"+{ts - t0:5.2f}s  CC ch{ch}  cc={d1}  val={d2}")
                    elif kind == 0x90:
                        print(f"+{ts - t0:5.2f}s  NoteOn ch{ch} note={d1} vel={d2}")
                    elif kind == 0x80:
                        print(f"+{ts - t0:5.2f}s  NoteOff ch{ch} note={d1} vel={d2}")
                    else:
                        print(f"+{ts - t0:5.2f}s  status=0x{status:02X} d1={d1} d2={d2}")
                last_count = len(messages)
            time.sleep(0.05)
    finally:
        winmm.midiInStop(handle)
        winmm.midiInClose(handle)

    print(f"\nTotal mensajes: {len(messages)}")
    if not messages:
        print("RESULTADO: Windows NO recibio MIDI del ESP32 en 20s.")
        return 1
    print("RESULTADO: Windows SI recibe MIDI del ESP32.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
