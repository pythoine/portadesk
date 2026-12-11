"""Static checks for the requested shell and lifecycle correction (no Qt runtime)."""
from pathlib import Path
import ast
import unittest
ROOT=Path(__file__).resolve().parents[2]/'portadesk'
APP=(ROOT/'app.py').read_text()
def method(name):
    return ast.get_source_segment(APP,next(n for n in ast.walk(ast.parse(APP)) if isinstance(n,ast.FunctionDef) and n.name==name))
class ShellCorrection(unittest.TestCase):
    def test_bottom_toolbar_and_shared_splitter(self):
        s=method('_build_desk'); self.assertLess(s.index('reader_layout.addWidget(self.reader_splitter,1)'),s.index('reader_layout.addWidget(self.toolbar)'))
        for expr in ('QSplitter(Qt.Orientation.Vertical','self.side_panel.addWidget(self.navigation)','self.side_panel.addWidget(self.contents_panel)','self.splitter.addWidget(self.side_panel)'):self.assertIn(expr,s)
    def test_file_header(self):
        self.assertIn('escape(m.display_name)',method('load_file'));self.assertIn('escape(str(path))',method('load_file'))
    def test_shortcuts_not_in_action_labels(self):
        source=(ROOT/'reader/portapad.py').read_text()
        for hint in ('\\tLeft Arrow','\\tRight Arrow','\\tC','\\tW','\\tP'):self.assertNotIn(hint,source)
        for key in ('C','W','P'):self.assertIn(f'("{key}",',source)
    def test_folder_table_only(self):
        self.assertNotIn('Folder Dashboard',method('_setup_commands'))
        self.assertIn('self.build_presentation("table")',(ROOT/'widgets/workspace/folder_dashboard.py').read_text())
    def test_shutdown_stages(self):
        s=method('closeEvent');self.assertLess(s.index('closing.start()'),s.index('self.watcher.stop('));self.assertIn('pump_events=QApplication.processEvents',s);self.assertIn('resume_after_cancelled_stop()',s);self.assertIn('super().closeEvent(event)',s)
    def test_startup_indicator(self):
        self.assertIn('self._scan_started()',method('_install_watcher'));self.assertIn('self.startup_indicator.start(',method('_scan_started'))
        for name in ('_scan_finished','_scan_failed'):self.assertIn('self.startup_indicator.stop()',method(name))
    def test_about_port(self):
        s=(ROOT/'widgets/dialogs/about_dialog.py').read_text();self.assertIn('Friendly. Fast. Focused.',s);self.assertIn('Configuration:',s);self.assertIn('>brunonlinespace</a>',s);self.assertIn('AboutDialog(',method('show_about_dialog'))
