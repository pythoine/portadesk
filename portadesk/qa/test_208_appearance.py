"""Theme data and wiring checks without requiring Qt."""
import ast
import json
import tempfile
import unittest
from pathlib import Path
from portadesk.services.desk_appearance import COLOURS, ACCENT, PRIMARY, normalise_theme, shell_stylesheet, control_stylesheet
from portadesk.services.config_service import ConfigService

ROOT = Path(__file__).resolve().parents[2]
APP = (ROOT/'portadesk/app.py').read_text()


def method(name):
    return ast.get_source_segment(APP, next(n for n in ast.walk(ast.parse(APP)) if isinstance(n, ast.FunctionDef) and n.name == name))


class AppearanceTests(unittest.TestCase):
    def test_exact_reference_colours(self):
        self.assertEqual(tuple(COLOURS['light']), ('#EEE9F0','#F4EDF5','#FFFFFF','#FAF7FA','#382442','#786A80','#DCD2DF','#E8D9ED'))
        self.assertEqual(tuple(COLOURS['dark']), ('#211D29','#1D1924','#302937','#2B2533','#F5EEF8','#C0B4C8','#49404F','#4A2857'))
        self.assertEqual((ACCENT, PRIMARY), ('#E72586','#C91877'))
        self.assertEqual(set(COLOURS), {'light','dark'})

    def test_persistence_and_invalid_values(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'workspace.json'
            config = ConfigService(p)
            self.assertEqual(config.get('application_theme'), 'light')
            config.set('application_theme', 'dark', save=True)
            self.assertEqual(ConfigService(p).get('application_theme'), 'dark')
            for bad in ('retro','breeze','system',None,[],{}):
                p.write_text(json.dumps({'application_theme':bad, 'retro_theme':True,'appimage_theme':'dark','dashboard_layout':'summary'}))
                config = ConfigService(p)
                self.assertEqual(config.get('application_theme'), 'light')
                self.assertEqual(config.get('dashboard_layout'), 'summary')
                self.assertIsNone(config.get('retro_theme'))
                self.assertIsNone(config.get('appimage_theme'))
                self.assertEqual(json.loads(p.read_text())['application_theme'], 'light')
                self.assertEqual(normalise_theme(bad), 'light')

    def test_scope_and_selectors(self):
        for theme in COLOURS:
            css = shell_stylesheet(theme)
            for selector in ('#deskDashboard','#deskSidebar','#deskFileHeader','#deskWorkspaceTree','#contentsTree','#portaDeskShellRibbon','#deskDocumentTabs','#deskPrimaryButton'):
                self.assertIn(selector, css)
            self.assertNotIn('#pdfView', css)
            self.assertNotIn('url(', css)
            self.assertNotIn('pdfCard', css)
        self.assertNotEqual(shell_stylesheet('light'), shell_stylesheet('dark'))

    def test_menu_and_startup_live_window_sync(self):
        menu=method('_setup_commands')
        self.assertIn("settings.addMenu('App Theme')", menu)
        self.assertIn("for mode in ('light','dark')", menu)
        self.assertIn('self.theme_group.setExclusive(True)', menu)
        startup=method('run')
        self.assertLess(startup.index('apply_application_palette('), startup.index('FirstRunWizard('))
        switch=method('_set_application_theme')
        self.assertIn("self.config.set('application_theme', selected, save=True)",switch)
        self.assertIn('pdf.OPEN_WINDOWS',switch)
        self.assertIn('window._apply_desk_appearance(selected)',switch)
        self.assertIn('self.setStyleSheet(shell_stylesheet(selected))',method('_apply_desk_appearance'))

    def test_flat_controls_are_not_palette_only(self):
        for name in COLOURS:
            css=control_stylesheet(name)
            for selector in ('QPushButton, QToolButton', 'QLineEdit, QSpinBox', 'QMenu::item', 'QHeaderView::section', 'QScrollBar::handle', 'QDialog'):
                self.assertIn(selector,css)
            self.assertNotIn('qlineargradient',css)
            self.assertNotIn('url(',css)
            self.assertNotIn('#pdfView',css)
        self.assertNotIn('app.setStyle(',method('run'))
        appearance=(ROOT/'portadesk/services/desk_appearance.py').read_text()
        self.assertIn('application.setStyleSheet(control_stylesheet(selected))',appearance)

    def test_original_ribbon_geometry_and_scrollable_inventory(self):
        source=(ROOT/'portadesk/widgets/shell_ribbon.py').read_text()
        for token in ('row.setContentsMargins(9, 5, 9, 5)', 'row.setSpacing(7)', 'button.setDefaultAction(action)', 'QScrollArea(self.tabs)', 'ScrollBarAsNeeded'):
            self.assertIn(token,source)
        self.assertNotIn('QToolBar',source)
        build=method('_build_desk')
        self.assertIn('self.splitter.addWidget(self.content_panel)',build)
        self.assertIn('self.main_layout.addWidget(self.shell_ribbon)',build)  # 2.1.0 full-width Ribbon
        self.assertIn('content_layout.addWidget(self.stack,1)',build)
        self.assertIn('self.splitter.indexOf(self.content_panel)',method('_set_sidebar_position'))

    def test_dashboard_geometry_and_card_free_table(self):
        source=(ROOT/'portadesk/widgets/workspace/workspace_panel.py').read_text()
        for token in ('self.root.setContentsMargins(26, 24, 26, 24)', 'self.root.setSpacing(14)', 'deskEyebrow', 'class DocumentTableModel(QAbstractTableModel)', 'class DocumentTable(QTableView)', 'self.recent_list.setVisible(count > 0)'):
            self.assertIn(token,source)
        nav=(ROOT/'portadesk/widgets/workspace/navigation.py').read_text()
        self.assertNotIn('SP_DirIcon',nav)
        self.assertIn('layout.setContentsMargins(9, 10, 9, 9)',nav)

if __name__ == '__main__': unittest.main()
