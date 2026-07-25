#Requires -Version 5.1
<#
.SYNOPSIS
  Desbloquea ESP32-S3 MIDI cuando los LEDs TX/RX parpadean pero FL/Windows no reciben CC.
.DESCRIPTION
  1) Cierra FL si esta abierto (opcional)
  2) Reinicia el servicio MidiSrv
  3) Deshabilita/habilita el dispositivo USB del ESP32 (ciclo USB)
  4) Prueba rapida: escucha MIDI 8s
#>
param(
    [switch]$KeepFL,
    [switch]$SkipTest,
    [int]$ListenSeconds = 8
)

$ErrorActionPreference = "Continue"

function Ensure-Admin {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    $p = New-Object Security.Principal.WindowsPrincipal($id)
    if ($p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { return }
    $args = @(
        "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", "`"$PSCommandPath`""
    )
    if ($KeepFL) { $args += "-KeepFL" }
    if ($SkipTest) { $args += "-SkipTest" }
    $args += @("-ListenSeconds", "$ListenSeconds")
    Start-Process -FilePath "powershell.exe" -Verb RunAs -ArgumentList $args | Out-Null
    exit
}

Ensure-Admin

Write-Host ""
Write-Host "=== Reparar ESP32 MIDI ===" -ForegroundColor Cyan
Write-Host "Esto evita reiniciar toda la laptop cuando el puerto MIDI se traba." -ForegroundColor DarkGray
Write-Host ""

# 1) FL
if (-not $KeepFL) {
    $fl = Get-Process -Name "FL64", "FL64 (old)", "FL" -ErrorAction SilentlyContinue
    if ($fl) {
        Write-Host "[1/4] Cerrando FL Studio..." -ForegroundColor Yellow
        $fl | Stop-Process -Force -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
    } else {
        Write-Host "[1/4] FL no estaba abierto." -ForegroundColor DarkGray
    }
} else {
    Write-Host "[1/4] Dejando FL abierto (-KeepFL)." -ForegroundColor DarkGray
}

# 2) MidiSrv
Write-Host "[2/4] Reiniciando MidiSrv..." -ForegroundColor Yellow
Get-Process -Name "MidiSrv" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
# Windows lo vuelve a levantar al usarse; forzar arranque tocando PnP
$null = Get-PnpDevice -Class MidiEndpoint -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1
if (Get-Process -Name "MidiSrv" -ErrorAction SilentlyContinue) {
    Write-Host "      MidiSrv OK." -ForegroundColor Green
} else {
    Write-Host "      MidiSrv se iniciara al abrir FL / al escuchar MIDI." -ForegroundColor DarkGray
}

# 3) Ciclo USB del ESP32
Write-Host "[3/4] Ciclando dispositivo USB ESP32..." -ForegroundColor Yellow
$usbDevs = Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue | Where-Object {
    $_.InstanceId -like "USB\VID_303A&PID_1001*" -or
    ($_.FriendlyName -eq "ESP32-S3 MIDI Controller" -and $_.Class -eq "MEDIA")
}

if (-not $usbDevs) {
    Write-Host "      No se encontro el ESP32 USB. Conecta el RX y reintenta." -ForegroundColor Red
    Write-Host ""
    Read-Host "Enter para cerrar"
    exit 2
}

foreach ($d in $usbDevs) {
    Write-Host ("      {0} [{1}]" -f $d.FriendlyName, $d.InstanceId) -ForegroundColor DarkGray
    try {
        Disable-PnpDevice -InstanceId $d.InstanceId -Confirm:$false -ErrorAction Stop
        Start-Sleep -Milliseconds 800
        Enable-PnpDevice -InstanceId $d.InstanceId -Confirm:$false -ErrorAction Stop
        Write-Host "      Ciclo OK." -ForegroundColor Green
    } catch {
        Write-Host ("      Aviso: {0}" -f $_.Exception.Message) -ForegroundColor Yellow
        # Fallback pnputil
        $null = & pnputil /restart-device "$($d.InstanceId)" 2>&1
    }
}

Start-Sleep -Seconds 2

$check = Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue | Where-Object {
    $_.FriendlyName -eq "ESP32-S3 MIDI Controller"
}
if ($check) {
    Write-Host "      ESP32 visible de nuevo." -ForegroundColor Green
} else {
    Write-Host "      ESP32 no reaparecio aun. Desconecta/conecta el cable USB del RX." -ForegroundColor Yellow
}

# 4) Prueba MIDI corta
if (-not $SkipTest) {
    Write-Host "[4/4] Prueba MIDI (${ListenSeconds}s) — pulsa un boton del TX..." -ForegroundColor Yellow
    $listen = Join-Path $PSScriptRoot "midi_listen_esp32.py"
    if (Test-Path $listen) {
        # Override duration via env-less edit: run inline short listener
        $py = @"
import ctypes, ctypes.wintypes as w, time, sys
winmm=ctypes.WinDLL('winmm')
CALLBACK_FUNCTION=0x30000; MIM_DATA=0x3C3
msgs=[]
MidiInProc=ctypes.WINFUNCTYPE(None,w.HANDLE,w.UINT,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p)
@MidiInProc
def cb(h,msg,inst,p1,p2):
    if msg==MIM_DATA:
        d=int(p1); msgs.append((d&0xFF,(d>>8)&0xFF,(d>>16)&0xFF))
n=winmm.midiInGetNumDevs()
if n<=0:
    print('No hay puertos MIDI IN'); sys.exit(3)
h=w.HANDLE(); err=winmm.midiInOpen(ctypes.byref(h),0,cb,0,CALLBACK_FUNCTION)
if err:
    print('midiInOpen', err); sys.exit(4)
winmm.midiInStart(h)
t0=time.time(); last=0; seconds=$ListenSeconds
while time.time()-t0<seconds:
    if len(msgs)>last:
        for st,d1,d2 in msgs[last:]:
            print(f'  CC/MIDI status=0x{st:02X} d1={d1} d2={d2}')
        last=len(msgs)
    time.sleep(0.05)
winmm.midiInStop(h); winmm.midiInClose(h)
print('TOTAL', len(msgs))
sys.exit(0 if msgs else 1)
"@
        $tmp = Join-Path $env:TEMP "esp32_midi_probe.py"
        Set-Content -Path $tmp -Value $py -Encoding UTF8
        python $tmp
        $code = $LASTEXITCODE
        if ($code -eq 0) {
            Write-Host "      MIDI OK — ya puedes abrir FL." -ForegroundColor Green
        } else {
            Write-Host "      Aun sin MIDI. Pulsa TX durante la prueba, o desconecta/conecta el RX." -ForegroundColor Yellow
        }
    } else {
        Write-Host "      (sin midi_listen_esp32.py — salto prueba)" -ForegroundColor DarkGray
    }
} else {
    Write-Host "[4/4] Prueba omitida." -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "Listo. Abre FL y habilita ESP32 Input+Output (mismo Port)." -ForegroundColor Cyan
Write-Host ""
Read-Host "Enter para cerrar"
