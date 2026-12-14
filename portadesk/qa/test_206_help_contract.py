"""Documentation behavior and source-level Help/menu checks; no Qt required."""
import ast
from pathlib import Path
import tempfile
import unittest
from portadesk.services.documentation import resolve_readme, stage_readme
ROOT=Path(__file__).resolve().parents[2]
APP=(ROOT/'portadesk/app.py').read_text()
HELP=(ROOT/'portadesk/widgets/window_parts/help_actions.py').read_text()

def method(source,name):
    return ast.get_source_segment(source,next(n for n in ast.walk(ast.parse(source)) if isinstance(n,ast.FunctionDef) and n.name==name))

class HelpContract(unittest.TestCase):
    def test_single_root_readme(self):
        root=ROOT/'README.md'; package=ROOT/'portadesk'
        self.assertEqual(resolve_readme(package),root)
        self.assertEqual(list(ROOT.rglob('README.md')), [root])
    def test_root_only_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); package=root/'portadesk'; (package/'docs').mkdir(parents=True)
            with self.assertRaises(FileNotFoundError):resolve_readme(package)
            obsolete=package/'docs/README.md';obsolete.write_text('# Obsolete')
            with self.assertRaises(FileNotFoundError):resolve_readme(package)
            public=root/'README.md';public.write_text('# Public README')
            self.assertEqual(resolve_readme(package),public)
            public.write_text('# Updated public README')
            self.assertEqual(resolve_readme(package).read_text(),'# Updated public README')
    def test_source_f1_opens_root_directly(self):
        from types import SimpleNamespace
        opened=[]
        def fail(*args):
            self.fail('Source F1 must not stage documentation or show a warning')
        ns={'resolve_readme':resolve_readme,'stage_readme':fail,'sys':SimpleNamespace(platform='linux'), 'QMessageBox':SimpleNamespace(warning=fail)}
        exec(method(HELP,'open_documentation'),ns)
        fake=SimpleNamespace(runtime=SimpleNamespace(package_root=ROOT/'portadesk',running_as_appimage=False,running_frozen=False),desktop_launcher=SimpleNamespace(open_path=lambda p:opened.append(p) or True))
        self.assertTrue(ns['open_documentation'](fake))
        self.assertEqual(opened,[ROOT/'README.md'])
    def test_staged_copy_survives_source_removal(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); source=root/'README.md';source.write_bytes(b'# PortaDesk\r\n')
            target=stage_readme(source,root/'cache');self.assertEqual(target.read_bytes(),source.read_bytes())
            self.assertEqual(stage_readme(source,root/'cache'),target)
            source.unlink();self.assertEqual(target.read_bytes(),b'# PortaDesk\r\n')
    def test_help_order_and_routes(self):
        setup=method(APP,'_setup_commands'); setup=setup[setup.index('bar.addMenu(self.help_menu)'):]
        order=['self.documentation_action',"'Quick Tour…'",'self.keyboard_shortcuts_action',"'GitHub Repository'","'Raise an Issue'","'About PortaDesk'"]
        self.assertEqual(sorted(order,key=setup.index),order)
        self.assertIn("'Shift+F1'",setup); self.assertNotIn('setEnabled(False)',setup); self.assertIn('GITHUB_URL',setup); self.assertIn('ISSUES_URL',setup)
        doc=method(HELP,'open_documentation'); self.assertIn('resolve_readme(',doc); self.assertIn('self.desktop_launcher.open_path(readme)',doc);self.assertNotIn('super().open_documentation',doc)
    def test_tour_lifecycle_and_menu_grouping(self):
        tour=method(HELP,'_show_quick_tour');self.assertIn('QWizard(self)',tour);self.assertIn('quick_tour_seen',tour);self.assertIn('wizard.finished.connect',tour)
        self.assertIn('QTimer.singleShot(0, window._show_quick_tour)',method(APP,'run'))
        self.assertIn('self.quick_tour_dialog.close()',method(APP,'closeEvent'))
        setup=method(APP,'_setup_commands'); file,nav,view,settings=setup.split('        nav = self.navigation_menu')[0],setup.split('        nav = self.navigation_menu')[1].split('        view = self.view_menu')[0],setup.split('        view = self.view_menu')[1].split('        settings = bar.addMenu')[0],setup.split('        settings = bar.addMenu')[1]
        self.assertIn("'Refresh Library'",file);self.assertIn("'Dashboard'",nav);self.assertIn('self.goto_page_action',nav);self.assertIn("'Focused Mode'",view);self.assertNotIn("'Focused Mode'",settings)

    def test_reader_resources_are_not_duplicated(self):
        from portadesk.services.resources import icon_path
        reader=ROOT/'portadesk/reader'
        for name in ('assets','docs','LICENSE'):
            self.assertFalse((reader/name).exists(), name)
        self.assertTrue((ROOT/'LICENSE').is_file())
        self.assertEqual(icon_path('portadesk.png'), ROOT/'portadesk/assets/icons/portadesk.png')
        source=(reader/'portapad.py').read_text()
        for legacy in ('resource_path(', 'Portapad-Documentation.pdf', 'portapad.png', 'portapad.svg', 'portapad.ico'):
            self.assertNotIn(legacy, source)
        self.assertIn('icon_path("portadesk.png")', source)
        self.assertIn('HelpActionsMixin.open_documentation(self)', method(source,'open_documentation'))
        self.assertIn('AboutDialog(self.runtime.icon_path', method(source,'show_about_dialog'))

    def test_portapad_about_link_uses_existing_launcher(self):
        from types import SimpleNamespace
        source=(ROOT/'portadesk/widgets/dialogs/about_dialog.py').read_text()
        url='https://github.com/pythoine/portapad'
        self.assertIn(f"<a href='{url}'>PortaPad</a>", source)
        for token in ('description.setTextFormat(Qt.TextFormat.RichText)',
                      'description.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)',
                      'description.setOpenExternalLinks(False)',
                      'description.linkActivated.connect(self._open_link)'):
            self.assertIn(token, source)
        namespace={}
        exec(method(source,'_open_link'),namespace)
        opened=[]
        fake=SimpleNamespace(desktop_launcher=SimpleNamespace(open_url=opened.append))
        namespace['_open_link'](fake,url)
        self.assertEqual(opened,[url])
