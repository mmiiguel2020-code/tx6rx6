# name=Grupos5 kits
# supportedDevices=ESP32-S3 MIDI Controller

"""
Solo kits: CC 30..35 excluyentes -> canales 19-48 (6 grupos de 5).

CC 20..24 = grupo excluyente de 5 (lo resuelve el ESP32).
CC 25     = on/off independiente.
Esos CC pasan libres a FL para tus Link to controller.

MIDI: ESP32 Output = OFF (si Output ON = audio muerto/saturado).
"""

import os
import time

import channels
import ui

ENABLE_GROUP_MUTE = True

LEARN_ORDER = False
RELEARN = False

SAVED_CC_ORDER = [35, 34, 31, 30, 33, 32]

FIRST_CHANNEL = 18
GROUP_SIZE = 5
NUM_GROUPS = 6
BASE_CC = 30

# CC que el script NUNCA toca (Links libres)
PASSTHROUGH_CCS = (20, 21, 22, 23, 24, 25)

MAP_FILE = r"C:\Users\MIGUEL\Documents\tools_pc\grupos5_cc_order.txt"
MAP_FILE_2 = r"C:\Users\MIGUEL\OneDrive2\Desktop\finitivo 15ago\grupos5_cc_order.txt"
MAP_FILE_3 = r"C:\Users\MIGUEL\OneDrive2\Documentos\Image-Line\FL Studio\Settings\Hardware\grupos5_cc_order.txt"
MAP_FILE_4 = os.path.join(os.environ.get("TEMP", r"C:\Users\MIGUEL\AppData\Local\Temp"), "grupos5_cc_order.txt")

cc_order = [30, 31, 32, 33, 34, 35]
cc_to_group = {}
_learning = False
_learn_list = []

active_group = -1
_last_any_ms = 0.0
_last_dup = None
_last_dup_ms = 0.0


def _now_ms():
    return time.time() * 1000.0


def _hint(msg):
    try:
        ui.setHintMsg(msg)
    except Exception:
        pass
    print("[Grupos5] " + msg)


def _rebuild_map():
    global cc_to_group
    cc_to_group = {}
    for i, cc in enumerate(cc_order):
        cc_to_group[int(cc)] = i


def _load_map():
    global cc_order
    if SAVED_CC_ORDER and len(SAVED_CC_ORDER) == NUM_GROUPS:
        cc_order = [int(x) for x in SAVED_CC_ORDER]
        _rebuild_map()
        _hint("Mapa fijo: %s" % ",".join(str(c) for c in cc_order))
        return True
    for path in (MAP_FILE, MAP_FILE_2, MAP_FILE_3, MAP_FILE_4):
        try:
            if not os.path.isfile(path):
                continue
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read().strip().splitlines()
            if not raw:
                continue
            parts = [int(x.strip()) for x in raw[0].replace(";", ",").split(",") if x.strip()]
            if len(parts) != NUM_GROUPS:
                continue
            cc_order = parts
            _rebuild_map()
            _hint("Mapa cargado: %s" % path)
            return True
        except Exception as e:
            print("[Grupos5] load fail", path, e)
    return False


def _save_map():
    line = ",".join(str(c) for c in cc_order) + "\n"
    notes = ""
    for i, c in enumerate(cc_order):
        lo = FIRST_CHANNEL + i * GROUP_SIZE + 1
        hi = lo + GROUP_SIZE - 1
        notes += "# kit %d = CC%d -> canales %d-%d\n" % (i + 1, c, lo, hi)
    ok = False
    for path in (MAP_FILE, MAP_FILE_2, MAP_FILE_3, MAP_FILE_4):
        try:
            folder = os.path.dirname(path)
            if folder and not os.path.isdir(folder):
                os.makedirs(folder)
            with open(path, "w", encoding="utf-8") as f:
                f.write(line + notes)
            ok = True
        except Exception as e:
            print("[Grupos5] save fail", path, e)
    return ok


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
    for args in ((index, muted, True), (index, muted)):
        try:
            channels.muteChannel(*args)
            return True
        except TypeError:
            continue
        except Exception:
            continue
    return False


