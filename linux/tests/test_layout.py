"""Check real XKB compilation, modifier behavior and repeatable user install."""
import ctypes as C
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
INSTALL = ROOT / 'linux/install-user.py'

class Names(C.Structure):
    _fields_ = [(k, C.c_char_p) for k in ('rules', 'model', 'layout', 'variant', 'options')]

class LayoutTest(unittest.TestCase):
    def test_user_install_and_real_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / 'xkb'
            registry = config / 'rules/evdev.xml'
            registry.parent.mkdir(parents=True)
            registry.write_text('<xkbConfigRegistry><layoutList><layout><configItem><name>other</name><description>Other</description></configItem></layout></layoutList></xkbConfigRegistry>')
            env = dict(os.environ, XDG_CONFIG_HOME=tmp)
            for _ in range(2):
                subprocess.run([sys.executable, str(INSTALL)], env=env, check=True, stdout=subprocess.DEVNULL)
            tree = ET.parse(registry)
            self.assertEqual([x.text for x in tree.findall('./layoutList/layout/configItem/name')], ['other', 'qwertyfr_custom'])
            # Run the compiler in a new process so the isolated config is used.
            subprocess.run([sys.executable, str(Path(__file__)), '--check-keys'], env=env, check=True)


def check_keys():
    lib = C.CDLL('libxkbcommon.so.0'); ptr = C.c_void_p; uint = C.c_uint32
    def bind(name, result, args):
        f = getattr(lib, name); f.restype = result; f.argtypes = args; return f
    context = bind('xkb_context_new', ptr, [C.c_int])(0)
    names = Names(b'evdev', b'pc105', b'qwertyfr_custom', b'', b'caps:none,numpad:mac')
    km = bind('xkb_keymap_new_from_names', ptr, [ptr, C.POINTER(Names), C.c_int])(context, C.byref(names), 0)
    assert km, 'XKB map must compile'
    code = bind('xkb_keymap_key_by_name', uint, [ptr,C.c_char_p]); new = bind('xkb_state_new',ptr,[ptr]); update=bind('xkb_state_update_key',uint,[ptr,uint,C.c_int]); utf=bind('xkb_state_key_get_utf32',uint,[ptr,uint]); release=bind('xkb_state_unref',None,[ptr]);
    expected = {'TLDE':['`','~',None,None], 'AE02':['2','@','²',None], 'AE03':['3','#','®','Ê'], 'AE08':['8','*','ì','Ì'], 'AE09':['9','(','ò','Ò'], 'AD02':['w','W','è','È'], 'AD03':['e','E','é','É'], 'AD04':['r','R','ê','Ê'], 'AD06':['y','Y','û','Û'], 'AD08':['i','I','î','Î'], 'AD09':['o','O','ô','Ô'], 'AC01':['a','A','à','À'], 'AB03':['c','C','ç','Ç'], 'AD10':['p','P','œ','Œ']}
    for key, values in expected.items():
        for mods, value in zip([[], ['LFSH'], ['RALT'], ['LFSH','RALT']], values):
            if value is None: continue
            state = new(km)
            for mod in mods: update(state, code(km, mod.encode()), 1)
            actual = utf(state, code(km, key.encode()))
            assert actual == ord(value), (key, mods, value, actual)
            release(state)
    bind('xkb_keymap_unref',None,[ptr])(km)
    bind('xkb_context_unref',None,[ptr])(context)

if __name__ == '__main__':
    if '--check-keys' in sys.argv: check_keys()
    else: unittest.main()
