import argparse
import string
import sys
from dataclasses import dataclass

import mido
from mido import Message
from pynput import keyboard


@dataclass(frozen=True)
class KeyId:
    kind: str
    value: str


def build_layout() -> list[str]:
    rows = [
        "1234567890-=" + "\\",
        "qwertyuiop[]",
        "asdfghjkl;'",
        "zxcvbnm,./",
    ]
    chars = [c for row in rows for c in row]
    chars.extend(["`", " "])
    return chars


def build_key_map(base_note: int) -> dict[KeyId, int]:
    mapping: dict[KeyId, int] = {}
    note = base_note

    for ch in build_layout():
        mapping[KeyId("char", ch)] = note
        note += 1

    specials = [
        (keyboard.Key.enter, "enter"),
        (keyboard.Key.tab, "tab"),
        (keyboard.Key.backspace, "backspace"),
        (keyboard.Key.caps_lock, "caps_lock"),
        (keyboard.Key.space, "space"),
    ]

    for _, name in specials:
        mapping[KeyId("special", name)] = note
        note += 1

    return mapping


def key_to_id(k) -> KeyId | None:
    if isinstance(k, keyboard.KeyCode):
        if k.char is None:
            return None
        return KeyId("char", k.char.lower())

    if isinstance(k, keyboard.Key):
        special_name = {
            keyboard.Key.enter: "enter",
            keyboard.Key.tab: "tab",
            keyboard.Key.backspace: "backspace",
            keyboard.Key.caps_lock: "caps_lock",
            keyboard.Key.space: "space",
        }.get(k)
        if special_name:
            return KeyId("special", special_name)

    return None


def find_port(port_hint: str) -> str:
    names = mido.get_output_names()
    if not names:
        raise RuntimeError(
            "No hay puertos MIDI OUT disponibles. Abre loopMIDI y crea un puerto, por ejemplo 'HID2MIDI'."
        )

    for name in names:
        if port_hint.lower() in name.lower():
            return name

    joined = "\n - " + "\n - ".join(names)
    raise RuntimeError(
        f"No encontré un puerto que contenga '{port_hint}'. Puertos disponibles:{joined}"
    )


def print_mapping(mapping: dict[KeyId, int], channel: int) -> None:
    print("\nMapa actual (tecla -> nota MIDI):")
    ordered = sorted(mapping.items(), key=lambda item: item[1])
    for key_id, note in ordered:
        display = key_id.value if key_id.kind == "char" else f"<{key_id.value}>"
        print(f"  {display:>10} -> note {note} (ch {channel})")
    print("")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convierte teclado HID de PC a notas MIDI para usar ML/Learn en FL Studio/SSD5."
    )
    parser.add_argument("--port", default="HID2MIDI", help="Texto del nombre del puerto MIDI de salida")
    parser.add_argument("--channel", type=int, default=10, choices=range(1, 17), help="Canal MIDI 1-16")
    parser.add_argument("--base-note", type=int, default=36, help="Nota base para la primera tecla")
    parser.add_argument("--velocity", type=int, default=100, choices=range(1, 128), help="Velocidad Note On")
    parser.add_argument("--list-only", action="store_true", help="Solo listar puertos MIDI y salir")
    parser.add_argument("--print-map", action="store_true", help="Imprime el mapa de teclas")
    args = parser.parse_args()

    if args.list_only:
        ports = mido.get_output_names()
        if not ports:
            print("No hay puertos MIDI OUT disponibles.")
            return 1
        print("Puertos MIDI OUT disponibles:")
        for name in ports:
            print(f" - {name}")
        return 0

    channel_zero_based = args.channel - 1
    mapping = build_key_map(args.base_note)

    if args.print_map:
        print_mapping(mapping, args.channel)

    port_name = find_port(args.port)
    midi = mido.open_output(port_name)
    print(f"Usando puerto MIDI OUT: {port_name}")
    print("Presiona ESC para salir.")

    active_notes: dict[KeyId, int] = {}

    def on_press(k):
        if k == keyboard.Key.esc:
            return False

        key_id = key_to_id(k)
        if key_id is None:
            return

        note = mapping.get(key_id)
        if note is None:
            return

        if key_id in active_notes:
            return

        active_notes[key_id] = note
        midi.send(Message("note_on", note=note, velocity=args.velocity, channel=channel_zero_based))

    def on_release(k):
        key_id = key_to_id(k)
        if key_id is None:
            return

        note = active_notes.pop(key_id, None)
        if note is None:
            return

        midi.send(Message("note_off", note=note, velocity=0, channel=channel_zero_based))

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

    for note in active_notes.values():
        midi.send(Message("note_off", note=note, velocity=0, channel=channel_zero_based))

    midi.close()
    print("Puente HID->MIDI detenido.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(0)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
