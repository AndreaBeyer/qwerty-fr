#!/usr/bin/env python3
"""Optional per-user IBus integration for GNOME's Wayland session."""
import os
from pathlib import Path
import shlex
import subprocess
import sys
import xml.etree.ElementTree as ET

SERVICE = 'org.freedesktop.IBus.session.GNOME.service'
COMPONENT = 'org.freedesktop.IBus.QwertyFRCustom'
ENGINE = 'xkb:qwertyfr_custom::fra'
LAYOUT = 'qwertyfr_custom'
SYSTEM_COMPONENTS = '/usr/share/ibus/component'
DROPIN = '60-qwertyfr-custom.conf'
PYTHON = '/usr/bin/python3'


def component_xml(engine):
    component = ET.Element('component')
    for tag, text in (
        ('name', COMPONENT), ('description', 'QWERTY-FR simple keyboard'),
        ('exec', f'{PYTHON} {shlex.quote(str(engine))}'), ('version', '1.0'),
        ('license', 'MIT'), ('author', 'QWERTY-FR'),
        ('homepage', 'https://qwerty-fr.org'), ('textdomain', 'ibus'),
    ):
        ET.SubElement(component, tag).text = text
    item = ET.SubElement(ET.SubElement(component, 'engines'), 'engine')
    for tag, text in (
        ('name', ENGINE), ('language', 'fr'), ('layout', LAYOUT),
        ('longname', 'QWERTY-FR'), ('description', 'QWERTY-FR'),
        ('icon', 'ibus-keyboard'), ('rank', '1'),
        ('author', 'QWERTY-FR'), ('license', 'MIT'),
    ):
        ET.SubElement(item, tag).text = text
    ET.indent(component, space='  ')
    return ET.tostring(component, encoding='utf-8', xml_declaration=True) + b'\n'


def contains_component_path(text):
    return any('IBUS_COMPONENT_PATH' in line for line in text.splitlines()
               if not line.lstrip().startswith(('#', ';')))


def existing_service_settings(config, own_dropin, data):
    # Check all relevant per-user and common systemd directories, including
    # before the user's manager is running (e.g. installation before login).
    roots = [config / 'systemd/user', data / 'systemd/user',
             Path('/etc/systemd/user'), Path('/usr/lib/systemd/user'),
             Path('/usr/local/lib/systemd/user'), Path('/run/systemd/user')]
    if os.environ.get('XDG_RUNTIME_DIR'):
        roots.append(Path(os.environ['XDG_RUNTIME_DIR']) / 'systemd/user')
    for root in roots:
        for path in [root / SERVICE, *(root / f'{SERVICE}.d').glob('*.conf')]:
            if path == own_dropin or not path.is_file():
                continue
            if contains_component_path(path.read_text(encoding='utf-8')):
                raise ValueError(f'Another IBus component path is configured in {path}; not changing it.')
    # The current manager may also use a custom unit search path. Inspect the
    # effective files if a user systemd bus is available, without reloading it.
    result = subprocess.run(['systemctl', '--user', '--no-pager', 'cat', SERVICE],
                            capture_output=True, text=True, check=False)
    if result.returncode == 0:
        current = None
        for line in result.stdout.splitlines():
            if line.startswith('# /'):
                current = Path(line[2:])
            elif current != own_dropin and contains_component_path(line):
                raise ValueError(f'Another IBus component path is configured in {current}; not changing it.')
    result = subprocess.run(['systemctl', '--user', 'show-environment'],
                            capture_output=True, text=True, check=False)
    return [line.partition('=')[2] for line in result.stdout.splitlines()
            if line.startswith('IBUS_COMPONENT_PATH=')]


def planned_files(config, data):
    install_dir = data / 'qwertyfr-custom' / 'ibus'
    components = install_dir / 'components'
    engine = install_dir / 'engine.py'
    dropin = config / 'systemd/user' / f'{SERVICE}.d' / DROPIN
    paths = f'{SYSTEM_COMPONENTS}:{components}'
    # Colon separates directories; systemd's Environment parser also expands
    # %-specifiers. Reject unusual paths instead of misconfiguring IBus.
    for path in (str(config), str(data)):
        if any(c in path for c in (':', '%', '\n', '\r', '\0')):
            raise ValueError('XDG directory contains a character unsupported by this installer.')
    quoted = paths.replace('\\', '\\\\').replace('"', '\\"')
    files = {
        engine: (Path(__file__).parent / 'ibus/engine.py').read_bytes(),
        components / 'qwerty-fr.xml': component_xml(engine),
        dropin: f'[Service]\nEnvironment="IBUS_COMPONENT_PATH={quoted}"\n'.encode(),
    }
    return files, paths, dropin


def install(config, data):
    if not (config / 'xkb/symbols' / LAYOUT).is_file():
        raise ValueError('Install the XKB layout first with python3 install-user.py.')
    if not Path(SYSTEM_COMPONENTS).is_dir():
        raise ValueError('System IBus components are missing. Install IBus first.')
    files, paths, dropin = planned_files(config, data)
    inherited = existing_service_settings(config, dropin, data)
    for value in [os.environ.get('IBUS_COMPONENT_PATH', ''), *inherited]:
        if value not in ('', SYSTEM_COMPONENTS, paths):
            raise ValueError('Existing IBUS_COMPONENT_PATH is customized; not changing it.')
    # Preflight before writing anything. An identical install is allowed but
    # an existing different file is left untouched, including a symlink.
    for path, content in files.items():
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.read_bytes() != content)):
            raise FileExistsError(f'Existing file differs: {path}; not overwriting it.')
    created = []
    try:
        for path, content in files.items():
            if path.exists():
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                created.append(path)
                f.write(content)
    except OSError:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise
    return paths


def main():
    config = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
    data = Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share')
    try:
        subprocess.run([PYTHON, '-c', "import gi; gi.require_version('IBus','1.0'); from gi.repository import IBus"],
                       check=True, capture_output=True)
        paths = install(config, data)
        # A registry cache built with only the stock component directory can
        # hide a newly registered local engine; refresh the derived user cache.
        subprocess.run(['ibus', 'write-cache'], check=True,
                       env={**os.environ, 'IBUS_COMPONENT_PATH': paths})
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f'IBus installation stopped: {error}', file=sys.stderr)
        return 1
    print('QWERTY-FR IBus integration installed. Log out and back in to GNOME.')
    print('Select QWERTY-FR in Keyboard settings if you have not done so. The active input source was not changed.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
