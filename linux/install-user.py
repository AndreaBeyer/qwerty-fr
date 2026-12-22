#!/usr/bin/env python3
"""Install the custom layout for the current Wayland user; no sudo required."""
import os
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET

LAYOUT = 'andrea_qwerty'
DESCRIPTION = 'QWERTY-FR (Andréa)'

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode='w', encoding='utf-8', delete=False) as f:
        f.write(data)
        tmp = Path(f.name)
    try:
        os.chmod(tmp, 0o644)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def install(root):
    source = (Path(__file__).parent / 'us_qwerty-fr').read_text(encoding='utf-8')
    symbols = re.sub(r'partial alphanumeric_keys\s+xkb_symbols "qwerty-fr"',
                     'default partial alphanumeric_keys\nxkb_symbols "basic"', source, count=1)
    if symbols == source:
        raise ValueError('Missing expected layout declaration')
    symbols = re.sub(r'name\[Group1\]\s*=\s*"[^"]*";',
                     f'name[Group1] = "{DESCRIPTION}";', symbols, count=1)
    symbols = '// QWERTY-FR, adapted by Andrea Beyer; MIT license.\n' + symbols
    registry = root / 'rules' / 'evdev.xml'
    if registry.exists():
        doc = ET.parse(registry, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
        if doc.getroot().tag != 'xkbConfigRegistry':
            raise ValueError('Unexpected XKB registry; not overwriting it')
    else:
        doc = ET.ElementTree(ET.Element('xkbConfigRegistry', version='1.1'))
    layout_list = doc.getroot().find('layoutList')
    if layout_list is None:
        layout_list = ET.Element('layoutList')
        model_list = doc.getroot().find('modelList')
        doc.getroot().insert(1 if model_list is not None else 0, layout_list)
    for existing in list(layout_list):
        if existing.findtext('configItem/name') == LAYOUT:
            layout_list.remove(existing)
    item = ET.SubElement(ET.SubElement(layout_list, 'layout'), 'configItem')
    for name, value in [('name', LAYOUT), ('shortDescription', 'fr'), ('description', DESCRIPTION)]:
        ET.SubElement(item, name).text = value
    ET.SubElement(ET.SubElement(item, 'countryList'), 'iso3166Id').text = 'FR'
    ET.SubElement(ET.SubElement(item, 'languageList'), 'iso639Id').text = 'fra'
    ET.indent(doc, space='  ')
    atomic_write(root / 'symbols' / LAYOUT, symbols)
    atomic_write(registry, '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xkbConfigRegistry SYSTEM "xkb.dtd">\n' + ET.tostring(doc.getroot(), encoding='unicode') + '\n')

if __name__ == '__main__':
    root = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'xkb'
    install(root)
    print(f'{DESCRIPTION} installed to {root}. Add it in your keyboard settings; a session restart may be needed.')
