"""Metadata sorting, identity and sidebar source contracts."""
import ast
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from portadesk.widgets.workspace.inventory import HEADER_SORT_MODES, header_sort_mode, normalise_sort, sort_documents
from portadesk.app_constants import GITHUB_URL, ISSUES_URL, APP_VERSION
ROOT=Path(__file__).resolve().parents[2]
class SortTests(unittest.TestCase):
    def setUp(self):
        self.rows=[SimpleNamespace(filename=n,folder=f,size=s,modified=m,created=c,path=Path(f)/n) for n,f,s,m,c in [('Z.pdf','a',1024,1,4),('b.pdf','Z',99,10,3),('A.pdf','b',9,2,2)]]
    def test_all_sort_directions(self):
        for modes,expected in zip(HEADER_SORT_MODES, [[2,1,0],[0,2,1],[2,1,0],[0,2,1]]):
            self.assertEqual(sort_documents(self.rows,modes[0]),[self.rows[i] for i in expected]); self.assertEqual(sort_documents(self.rows,modes[1]),[self.rows[i] for i in expected[::-1]])
    def test_click_toggle_and_switch(self):
        for col,(asc,desc) in enumerate(HEADER_SORT_MODES):
            self.assertEqual(header_sort_mode(col,asc),desc); self.assertEqual(header_sort_mode(col,desc),asc); self.assertEqual(header_sort_mode(col,'created'),asc)
    def test_invalid_and_creation_sort(self):
        for bad in (None,[],{},'unknown'): self.assertEqual(normalise_sort(bad),'modified')
        self.assertEqual(sort_documents(self.rows,'created'),self.rows)
    def test_stable_ties(self):
        for r in self.rows: r.size=1
        self.assertEqual(sort_documents(self.rows,'size_asc'),sort_documents(reversed(self.rows),'size_desc'))
    def test_header_wiring(self):
        src=(ROOT/'portadesk/widgets/workspace/workspace_panel.py').read_text()
        for token in ('header.setSectionsClickable(True)','header.sectionClicked.connect(self._header_clicked)','header.setSortIndicator(column, direction)','header.setSortIndicatorShown(True)','self._apply_user_sort(self.sort_combo.currentData())','rows = sort_documents('): self.assertIn(token,src)
        self.assertIn('class FolderDashboard(PresentationPanel)',(ROOT/'portadesk/widgets/workspace/folder_dashboard.py').read_text())
    def test_identity(self):
        data=json.loads((ROOT/'suite-pythoine-component.json').read_text()); self.assertEqual(data['repository'],GITHUB_URL); self.assertEqual(data['version'],APP_VERSION); self.assertEqual(ISSUES_URL,GITHUB_URL+'/issues')
        self.assertTrue((ROOT/data['icon']).is_file()); self.assertIn(GITHUB_URL,(ROOT/'README.md').read_text())
        src=(ROOT/'portadesk/app.py').read_text(); self.assertIn('app.setWindowIcon(QIcon(str(runtime.icon_path)))',src); self.assertIn('self.setWindowIcon(QIcon(str(self.runtime.icon_path)))',src)
    def test_sidebar_floor(self):
        src=(ROOT/'portadesk/app.py').read_text()
        for token in ('SIDEBAR_MIN_WIDTH = 240','self.side_panel.setMinimumWidth(self.SIDEBAR_MIN_WIDTH)','self.splitter.setChildrenCollapsible(False)','minimum=self.SIDEBAR_MIN_WIDTH','max(self.SIDEBAR_MIN_WIDTH,min(width,available-self.CONTENT_MIN_WIDTH))','self.side_panel.setVisible(nav or contents)'): self.assertIn(token,src)
