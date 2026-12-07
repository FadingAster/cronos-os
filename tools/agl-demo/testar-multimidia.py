#!/usr/bin/env python3
"""Testa áudio e enumeração Bluetooth na demo AGL, com disco em snapshot."""

import argparse
import array
import math
import os
from pathlib import Path
import re
import select
import subprocess
import sys
import tempfile
import time
import wave


DEMO = Path(__file__).resolve().parent
BLUETOOTH_COMMANDS = r"""
printf 'Controladores Bluetooth (sysfs): '
ls -d /sys/class/bluetooth/hci[0-9]* 2>/dev/null | wc -l
printf 'Controladores Bluetooth (BlueZ): '
timeout 5 bluetoothctl list | awk '/^Controller / {n++} END {print n+0}'
if ls -d /sys/class/bluetooth/hci[0-9]* >/dev/null 2>&1; then
    for radio in /sys/class/rfkill/rfkill*; do
        if [ -f "$radio/type" ] && [ "$(cat "$radio/type")" = bluetooth ]; then
            soft=$(cat "$radio/soft")
            hard=$(cat "$radio/hard")
            printf 'Bloqueio Bluetooth inicial (soft/hard): %s/%s\n' "$soft" "$hard"
            if [ "$soft" = 1 ] && [ "$hard" = 0 ]; then
                echo 0 > "$radio/soft"
            fi
        fi
    done
    for attempt in 1 2 3 4 5; do
        if timeout 3 bluetoothctl show | grep -q 'Powered: yes'; then
            break
        fi
        if [ "$attempt" = 2 ] || [ "$attempt" = 4 ]; then
            timeout 3 bluetoothctl power on
        fi
        sleep 2
    done
    timeout 5 bluetoothctl show | awk '/Powered:|Pairable:/ {print}'
    journalctl -b -u bluetooth.service -n 15 --no-pager -o cat |
        grep -Ei 'failed|error|unexpected' |
        sed -E 's/([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}/[MAC]/g'
fi
dmesg | grep -Ei 'Bluetooth:|usb.*(8087|0029|error|reset)|hci[0-9]' | tail -n 24 |
    sed -E 's/([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}/[MAC]/g'
"""

GUEST_COMMANDS = r"""
printf '\nAGL_TESTE_INICIO\n'
for service in pipewire.service bluetooth.service; do
    printf '%s: ' "$service"
    systemctl is-active "$service"
done
systemctl list-units --plain --no-legend --state=running 'wireplumber*.service' | awk '{print $1 ": " $3}'
""" + BLUETOOTH_COMMANDS + r"""
echo 'Dispositivos ALSA:'
aplay -l
pw_socket=$(find /run -type s -name pipewire-0 2>/dev/null | head -n 1)
if [ -n "$pw_socket" ]; then
    export PIPEWIRE_RUNTIME_DIR="${pw_socket%/*}"
fi
wpctl inspect @DEFAULT_AUDIO_SINK@ | awk '/node.name =|node.description =|device.api =/'
python3 - <<'PY_TOM'
import math, struct, wave
with wave.open('/tmp/cronos-tom.wav', 'wb') as out:
    out.setparams((1, 2, 48000, 0, 'NONE', 'not compressed'))
    out.writeframes(b''.join(struct.pack('<h', int(10000 * math.sin(2 * math.pi * 440 * i / 48000))) for i in range(96000)))
PY_TOM
for volume in 0.25 0.75; do
    if wpctl set-volume @DEFAULT_AUDIO_SINK@ "$volume" && wpctl get-volume @DEFAULT_AUDIO_SINK@; then
        timeout 8 pw-play /tmp/cronos-tom.wav
        printf 'pw-play(%s)=%s\n' "$volume" "$?"
        sleep 1.5
    fi
done
echo AGL_TESTE_FIM
poweroff
"""