def _group_indices(group):
    start = FIRST_CHANNEL + group * GROUP_SIZE
    return list(range(start, start + GROUP_SIZE))


def _apply_group(group):
    """Mute diferencial: solo kit anterior + nuevo (10 mutes max)."""
    global active_group
    if group < 0 or group >= NUM_GROUPS or group == active_group:
        return
    first = FIRST_CHANNEL + group * GROUP_SIZE + 1
    last = first + GROUP_SIZE - 1
    prev = active_group
    active_group = group
    if not ENABLE_GROUP_MUTE:
        _hint("Kit %d (%d-%d)" % (group + 1, first, last))
        return
    n = _channel_count()
    if prev >= 0:
        for idx in _group_indices(prev):
            if 0 <= idx < n:
                _mute(idx, 1)
        for idx in _group_indices(group):
            if 0 <= idx < n:
                _mute(idx, 0)
    else:
        # Primera vez: mutear los demas kits (necesario una sola vez)
        for g in range(NUM_GROUPS):
            want = 0 if g == group else 1
            for idx in _group_indices(g):
                if 0 <= idx < n:
                    _mute(idx, want)
    _hint("Kit %d SONANDO (%d-%d)" % (group + 1, first, last))


def _learn_press(cc):
    global _learning, cc_order
    if cc in _learn_list:
        _hint("CC%d ya va. Faltan %d" % (cc, NUM_GROUPS - len(_learn_list)))
        return
    _learn_list.append(cc)
    n = len(_learn_list)
    lo = FIRST_CHANNEL + (n - 1) * GROUP_SIZE + 1
    hi = lo + GROUP_SIZE - 1
    _hint("OK %d/6  boton=CC%d -> kit %d  canales %d-%d" % (n, cc, n, lo, hi))
    if n >= NUM_GROUPS:
        cc_order = list(_learn_list)
        _rebuild_map()
        _save_map()
        _learning = False
        _hint("LISTO MAPA: %s" % ",".join(str(c) for c in cc_order))


def _cc_val(event):
    cc = getattr(event, "controlNum", None)
    val = getattr(event, "controlVal", None)
    if cc is None:
        cc = getattr(event, "data1", -1)
    if val is None:
        val = getattr(event, "data2", 0)
    try:
        return int(cc), int(val)
    except Exception:
        return -1, 0


def _dedupe(cc, val):
    """Evita OnMidiMsg + OnControlChange duplicados (satura audio)."""
    global _last_dup, _last_dup_ms
    now = _now_ms()
    key = (cc, val)
    if _last_dup == key and (now - _last_dup_ms) < 40:
        return True
    _last_dup = key
    _last_dup_ms = now
    return False


def _press_edge(value):
    global _last_any_ms
    if value < 64:
        return False
    now = _now_ms()
    if now - _last_any_ms < 250:
        return False
    _last_any_ms = now
    return True


def OnInit():
    global active_group, _learning, _learn_list
    active_group = -1
    _learn_list = []
    _rebuild_map()
    has_map = _load_map()
    if LEARN_ORDER and (RELEARN or not has_map):
        _learning = True
        _hint(">>> APRENDER: 6 EXCLUYENTES kit 1..6")
    else:
        _learning = False
        _hint("Kits CC30-35 | CC20-25 libres | Output ESP32=OFF")


def OnDeInit():
    print("[Grupos5] off")


def OnRefresh(flags):
    return


def _handle(event):
    cc, val = _cc_val(event)
    if cc < 0:
        return False

    # CC de los botones on/off: siempre libres para Link to controller
    if cc in PASSTHROUGH_CCS:
        event.handled = False
        return False

    if BASE_CC <= cc < BASE_CC + NUM_GROUPS:
        event.handled = True
        if _dedupe(cc, val):
            return True
        if not _press_edge(val):
            return True
        if _learning:
            _learn_press(cc)
            return True
        group = cc_to_group.get(cc)
        if group is None:
            _hint("CC%d fuera de mapa" % cc)
            return True
        _apply_group(group)
        return True

    event.handled = False
    return False


def OnMidiMsg(event):
    _handle(event)


def OnControlChange(event):
    _handle(event)
