"""Targeted combo and document-tab appearance regressions."""
from pathlib import Path
import ast
import os
import unittest
from portadesk.services.desk_appearance import COLOURS, control_stylesheet, shell_stylesheet

ROOT = Path(__file__).resolve().parents[2]


class NativeControlContract(unittest.TestCase):
    def test_combo_frame_and_arrow_are_not_styled(self):
        for theme in COLOURS:
            css = control_stylesheet(theme) + shell_stylesheet(theme)
            selectors = [line.split('{', 1)[0].strip() for line in css.splitlines() if '{' in line]
            self.assertEqual([s for s in selectors if 'QComboBox' in s], ['QComboBox > QLineEdit'])
            self.assertNotIn('::down-arrow', css)
            self.assertNotIn('::drop-down', css)
            self.assertIn('QLineEdit, QSpinBox, QDoubleSpinBox', css)

    def test_native_close_controls_and_existing_lifecycle(self):
        source = (ROOT/'portadesk/widgets/document_tab_bar.py').read_text()
        ast.parse(source)
        self.assertIn('self.tabButton(index, side)', source)
        self.assertIn('(rect.height() - button.height()) // 2', source)
        self.assertIn('button.move(x, y)', source)
        app = (ROOT/'portadesk/app.py').read_text()
        self.assertIn('self.document_tabs=DocumentTabBar(self)', app)
        self.assertIn('self.document_tabs.setTabsClosable(True)', app)
        self.assertIn('self.document_tabs.tabCloseRequested.connect(self._close_document_tab)', app)
        tabs = (ROOT/'portadesk/widgets/window_parts/document_tabs.py').read_text()
        self.assertIn('setTabButton(index, QTabBar.ButtonPosition.RightSide, None)', tabs)


class NativeQtGeometry(unittest.TestCase):
    def test_close_alignment_in_both_themes(self):
        try:
            from PyQt6.QtWidgets import QApplication, QTabBar
        except ImportError:
            self.skipTest('PyQt6 unavailable')
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from portadesk.widgets.document_tab_bar import DocumentTabBar
        from portadesk.services.desk_appearance import apply_application_palette
        app = QApplication.instance() or QApplication([])
        bar = DocumentTabBar()
        bar.setObjectName('deskDocumentTabs')
        bar.setTabsClosable(True)
        bar.setExpanding(False)
        bar.resize(600, 40)
        bar.addTab('Long document name.pdf')
        bar.addTab('Second.pdf')
        bar.show()
        for theme in COLOURS:
            apply_application_palette(app, theme)
            bar.setStyleSheet(shell_stylesheet(theme))
            for selected in (0, 1):
                bar.setCurrentIndex(selected)
                for _ in range(4):
                    app.processEvents()
                for index in range(bar.count()):
                    rect = bar.tabRect(index)
                    buttons = [bar.tabButton(index, side) for side in (QTabBar.ButtonPosition.LeftSide, QTabBar.ButtonPosition.RightSide)]
                    buttons = [b for b in buttons if b is not None]
                    self.assertEqual(len(buttons), 1)
                    self.assertLessEqual(abs(2*(buttons[0].y()-rect.y()) + buttons[0].height()-rect.height()), 1)
        bar.close()

    def test_about_portapad_link(self):
        try:
            from PyQt6.QtWidgets import QApplication, QLabel
        except ImportError:
            self.skipTest('PyQt6 unavailable')
        from types import SimpleNamespace
        from PyQt6.QtCore import Qt
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from portadesk.widgets.dialogs.about_dialog import AboutDialog
        app = QApplication.instance() or QApplication([])
        opened=[]
        dialog=AboutDialog(ROOT/'portadesk/assets/icons/portadesk.png', ROOT,
                           desktop_launcher=SimpleNamespace(open_url=opened.append))
        try:
            url='https://github.com/pythoine/portapad'
            labels=[label for label in dialog.findChildren(QLabel) if f"href='{url}'" in label.text()]
            self.assertEqual(len(labels),1)
            label=labels[0]
            self.assertEqual(label.textFormat(), Qt.TextFormat.RichText)
            self.assertTrue(label.textInteractionFlags() & Qt.TextInteractionFlag.LinksAccessibleByMouse)
            self.assertFalse(label.openExternalLinks())
            label.linkActivated.emit(url)
            self.assertEqual(opened,[url])
        finally:
            dialog.close()
            app.processEvents()