def read_until(vm, transcript, pattern, seconds, start=0):
    deadline = time.monotonic() + seconds
    pattern = re.compile(pattern)
    while not (match := pattern.search(transcript, start)):
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not select.select([vm.stdout], [], [], remaining)[0]:
            raise RuntimeError(f"tempo esgotado esperando {pattern!r}")
        chunk = os.read(vm.stdout.fileno(), 65536)
        if not chunk:
            raise RuntimeError(f"QEMU encerrou esperando {pattern!r}")
        transcript.extend(chunk)
    return match


def send_to_guest(vm, commands):
    vm.stdin.write((commands + "\n").replace("\n", "\r").encode())
    vm.stdin.flush()


def report_pairing_diagnostics(vm, transcript, in_bluetoothctl=True):
    send_to_guest(vm, ("quit\n" if in_bluetoothctl else "") +
                  "printf '\\nDIAGNOSTICO_INICIO\\n'; "
                  "if [ -f /tmp/cronos-btmon.log ]; then "
                  "grep -Ei 'Connect (Request|Complete)|Disconnect Complete|Link Key Request|PIN Code Request|PIN or Key Missing|Authentication (Complete|Failure)|Simple Pairing Complete|Pairing Failed|Connection Rejected|IO Capability|User Confirmation' /tmp/cronos-btmon.log | tail -n 28; "
                  "else echo 'btmon indisponível'; fi; "
                  "printf 'DIAGNOSTICO_FIM\\n'")
    read_until(vm, transcript, rb"\nDIAGNOSTICO_FIM\r?\n", 6)
    diagnosis = re.search(rb"\nDIAGNOSTICO_INICIO\r?\n(.*?)\n?DIAGNOSTICO_FIM\r?\n", transcript, re.DOTALL)
    if diagnosis:
        print(diagnosis[1].decode(errors="replace").strip() or "Nenhum evento de conexão no monitor HCI.", flush=True)
    for event in (b"Request confirmation", b"Request authorization", b"Request canceled", b"Agent released"):
        if event in transcript:
            print(f"Evento do agente: {event.decode()}", flush=True)


def find_phone(vm, transcript, phone_name):
    send_to_guest(vm, "discoverable off\nscan bredr")
    read_until(vm, transcript, rb"Discovery started|Discovering: yes", 10)
    print("BUSCANDO CELULAR: abra a tela de adicionar novo dispositivo no celular.", flush=True)
    pattern = (rb"Device ((?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}) (?:Name: |Alias: )?"
               + re.escape(phone_name.encode()) + rb"[ \t]*\r?\n")
    pattern = re.compile(pattern, re.IGNORECASE)
    read_until(vm, transcript, pattern, 65)
    matches = set(pattern.findall(transcript))
    if len(matches) != 1:
        raise RuntimeError("mais de um dispositivo respondeu com o nome informado")
    return matches.pop().decode()


def initiate_phone_pairing(vm, transcript, phone_name):
    address = find_phone(vm, transcript, phone_name)
    send_to_guest(vm, f"scan off\npair {address}")
    print("CELULAR ENCONTRADO: pedido de pareamento enviado pelo AGL.", flush=True)


def capture_phone_audio(vm, transcript, paired):
    audio_services = {b"0000110a-0000-1000-8000-00805f9b34fb", b"0000110b-0000-1000-8000-00805f9b34fb"}
    offset = paired.end()
    deadline = time.monotonic() + 65
    print("AUDIO PRONTO: toque música no celular por 30 segundos.", flush=True)
    while time.monotonic() < deadline:
        try:
            request = read_until(vm, transcript, rb"Authorize service ([0-9a-fA-F-]{36})",
                                 deadline - time.monotonic(), start=offset)
        except RuntimeError:
            break
        offset = request.end()
        allowed = request[1].lower() in audio_services
        send_to_guest(vm, "yes" if allowed else "no")
        if allowed:
            print("Perfil A2DP autorizado para o aparelho pareado.", flush=True)
    finish_capture(vm, transcript, in_bluetoothctl=True)


