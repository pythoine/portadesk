import ast
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from portadesk.widgets.workspace.inventory import select_modules, summarise, format_size, normalise_layout, has_table
from portadesk.services.module_scanner import ModuleScanner
ROOT=Path(__file__).resolve().parents[2]
class CardFreeTests(unittest.TestCase):
    def test_scope_and_summary(self):
        root=Path('/workspace'); folder=root/'folder'
        data=[SimpleNamespace(path=folder/'a.pdf', external=False,size=20),SimpleNamespace(path=folder/'nested'/'b.pdf',external=False,size=30),SimpleNamespace(path=root/'c.pdf',external=False,size=40),SimpleNamespace(path=Path('/external.pdf'),external=True,size=100)]
        self.assertEqual(summarise(select_modules(data)), (3,90))
        self.assertEqual(summarise(select_modules(data,folder)), (2,50))
        self.assertEqual(summarise(select_modules(data,folder,False)), (1,20))
        self.assertEqual(format_size(1024),'1.0 KiB')
    def test_5000_metadata_records(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for i in range(5000): (root/f'{i:05d}.pdf').write_bytes(b'%PDF-test')
            snapshot=ModuleScanner(root).scan_snapshot()
            self.assertEqual(summarise(select_modules(snapshot.modules)),(5000,45000))
    def test_no_card_runtime(self):
        package=ROOT/'portadesk'
        self.assertFalse((package/'widgets/workspace/dashboard_card.py').exists())
        for path in package.rglob('*.py'):
            if "qa" in path.relative_to(package).parts: continue
            self.assertNotIn('DashboardCard',path.read_text(),str(path))
        panel=(package/'widgets/workspace/workspace_panel.py').read_text()
        self.assertNotIn('setIndexWidget',panel)
        self.assertNotIn('QTableWidget',panel)
        self.assertIn('class DocumentTableModel(QAbstractTableModel)',panel)
        self.assertIn('class DocumentTable(QTableView)',panel)
        self.assertIn('self._recent[:10]',panel)
        self.assertIn('if show_table and self.table is None: self._build_table()',panel)
        self.assertIn('self.model.replace([])',panel)
    def test_layout_policy(self):
        for mode in ('summary','table','combined'):
            self.assertEqual(normalise_layout(mode),mode)
        self.assertEqual(normalise_layout('combined',folder=True),'table')
        self.assertEqual(normalise_layout(None),'combined')
        self.assertEqual(normalise_layout([],folder=True),'table')
        self.assertFalse(has_table('summary'))
        self.assertTrue(has_table('table'))
        self.assertTrue(has_table('combined'))
    def test_layout_preferences(self):
        from portadesk.services.config_service import ConfigService
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'settings.json'
            c=ConfigService(path)
            self.assertEqual(c.get('dashboard_layout'),'combined')
            self.assertIsNone(c.get('folder_dashboard_layout'))
            c.update({'dashboard_layout':'table','folder_dashboard_layout':'summary'},save=True)
            c=ConfigService(path)
            self.assertEqual(c.get('dashboard_layout'),'table')
            self.assertIsNone(c.get('folder_dashboard_layout'))
            self.assertEqual(normalise_layout('summary',folder=True),'table')
    def test_binary_insertion_and_title_call(self):
        nav=(ROOT/'portadesk/widgets/workspace/navigation.py').read_text()
        self.assertIn('while lo < hi:',nav)
        tabs=(ROOT/'portadesk/widgets/window_parts/document_tabs.py').read_text()
        self.assertNotIn('self._update_window_title()',tabs)
        self.assertIn('self.update_title()',tabs)
if __name__=='__main__':unittest.main()
