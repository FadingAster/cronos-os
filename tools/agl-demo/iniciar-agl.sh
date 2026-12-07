#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"

viewer_url='http://127.0.0.1:6080/vnc.html?autoconnect=true&resize=scale'
exec 9>/tmp/cronos-agl-demo.lock
if ! flock -n 9; then
    explorer.exe "$viewer_url" || true
    exit 0
fi

qemu-system-x86_64 \
    -name 'Automotive Grade Linux Vimba 22.0.1 - IVI Flutter' \
    -machine q35,accel=kvm:tcg \
    -cpu qemu64,+ssse3,+sse4.1,+sse4.2,+popcnt,-svm -smp 4 -m 2048 \
    -kernel bzImage \
    -append 'root=/dev/vda rw rootwait console=ttyS0,115200 video=Virtual-1:1080x1920' \
    -drive file=agl-ivi-demo-flutter-qemux86-64-20261028160221.ext4,if=virtio,format=raw \
    -snapshot -nic none -vga none -device virtio-vga,xres=1080,yres=1920 \
    -display none -vnc 127.0.0.1:9 \
    -device qemu-xhci -device usb-tablet -device virtio-rng-pci \
    -audiodev pa,id=audio -device intel-hda -device hda-duplex,audiodev=audio \
    -monitor none -serial file:boot.log 9>&- &
vm_pid=$!
websockify --web=/usr/share/novnc 127.0.0.1:6080 127.0.0.1:5909 9>&- &
viewer_pid=$!
trap 'kill "$vm_pid" "$viewer_pid" 2>/dev/null || true' EXIT
trap 'exit 0' INT TERM HUP

for attempt in {1..50}; do
    kill -0 "$vm_pid" "$viewer_pid"
    if curl -fsS -o /dev/null http://127.0.0.1:6080/vnc.html 2>/dev/null; then
        echo "Open the AGL demo in your browser at $viewer_url"
        explorer.exe "$viewer_url" || true
        wait -n "$vm_pid" "$viewer_pid"
        exit
    fi
    sleep 0.2
done

echo 'The local AGL viewer did not start.' >&2
exit 1