def finish_capture(vm, transcript, in_bluetoothctl):
    send_to_guest(vm, ("quit\n" if in_bluetoothctl else "") + "printf '\\nAGL_AUDIO_INICIO\\n'; "
                  "grep -Ei 'AVDTP: (Start|Suspend|Close)' /tmp/cronos-btmon.log 2>/dev/null | tail -n 8; "
                  "printf 'AGL_AUDIO_FIM\\n'; poweroff")
    read_until(vm, transcript, rb"\nAGL_AUDIO_FIM\r?\n", 10)
    report = re.search(rb"\nAGL_AUDIO_INICIO\r?\n(.*?)AGL_AUDIO_FIM\r?\n", transcript, re.DOTALL)[1]
    print(report.decode(errors="replace").strip() or "Sem evento AVDTP de reprodução na captura HCI.")
    vm.communicate(timeout=25)


def prepare_radio(vm, transcript):
    send_to_guest(vm, "sh <<'AGL_RADIO_EOF'\n" + BLUETOOTH_COMMANDS + "AGL_RADIO_EOF")
    read_until(vm, transcript, rb"Powered: yes", 35)
    send_to_guest(vm, "if command -v btmon >/dev/null; then btmon > /tmp/cronos-btmon.log 2>&1 & fi")


def pair_phone_dbus(vm, transcript, phone_name, outbound):
    prepare_radio(vm, transcript)
    send_to_guest(vm, "stty echo cols 120 rows 32; TERM=vt100 bluetoothctl")
    address = find_phone(vm, transcript, phone_name)
    send_to_guest(vm, "scan off\nquit\nstty -echo")
    agent = (DEMO / "agente-pareamento.py").read_text(encoding="utf-8")
    send_to_guest(vm, "cat > /tmp/cronos-agent.py <<'CRONOS_AGENT_EOF'\n" + agent + "CRONOS_AGENT_EOF")
    send_to_guest(vm, "bluetoothctl system-alias 'Cronos AGL'; bluetoothctl pairable on")
    option = " --iniciar" if outbound else ""
    send_to_guest(vm, f"timeout 170 python3 /tmp/cronos-agent.py {address}{option} &")
    try:
        read_until(vm, transcript, rb"CRONOS_DBUS_PRONTO\r?\n", 10)
    except RuntimeError:
        for line in transcript.decode(errors="replace").splitlines()[-35:]:
            if re.match(r"^(Traceback|  File |[A-Za-z_][\w.]+(?:Error|Exception):|.*python3:)", line):
                print(line, flush=True)
        raise
    if outbound:
        read_until(vm, transcript, rb"CRONOS_DBUS_PEDIDO\r?\n", 10)
        print("PEDIDO ENVIADO: Cronos AGL ao Motorola", flush=True)
    else:
        send_to_guest(vm, "bluetoothctl discoverable-timeout 50; bluetoothctl discoverable on")
        read_until(vm, transcript, rb"Changing discoverable on succeeded", 10)
        print("PAREAMENTO DISPONÍVEL: Cronos AGL (50 segundos)", flush=True)
    try:
        confirmation = read_until(vm, transcript, rb"\nCRONOS_DBUS_CONFIRMADO\r?\n|CRONOS_DBUS_FALHOU: ([\w.]+)", 55)
        if confirmation[1]:
            raise RuntimeError(confirmation[1].decode())
        print("O BlueZ recebeu a confirmação pelo D-Bus.", flush=True)
        paired = read_until(vm, transcript, rb"\nCRONOS_DBUS_PAREADO\r?\n|CRONOS_DBUS_FALHOU: ([\w.]+)",
                            40, start=confirmation.end())
        if paired[1]:
            raise RuntimeError(paired[1].decode())
    except RuntimeError:
        report_pairing_diagnostics(vm, transcript, in_bluetoothctl=False)
        raise
    send_to_guest(vm, "bluetoothctl discoverable off; bluetoothctl pairable off")
    print("PAREAMENTO CONFIRMADO NO BLUEZ", flush=True)
    print("AUDIO PRONTO: toque música no celular por 30 segundos.", flush=True)
    time.sleep(65)
    finish_capture(vm, transcript, in_bluetoothctl=False)


