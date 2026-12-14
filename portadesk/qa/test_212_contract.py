"""Canonical layout, version and documentation regressions."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest
from portadesk.app_constants import APP_NAME, APP_VERSION
from portadesk.services.documentation import resolve_readme, stage_readme
from verify_source import verify
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / 'portadesk'


class UniversalContract(unittest.TestCase):
    def test_canonical_layout(self):
        self.assertEqual({p.name for p in ROOT.iterdir() if p.is_file()}, {'main.py', 'README.md', 'LICENSE', 'suite-pythoine-component.json'})
        for name in ('requirements.txt', 'qa', 'docs', 'assets'):
            self.assertTrue((PACKAGE / name).exists())
        self.assertEqual(list(ROOT.rglob('SOURCE_MANIFEST.sha256')), [PACKAGE / 'SOURCE_MANIFEST.sha256'])
        self.assertFalse(list(ROOT.rglob('packaging')))
        self.assertEqual(list(ROOT.rglob('LICENSE')), [ROOT / 'LICENSE'])

    def test_version_isolated(self):
        with tempfile.TemporaryDirectory(prefix='PortaDesk test é ') as temp:
            home = Path(temp)
            env = dict(os.environ, HOME=temp, XDG_CONFIG_HOME=str(home/'config'), PYTHONDONTWRITEBYTECODE='1')
            env.pop('DISPLAY', None); env.pop('WAYLAND_DISPLAY', None)
            result = subprocess.run([sys.executable, '-S', str(ROOT/'main.py'), '--version'], cwd=home, env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, f'{APP_NAME} {APP_VERSION}\n')
            self.assertEqual(result.stderr, '')
            self.assertEqual(list(home.iterdir()), [])

    def test_identity_and_links(self):
        m = json.loads((ROOT/'suite-pythoine-component.json').read_text())
        self.assertEqual(m['portable_command'], ['main.py'])
        self.assertEqual((m['id'], m['desktop_id'], m['publisher_id'], m['appstream_id']), ('portadesk','portadesk','brunonlinespace','io.github.brunonlinespace.portadesk'))
        self.assertEqual(m['version'], APP_VERSION)
        self.assertEqual(m['extensions'], [])
        self.assertEqual(m['capabilities'], {'routing':False,'open':False,'create':False})
        self.assertEqual((ROOT/m['icon']).read_bytes()[:8], b'\x89PNG\r\n\x1a\n')
        public = (ROOT/'README.md').read_text()
        links = public.split('## Links\n',1)[1].split('\n\nCopyright',1)[0].strip().splitlines()
        self.assertEqual(links, ['- PortaDesk: <https://github.com/pythoine/portadesk>', '- Issues: <https://github.com/pythoine/portadesk/issues>', '- Suite Pythoine: <https://github.com/pythoine/suite>', '- Publisher: <https://github.com/brunonlinespace>'])

    def test_frozen_documentation_and_logo(self):
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)/'bundle'; pkg = stage/'portadesk'; pkg.mkdir(parents=True)
            public = stage/'README.md'; public.write_bytes((ROOT/'README.md').read_bytes())
            self.assertEqual(resolve_readme(pkg), public)
            icon = PACKAGE/'assets/icons/portadesk.png'
            cached = stage_readme(public, Path(temp)/'cache', icon)
            public.unlink()
            self.assertEqual(cached.read_bytes(), (ROOT/'README.md').read_bytes())
            self.assertEqual((cached.parent/'portadesk/assets/icons/portadesk.png').read_bytes(), icon.read_bytes())

    def test_manifest_and_tamper_detection(self):
        self.assertGreater(verify(ROOT), 0)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); (root/'portadesk').mkdir()
            sample = root/'main.py'; sample.write_bytes(b'original')
            manifest = root/'portadesk/SOURCE_MANIFEST.sha256'
            manifest.write_text(f'{sha256(sample.read_bytes()).hexdigest()}  main.py\n')
            self.assertEqual(verify(root), 1)
            sample.write_bytes(b'changed')
            with self.assertRaises(ValueError): verify(root)
