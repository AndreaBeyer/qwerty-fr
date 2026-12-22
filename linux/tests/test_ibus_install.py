"""IBus installation safety tests (no running user session required)."""
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

SPEC = importlib.util.spec_from_file_location('install_ibus', Path(__file__).resolve().parents[1] / 'install-ibus.py')
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class IBusInstallerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.config = Path(self.temp.name) / 'config'
        self.data = Path(self.temp.name) / 'data with spaces'
        symbols = self.config / 'xkb/symbols/qwertyfr_custom'
        symbols.parent.mkdir(parents=True)
        symbols.write_text('fixture')
        # Avoid inspecting the tester's running session; conflict cases below
        # supply their own unit files or explicit environment.
        proc = patch.object(MODULE.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '', ''))
        proc.start()
        self.addCleanup(proc.stop)
        env = patch.dict(os.environ, {'IBUS_COMPONENT_PATH': ''})
        env.start()
        self.addCleanup(env.stop)

    def test_install_idempotence_and_neutral_engine(self):
        paths = MODULE.install(self.config, self.data)
        files, expected, dropin = MODULE.planned_files(self.config, self.data)
        self.assertEqual(paths, expected)
        self.assertIn(MODULE.SYSTEM_COMPONENTS, paths)
        self.assertEqual(MODULE.install(self.config, self.data), paths)
        for path, content in files.items():
            self.assertEqual(path.read_bytes(), content)
        registry = self.data / 'qwertyfr-custom/ibus/components/qwerty-fr.xml'
        xml = ET.parse(registry)
        self.assertEqual(xml.findtext('engines/engine/name'), MODULE.ENGINE)
        self.assertEqual(xml.findtext('engines/engine/layout'), MODULE.LAYOUT)
        self.assertIn("'", xml.findtext('exec')) # shell-quoted path containing spaces

    def test_never_overwrite_existing_file(self):
        files, _, dropin = MODULE.planned_files(self.config, self.data)
        dropin.parent.mkdir(parents=True)
        dropin.write_text('existing unrelated contents')
        with self.assertRaises(FileExistsError):
            MODULE.install(self.config, self.data)
        self.assertEqual(dropin.read_text(), 'existing unrelated contents')
        for path in files.keys() - {dropin}:
            self.assertFalse(path.exists())

    def test_preserve_other_component_paths(self):
        files, _, dropin = MODULE.planned_files(self.config, self.data)
        other = dropin.with_name('80-other.conf')
        other.parent.mkdir(parents=True)
        original = '[Service]\nEnvironment="IBUS_COMPONENT_PATH=/custom"\n'
        other.write_text(original)
        with self.assertRaises(ValueError):
            MODULE.install(self.config, self.data)
        self.assertEqual(other.read_text(), original)
        for path in files:
            self.assertFalse(path.exists())

    def test_conflicting_environment(self):
        files, _, _ = MODULE.planned_files(self.config, self.data)
        with patch.dict(os.environ, {'IBUS_COMPONENT_PATH': '/custom'}):
            with self.assertRaises(ValueError):
                MODULE.install(self.config, self.data)
        for path in files:
            self.assertFalse(path.exists())


if __name__ == '__main__':
    unittest.main()
