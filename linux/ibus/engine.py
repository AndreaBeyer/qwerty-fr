#!/usr/bin/python3
"""IBus simple engine for the QWERTY-FR XKB layout, no text transformation."""
import gi

gi.require_version('IBus', '1.0')
from gi.repository import GLib, IBus

ENGINE = 'xkb:qwertyfr_custom::fra'
SERVICE = 'org.freedesktop.IBus.QwertyFRCustom'


def main():
    IBus.init()
    bus = IBus.Bus.new()
    if not bus.is_connected():
        raise RuntimeError('Could not connect to IBus')
    factory = IBus.Factory.new(bus.get_connection())
    factory.add_engine(ENGINE, IBus.EngineSimple.__gtype__)
    loop = GLib.MainLoop()
    bus.connect('disconnected', lambda *_: loop.quit())
    if bus.request_name(SERVICE, 0) not in (1, 4):
        raise RuntimeError('Could not register QWERTY-FR with IBus')
    loop.run()


if __name__ == '__main__':
    main()
