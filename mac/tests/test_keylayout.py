"""Check the actual macOS keylayout XML and custom bindings without a Mac."""
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
KEYLAYOUT = ROOT / "mac/bundle/qwerty-fr.bundle/Contents/Resources/qwerty-fr.keylayout"
WINDOWS = ROOT / "windows/qwertyfr.utf16le-bom.klc"


def load_layout():
    # The inherited macOS XML uses XML 1.1 character references for control
    # keys. Python's XML 1.0 parser rejects these (e.g. backspace U+0008).
    # Substitute printable stand-ins ONLY while parsing for these tests.
    raw = KEYLAYOUT.read_text(encoding="utf-8")
    raw = re.sub(r"&#x([0-9A-Fa-f]+);", lambda m: chr(0xE000 + int(m[1], 16))
                 if int(m[1], 16) in {*range(1, 9), 11, 12, *range(14, 32)} else m[0], raw)
    return ET.fromstring(raw)


def windows_rows():
    raw = WINDOWS.read_bytes()
    text = raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
    result = {}
    in_layout = False
    for line in text.splitlines():
        data = line.split("//", 1)[0].split()
        if not data:
            continue
        if data[0] == "LAYOUT":
            in_layout = True
            continue
        if data[0] == "DEADKEY":
            break
        if in_layout and len(data) >= 8 and re.fullmatch(r"[\da-fA-F]{2}", data[0]):
            result[data[1]] = tuple(data[3:8])
    return result


def decode(v):
    return chr(int(v, 16)) if len(v) == 4 else v


class KeylayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = load_layout()
        cls.maps = {(s.attrib["id"], m.attrib["index"]): m
                    for s in cls.layout.findall("keyMapSet") for m in s.findall("keyMap")}
        cls.actions = {a.attrib["id"]: a for a in cls.layout.findall("./actions/action")}

    def key(self, hardware, idx, code):
        m = self.maps[hardware, str(idx)]
        key = m.find(f"key[@code='{code}']")
        if key is None:
            return self.key(m.attrib["baseMapSet"], m.attrib["baseIndex"], code)
        return key

    def press(self, hardware, idx, code, state="none"):
        key = self.key(hardware, idx, code)
        if "output" in key.attrib:
            return key.attrib["output"], "none"
        action = self.actions[key.attrib["action"]]
        when = action.find(f"when[@state='{state}']")
        self.assertIsNotNone(when, (hardware, idx, code, state))
        return when.get("output", ""), when.get("next", "none")

    def test_custom_keys_match_windows(self):
        rows = windows_rows()
        # Windows AltGr / AltGr+Shift become macOS Option / Option+Shift.
        for name, code in {"3": 20, "8": 28, "9": 25, "W": 13, "E": 14,
                           "R": 15, "Y": 16, "I": 34, "O": 31}.items():
            for hardware in ("ISO", "ANSI"):
                for level, idx in ((0, 0), (1, 1), (3, 3), (4, 4)):
                    with self.subTest(key=name, hardware=hardware, level=level):
                        self.assertEqual(self.press(hardware, idx, code), (decode(rows[name][level]), "none"))

    def test_normal_at_and_backtick(self):
        for hardware, code in (("ISO", 10), ("ANSI", 50)):
            self.assertEqual(self.press(hardware, 0, code), ("`", "none"))
            self.assertEqual(self.press(hardware, 1, code), ("~", "none"))
            self.assertEqual(self.press(hardware, 1, 19), ("@", "none"))
            self.assertEqual(self.press(hardware, 3, code)[1], "grave accent")

    def test_math_dead_key(self):
        for hardware in ("ISO", "ANSI"):
            _, state = self.press(hardware, 3, 46)
            self.assertEqual(state, "math")
            self.assertEqual(self.press(hardware, 0, 29, state), ("〉", "none"))
            self.assertEqual(self.press(hardware, 1, 32, state), ("∩", "none"))
            # Math transformations follow the relocated accented letters.
            for code, char in ((13, "∄"), (25, "∅"), (28, "∉"), (34, "∝")):
                self.assertEqual(self.press(hardware, 3, code, state), (char, "none"))

    def test_action_and_base_references_resolve(self):
        # Some unused actions are left inherited; every referenced action
        # and base key map must still be defined.
        for key in self.layout.findall(".//key[@action]"):
            self.assertIn(key.attrib["action"], self.actions)
        for m in self.maps.values():
            if "baseMapSet" in m.attrib:
                self.assertIn((m.attrib["baseMapSet"], m.attrib["baseIndex"]), self.maps)


if __name__ == "__main__":
    unittest.main()