def pair_phone(vm, transcript, confirm_immediately, phone_name):
    prepare_radio(vm, transcript)
    send_to_guest(vm, "stty echo cols 120 rows 32; TERM=vt100 bluetoothctl --agent DisplayYesNo")
    read_until(vm, transcript, rb"Agent registered", 10)
    send_to_guest(vm, "default-agent")
    read_until(vm, transcript, rb"Default agent request successful", 8)
    seconds = 40 if confirm_immediately else 90
    send_to_guest(vm, 'system-alias "Cronos Audio"\npairable on')
    if phone_name:
        initiate_phone_pairing(vm, transcript, phone_name)
    else:
        send_to_guest(vm, f"discoverable-timeout {seconds}\ndiscoverable on")
        read_until(vm, transcript, rb"Discoverable: yes|Changing discoverable on succeeded", 10)
        print(f"PAREAMENTO DISPONÍVEL: Cronos Audio ({seconds} segundos)", flush=True)
    try:
        read_until(vm, transcript, rb"Confirm passkey\s+(\d{6})", seconds + 5)
    except RuntimeError:
        report_pairing_diagnostics(vm, transcript)
        raise
    passkey = re.search(rb"Confirm passkey\s+(\d{6})", transcript)[1].decode()
    if confirm_immediately:
        send_to_guest(vm, "yes")
        print(f"Código confirmado no AGL: {passkey}", flush=True)
    else:
        print(f"Código do AGL: {passkey}", flush=True)
        response = sys.stdin.readline() if select.select([sys.stdin], [], [], 25)[0] else ""
        if response.strip() != "sim":
            send_to_guest(vm, "no")
            raise RuntimeError("pareamento sem confirmação do código")
        send_to_guest(vm, "yes")
    try:
        paired = read_until(vm, transcript, rb"(?:Paired|Bonded): yes|Pairing successful", 35)
    except RuntimeError:
        report_pairing_diagnostics(vm, transcript)
        raise
    send_to_guest(vm, "discoverable off\npairable off")
    print("PAREAMENTO CONFIRMADO NO BLUEZ", flush=True)
    capture_phone_audio(vm, transcript, paired)


