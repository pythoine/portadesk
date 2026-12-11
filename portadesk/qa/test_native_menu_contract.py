"""Source-level checks; these do not replace Qt event-loop tests."""
import ast
import json
import tempfile
import unittest
from pathlib import Path
from portadesk.services.config_service import ConfigService

ROOT=Path(__file__).resolve().parents[2]
PACKAGE=ROOT/'portadesk'
class NativeMenuContract(unittest.TestCase):
    def test_no_bundled_theme_or_command_icon_assets(self):
        self.assertFalse((PACKAGE/'reader/appearance.py').exists())
        self.assertFalse((PACKAGE/'reader/assets/themes').exists())
        self.assertFalse(list((PACKAGE/'assets').glob('toolbar-icons*')))
        self.assertTrue((PACKAGE/'assets/icons/portadesk.png').is_file())
        for path in PACKAGE.rglob('*.py'):
            if "qa" in path.relative_to(PACKAGE).parts: continue
            source=path.read_text()
            self.assertNotIn('from .appearance import',source,str(path))
            self.assertNotIn('toolbar-icons',source,str(path))
            self.assertNotIn('QIcon.fromTheme',source,str(path))
    def test_theme_preferences_retired(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'config.json'
            path.write_text(json.dumps({'portadesk_theme':'dark','app_theme':'dark','app_icon_family':'classic','sidebar_position':'right'}))
            config=ConfigService(path)
            self.assertEqual(config.get('sidebar_position'),'right')
            for key in ('portadesk_theme','app_theme','app_icon_family'):
                self.assertIsNone(config.get(key))
                self.assertNotIn(key,json.loads(path.read_text()))
    def test_desk_group_order(self):
        tree=ast.parse((PACKAGE/'app.py').read_text())
        node=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_setup_commands')
        text=ast.get_source_segment((PACKAGE/'app.py').read_text(),node)
        order=["'Libraries'","'Refresh Library'","'New Folder'","'Import PDF…'","'Dashboard'","'Previous File'","'Next File'"]
        self.assertEqual(sorted(order,key=text.index),order)
        order=["'Focused Mode'","'App Dashboard'","'App Sidebar'","'App Launch Screen'","'App File Launch'"]
        self.assertEqual(sorted(order,key=text.index),order)
        self.assertIn('setNativeMenuBar(True)',text)
        self.assertIn('App Theme',text)
        self.assertNotIn('App Icons',text)
    def test_text_only_ribbon(self):
        text=(PACKAGE/'widgets/shell_ribbon.py').read_text()
        self.assertIn('ToolButtonTextOnly',text)
        self.assertNotIn('ToolButtonIconOnly',text)
        self.assertNotIn('orchid',text)
        self.assertNotIn('atelier',text)
if __name__=='__main__':unittest.main()
