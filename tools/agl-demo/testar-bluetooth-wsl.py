#!/usr/bin/env python3
"""Controle de pareamento usando o BlueZ do WSL, sem iniciar o QEMU."""

import ctypes
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import threading
import time

import dbus
from dbus.mainloop.glib import DBusGMainLoop


BLUEZ = "org.bluez"
ADAPTER = "org.bluez.Adapter1"
DEVICE = "org.bluez.Device1"
AGENT = "/cronos/agl/teste"


def wait_for_adapter(manager):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        for hci in Path("/sys/class/bluetooth").glob("hci[0-9]*"):
            for parent in hci.resolve().parents:
                vendor = parent / "idVendor"
                product = parent / "idProduct"
                if vendor.is_file() and product.is_file():
                    if ((vendor.read_text().strip(), product.read_text().strip()) == ("8087", "0029")
                            and ADAPTER in manager.GetManagedObjects().get(f"/org/bluez/{hci.name}", {})):
                        return hci.name
                    break
        time.sleep(0.5)
    raise RuntimeError("o WSL não enumerou o controlador Intel no prazo")


def find_phone(manager, adapter, name):
    adapter.StartDiscovery()
    deadline = time.monotonic() + 55
    try:
        while time.monotonic() < deadline:
            matching = []
            for path, interfaces in manager.GetManagedObjects().items():
                info = interfaces.get(DEVICE, {})
                if str(info.get("Name", "")).casefold() == name.casefold():
                    matching.append((path, info))
            if len(matching) > 1:
                raise RuntimeError("mais de um dispositivo tem o nome informado")
            if matching:
                return matching[0]
            time.sleep(0.5)
    finally:
        adapter.StopDiscovery()
    raise RuntimeError("celular não foi encontrado na busca direta do WSL")


def run_pairing(phone_name, outbound):
    DBusGMainLoop(set_as_default=True)
    bus = dbus.SystemBus()
    manager = dbus.Interface(bus.get_object(BLUEZ, "/"), "org.freedesktop.DBus.ObjectManager")
    hci = wait_for_adapter(manager)
    adapter_object = bus.get_object(BLUEZ, f"/org/bluez/{hci}")
    adapter = dbus.Interface(adapter_object, ADAPTER)
    props = dbus.Interface(adapter_object, dbus.PROPERTIES_IFACE)
    agent_manager = dbus.Interface(bus.get_object(BLUEZ, "/org/bluez"), "org.bluez.AgentManager1")
    saved = props.GetAll(ADAPTER)
    registered = False
    test_path = None
    paired = False
    pair_error = None
    unlocked = []

    glib = ctypes.CDLL("libglib-2.0.so.0")
    glib.g_main_loop_new.argtypes = (ctypes.c_void_p, ctypes.c_int)
    glib.g_main_loop_new.restype = ctypes.c_void_p
    for operation in (glib.g_main_loop_run, glib.g_main_loop_quit, glib.g_main_loop_unref):
        operation.argtypes = (ctypes.c_void_p,)
    loop = glib.g_main_loop_new(None, 0)

    def paired_changed(interface, changed, invalidated):
        nonlocal paired
        if interface == DEVICE and changed.get("Paired"):
            paired = True
            glib.g_main_loop_quit(loop)

    def pair_failed(error):
        nonlocal pair_error
        pair_error = error.get_dbus_name()
        glib.g_main_loop_quit(loop)

    try:
        for radio in Path("/sys/class/rfkill").glob("rfkill*"):
            if ((radio / "name").read_text().strip() == hci
                    and (radio / "soft").read_text().strip() == "1"
                    and (radio / "hard").read_text().strip() == "0"):
                soft = radio / "soft"
                soft.write_text("0\n")
                unlocked.append(soft)
        if unlocked:
            time.sleep(2)
        if not props.Get(ADAPTER, "Powered"):
            props.Set(ADAPTER, "Powered", dbus.Boolean(True))
        print("WSL BUSCANDO O MOTOROLA", flush=True)
        path, phone = find_phone(manager, adapter, phone_name)
        if phone.get("Paired"):
            raise RuntimeError("o telefone já está pareado no BlueZ do WSL")
        test_path = path
        agent_class = runpy.run_path(str(Path(__file__).with_name("agente-pareamento.py")))["PairingAgent"]
        agent = agent_class(bus, test_path)
        agent_manager.RegisterAgent(AGENT, "DisplayYesNo")
        registered = True
        agent_manager.RequestDefaultAgent(AGENT)
        bus.add_signal_receiver(paired_changed, signal_name="PropertiesChanged",
                                dbus_interface=dbus.PROPERTIES_IFACE, bus_name=BLUEZ, path=test_path)
        props.Set(ADAPTER, "Alias", "Cronos WSL")
        props.Set(ADAPTER, "Pairable", dbus.Boolean(True))
        props.Set(ADAPTER, "DiscoverableTimeout", dbus.UInt32(50))
        props.Set(ADAPTER, "Discoverable", dbus.Boolean(not outbound))
        timer = threading.Timer(55, glib.g_main_loop_quit, (loop,))
        timer.start()
        try:
            if outbound:
                device = dbus.Interface(bus.get_object(BLUEZ, test_path), DEVICE)
                device.Pair(reply_handler=lambda: None, error_handler=pair_failed, timeout=50)
                print("PEDIDO ENVIADO: Cronos WSL ao Motorola", flush=True)
            else:
                print("PAREAMENTO DISPONÍVEL: Cronos WSL (50 segundos)", flush=True)
            glib.g_main_loop_run(loop)
        finally:
            timer.cancel()
            timer.join()
        if not paired:
            raise RuntimeError(pair_error or "o WSL não confirmou o pareamento no prazo")
        print("PAREAMENTO CONFIRMADO DIRETAMENTE NO WSL", flush=True)
        return paired
    finally:
        try:
            if paired and test_path:
                adapter.RemoveDevice(test_path)
            for name in ("Discoverable", "DiscoverableTimeout", "Pairable", "Alias", "Powered"):
                if name in saved and props.Get(ADAPTER, name) != saved[name]:
                    props.Set(ADAPTER, name, saved[name])
        finally:
            try:
                if registered:
                    agent_manager.UnregisterAgent(AGENT)
                for soft in unlocked:
                    soft.write_text("1\n")
            finally:
                glib.g_main_loop_unref(loop)


def main():
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != "--iniciar"):
        raise SystemExit("uso: testar-bluetooth-wsl.py 'nome Bluetooth do telefone' [--iniciar]")
    with tempfile.TemporaryFile() as monitor_log:
        monitor = subprocess.Popen(["btmon"], stdout=monitor_log, stderr=subprocess.STDOUT)
        try:
            run_pairing(sys.argv[1], len(sys.argv) == 3)
        finally:
            monitor.terminate()
            monitor.wait(timeout=5)
            monitor_log.seek(0)
            for line in monitor_log.read().decode(errors="replace").splitlines():
                if re.search(r"HCI (Event|Command):.*(Connect|Auth|User Confirmation|Link Key|Pairing)|Authentication Failure|PIN or Key Missing", line):
                    print(re.sub(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", "[MAC]", line))


if __name__ == "__main__":
    main()
