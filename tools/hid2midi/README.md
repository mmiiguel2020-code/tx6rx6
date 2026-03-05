# HID Keyboard -> MIDI (FL Studio / SSD5)

Este puente permite usar un teclado HID normal (como `K500-B61`) para enviar notas MIDI a FL Studio, de modo que `ML/Learn` en SSD5 pueda asignar cualquier tecla.

## 1) Requisitos

1. Instalar **loopMIDI** y crear un puerto virtual llamado `HID2MIDI`.
2. Tener Python 3 instalado.

## 2) Instalar dependencias

Desde esta carpeta:

```powershell
python -m pip install -r requirements.txt
```

## 3) Ejecutar el puente

```powershell
python hid_to_midi.py --port HID2MIDI --channel 10 --base-note 36 --print-map
```

- `--channel 10`: recomendado para batería.
- `--base-note 36`: arranca en C1 (kick típico GM).
- `--print-map`: muestra qué nota corresponde a cada tecla.

Para ver puertos disponibles:

```powershell
python hid_to_midi.py --list-only
```

## 4) Configurar FL Studio

1. `Options > MIDI Settings`.
2. En **Input**, habilitar el puerto virtual (`HID2MIDI`).
3. Tipo de controlador: **Generic controller**.

## 5) Asignar en SSD5 con ML

1. Abrir SSD5 en modo Edit.
2. Clic en un pad/articulación.
3. Activar `ML/Learn`.
4. Pulsar la tecla física del teclado HID.

SSD5 recibirá una nota MIDI y quedará asignada.

## 6) Salir

- Presionar `ESC` en la consola del script para detener el puente.
