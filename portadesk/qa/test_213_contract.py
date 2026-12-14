"""Tab command and public documentation corrective contracts."""
import ast
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
APP=(ROOT/'portadesk/app.py').read_text()
READER=(ROOT/'portadesk/reader/portapad.py').read_text()
README=(ROOT/'README.md').read_text()
SETUP=ast.get_source_segment(APP,next(n for n in ast.walk(ast.parse(APP)) if isinstance(n,ast.FunctionDef) and n.name=='_setup_commands'))

class TabDocumentationContract(unittest.TestCase):
    def test_navigate_tab_group(self):
        file,nav=SETUP.split('        nav = self.navigation_menu',1)
        nav=nav.split('        view = self.view_menu',1)[0]
        self.assertNotIn('file.addAction(self.close_document_action)',file)
        order=["'Open Tab','Ctrl+T'",'nav.addAction(self.close_document_action)',"'Previous Tab','Ctrl+Shift+Tab'","'Next Tab','Ctrl+Tab'"]
        self.assertEqual(sorted(order,key=nav.index),order)
        self.assertEqual(nav.count('nav.addAction(self.close_document_action)'),1)
        self.assertIn("self.close_document_action.setText('Close Tab')",file)
        self.assertIn("self.close_document_action.setShortcut(QKeySequence('Ctrl+W'))",file)

    def test_shared_actions_and_tour(self):
        self.assertIn("'close':self.close_document_action",SETUP)
        self.assertIn('button.setDefaultAction(action)',(ROOT/'portadesk/widgets/shell_ribbon.py').read_text())
        self.assertIn("result.append((a.text().replace('&',''),a))",APP)
        tour=(ROOT/'portadesk/widgets/window_parts/help_actions.py').read_text()
        self.assertIn('opens a tab',tour)
        self.assertIn('cycle tabs',tour)
        for old in ('Close Context','Open Context Tab','Previous Context','Next Context'):
            self.assertNotIn(old,APP)

    def test_shortcut_documentation(self):
        section=README.split('## Useful keyboard shortcuts\n',1)[1].split('## Running from source',1)[0]
        rows=dict(re.findall(r'^\| `([^`]+)` \| ([^|]+?) \|$',section,re.M))
        self.assertEqual(rows, {'Ctrl+O': 'Open / Manage Libraries', 'Ctrl+Alt+Shift+N': 'New Window', 'Ctrl+Shift+F5': 'Refresh Library', 'Ctrl+Shift+N': 'New Folder', 'Ctrl+Alt+Shift+I': 'Import PDF', 'Ctrl+Alt+Shift+O': 'Open External PDF', 'Ctrl+Shift+D': 'Duplicate File', 'F2': 'Rename', 'Ctrl+Shift+E': 'Open Externally', 'Ctrl+Shift+O': 'Open Containing Folder', 'F4': 'Properties', 'Ctrl+J': 'Join PDFs', 'Ctrl+P': 'Print', 'Ctrl+Q': 'Exit', 'Ctrl+Shift+W': 'Dashboard', 'Ctrl+Up': 'Previous File', 'Ctrl+Down': 'Next File', 'Alt+Up': 'Library Back', 'Alt+Down': 'Library Forward', 'Left': 'Previous Page (PDF view)', 'Right': 'Next Page (PDF view)', 'G': 'Go To Page (PDF view)', 'Alt+Left': 'PDF Back', 'Alt+Right': 'PDF Forward', 'Ctrl+T': 'Open Tab', 'Ctrl+W': 'Close Tab / Dashboard', 'Ctrl+Shift+Tab': 'Previous Tab', 'Ctrl+Tab': 'Next Tab', 'F11': 'Full Screen', 'F10': 'Focused Mode', 'Ctrl+Alt+Shift+S': 'Show / Hide Status', 'F9': 'Show / Hide Sidebar', 'C': 'Contents (PDF view)', 'Ctrl+Alt+Shift+F': 'File Header', 'Ctrl+=': 'Zoom In', 'Ctrl+-': 'Zoom Out', 'Ctrl+0': 'Actual Size', 'W': 'Fit Width (PDF view)', 'P': 'Fit Page (PDF view)', 'Shift+F9': 'Toggle Sidebar Position', 'F1': 'Documentation', 'Shift+F1': 'Quick Tour', 'Ctrl+Shift+/': 'Keyboard Shortcuts'})
        # Each documented sequence occurs in an actual current or inherited binding.
        for key in rows:
            self.assertTrue(repr(key) in APP or repr(key) in READER or '"'+key+'"' in APP or '"'+key+'"' in READER,key)
        self.assertIn('when the PDF view has focus',section)
        self.assertIn('When document tabs are disabled',section)
        self.assertFalse((ROOT/'portadesk/docs/README.md').exists())
        scope=README.split('## Scope\n',1)[1].split('## License',1)[0]
        self.assertIn('**Join PDFs**',scope)
        self.assertIn('without modifying the originals',scope)
        self.assertIn('[PortaPad](https://github.com/pythoine/portapad)',README)