def measure_tones(capture):
    groups = []
    with wave.open(str(capture)) as wav:
        if wav.getsampwidth() != 2:
            raise RuntimeError("a captura não está em PCM de 16 bits")
        block_size = wav.getframerate() // 10
        current = []
        while block := wav.readframes(block_size):
            samples = array.array("h", block)[::wav.getnchannels()]
            if not samples:
                break
            rms = math.sqrt(sum(sample * sample for sample in samples) / len(samples))
            if rms >= 100:
                current.append(rms)
            elif current:
                groups.append(current)
                current = []
        if current:
            groups.append(current)
    return [round(max(group), 1) for group in groups if len(group) >= 10]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--intel-bluetooth", action="store_true",
                        help="repassar o adaptador USB Intel 8087:0029 já disponível no Ubuntu")
    parser.add_argument("--parear-celular", action="store_true",
                        help="permitir temporariamente o pareamento após confirmação do código")
    parser.add_argument("--confirmar-automaticamente", action="store_true",
                        help="aceitar um único pedido de confirmação na janela curta do teste")
    parser.add_argument("--celular", help="iniciar o pareamento procurando o nome Bluetooth informado")
    parser.add_argument("--agente-dbus", action="store_true",
                        help="aceitar a confirmação pelo agente D-Bus restrito ao celular localizado")
    parser.add_argument("--iniciar", action="store_true", help="iniciar o pareamento pelo agente D-Bus")
    args = parser.parse_args()
    if args.agente_dbus and not args.celular:
        parser.error("--agente-dbus requer --celular com o nome Bluetooth do aparelho")
    if args.iniciar and not args.agente_dbus:
        parser.error("--iniciar requer --agente-dbus")
    with tempfile.TemporaryDirectory(prefix="cronos-agl-") as temp:
        capture = Path(temp) / "audio.wav"
        vm_args = [
            "qemu-system-x86_64", "-machine", "q35,accel=kvm:tcg",
            "-cpu", "qemu64,+ssse3,+sse4.1,+sse4.2,+popcnt,-svm",
            "-smp", "4", "-m", "2048", "-kernel", "bzImage",
            "-append", "root=/dev/vda rw rootwait console=ttyS0,115200 video=Virtual-1:1080x1920",
            "-drive", "file=agl-ivi-demo-flutter-qemux86-64-20261028160221.ext4,if=virtio,format=raw",
            "-snapshot", "-nic", "none", "-vga", "none", "-device", "virtio-vga,xres=1080,yres=1920",
            "-display", "none", "-serial", "stdio", "-monitor", "none",
            "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "virtio-rng-pci",
            "-audiodev", f"wav,id=audio,path={capture}", "-device", "intel-hda",
            "-device", "hda-duplex,audiodev=audio",
        ]
        pair = args.parear_celular or args.confirmar_automaticamente or args.celular
        if args.intel_bluetooth or pair:
            vm_args += ["-device", "usb-host,vendorid=0x8087,productid=0x0029"]
        transcript = bytearray()
        with subprocess.Popen(vm_args, cwd=DEMO, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT) as vm:
            try:
                print("Iniciando AGL Vimba em snapshot", flush=True)
                read_until(vm, transcript, rb"qemux86-64 login: ?", 100)
                vm.stdin.write(b"root\r")
                vm.stdin.flush()
                read_until(vm, transcript, rb"(?:root@)?qemux86-64[^\r\n]*# ?", 25)
                send_to_guest(vm, "stty -echo")
                if pair:
                    if args.agente_dbus:
                        pair_phone_dbus(vm, transcript, args.celular, args.iniciar)
                    else:
                        pair_phone(vm, transcript, args.confirmar_automaticamente, args.celular)
                    print(f"Trechos de áudio capturados (pico RMS): {measure_tones(capture)}")
                    return
                send_to_guest(vm, "sh <<'AGL_FIM_SCRIPT'\n" + GUEST_COMMANDS + "AGL_FIM_SCRIPT")
                read_until(vm, transcript, rb"\nAGL_TESTE_FIM\r?\n", 45)
                match = re.search(rb"\nAGL_TESTE_INICIO\r?\n(.*?)\nAGL_TESTE_FIM\r?\n", transcript, re.DOTALL)
                if match is None:
                    raise RuntimeError("início do resultado ausente no console serial")
                results = match[1].decode(errors="replace").strip()
                print(results)
                # Drenar o console até o desligamento para o QEMU finalizar o cabeçalho do WAV.
                vm.communicate(timeout=25)
            except (RuntimeError, subprocess.TimeoutExpired) as error:
                if not pair:
                    tail = transcript.decode(errors="replace").splitlines()[-16:]
                    print("\n".join(line for line in tail if "\x1b]3008" not in line))
                raise SystemExit(str(error)) from error
            finally:
                if vm.poll() is None:
                    vm.terminate()
                    try:
                        vm.communicate(timeout=10)
                    except subprocess.TimeoutExpired:
                        vm.kill()
                        vm.communicate()

        levels = measure_tones(capture)
        print(f"Picos RMS por trecho de tom (PCM de 16 bits): {levels}")
        if not all(f"pw-play({volume})=0" in results.splitlines() for volume in (0.25, 0.75)):
            raise SystemExit("O PipeWire não concluiu as duas reproduções.")
        if len(levels) != 2 or levels[1] <= levels[0] * 1.2:
            raise SystemExit("A captura não confirmou dois níveis crescentes de volume.")
        if args.intel_bluetooth and "Powered: yes" not in results:
            raise SystemExit("O controlador Bluetooth não ficou ligado no AGL.")


if __name__ == "__main__":
    main()
