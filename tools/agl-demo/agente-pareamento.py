"""Agente BlueZ para um único aparelho no snapshot da demo."""

import ctypes
import sys

import dbus
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop


AGENT = "org.bluez.Agent1"
DEVICE = "org.bluez.Device1"
BLUEZ = "org.bluez"
PATH = "/cronos/agl/teste"
A2DP = {"0000110a-0000-1000-8000-00805f9b34fb", "0000110b-0000-1000-8000-00805f9b34fb"}


class Rejected(dbus.DBusException):
    _dbus_error_name = "org.bluez.Error.Rejected"


class PairingAgent(dbus.service.Object):
    def __init__(self, bus, device_path):
        super().__init__(bus, PATH)
        self.device_path = device_path
        self.bluez_owner = bus.get_name_owner(BLUEZ)
        self.confirmed = False

    @dbus.service.method(AGENT, in_signature="ou", out_signature="", sender_keyword="sender")
    def RequestConfirmation(self, device, passkey, sender):
        if sender != self.bluez_owner or device != self.device_path or self.confirmed:
            raise Rejected("fora do dispositivo ou da tentativa autorizada")
        self.confirmed = True
        print("CRONOS_DBUS_CONFIRMADO", flush=True)

    @dbus.service.method(AGENT, in_signature="os", out_signature="", sender_keyword="sender")
    def AuthorizeService(self, device, uuid, sender):
        if sender != self.bluez_owner or device != self.device_path or not self.confirmed or uuid.lower() not in A2DP:
            raise Rejected("fora do perfil de áudio em teste")
        print("CRONOS_A2DP_AUTORIZADO", flush=True)

    @dbus.service.method(AGENT, in_signature="", out_signature="")
    def Cancel(self):
        print("CRONOS_DBUS_CANCELADO", flush=True)

    @dbus.service.method(AGENT, in_signature="", out_signature="")
    def Release(self):
        pass

    def properties_changed(self, interface, changed, invalidated):
        if interface == DEVICE and (changed.get("Paired") or changed.get("Bonded")):
            print("CRONOS_DBUS_PAREADO", flush=True)


def main():
    DBusGMainLoop(set_as_default=True)
    bus = dbus.SystemBus()
    device_path = "/org/bluez/hci0/dev_" + sys.argv[1].replace(":", "_").upper()
    agent = PairingAgent(bus, device_path)
    bus.add_signal_receiver(agent.properties_changed, signal_name="PropertiesChanged",
                            dbus_interface=dbus.PROPERTIES_IFACE, bus_name=BLUEZ, path=device_path)
    manager = dbus.Interface(bus.get_object(BLUEZ, "/org/bluez"), "org.bluez.AgentManager1")
    manager.RegisterAgent(PATH, "DisplayYesNo")
    manager.RequestDefaultAgent(PATH)
    print("CRONOS_DBUS_PRONTO", flush=True)
    if "--iniciar" in sys.argv[2:]:
        def pair_failed(error):
            print(f"CRONOS_DBUS_FALHOU: {error.get_dbus_name()}", flush=True)

        device = dbus.Interface(bus.get_object(BLUEZ, device_path), DEVICE)
        device.Pair(reply_handler=lambda: None, error_handler=pair_failed, timeout=50)
        print("CRONOS_DBUS_PEDIDO", flush=True)

    # dbus-python usa o contexto padrão do GLib. A demo já inclui libglib.
    glib = ctypes.CDLL("libglib-2.0.so.0")
    glib.g_main_loop_new.argtypes = (ctypes.c_void_p, ctypes.c_int)
    glib.g_main_loop_new.restype = ctypes.c_void_p
    glib.g_main_loop_run.argtypes = (ctypes.c_void_p,)
    glib.g_main_loop_run(glib.g_main_loop_new(None, 0))


if __name__ == "__main__":
    main()
