"""Source contracts for the simplified Ribbon and full-width placement."""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = (ROOT / 'portadesk/app.py').read_text()
RIBBON = (ROOT / 'portadesk/widgets/shell_ribbon.py').read_text()


def method(source, name):
    return next(node for node in ast.walk(ast.parse(source))
                if isinstance(node, ast.FunctionDef) and node.name == name)


class RibbonContract(unittest.TestCase):
    def setUp(self):
        node = method(RIBBON, '_build_pages')
        self.pages = ast.literal_eval(next(n.value for n in node.body if isinstance(n, ast.Assign)
                                           and any(isinstance(t, ast.Name) and t.id == 'pages' for t in n.targets)))
        self.actions = [a for groups in self.pages.values() for group in groups for a in group]

    def test_task_tabs_and_no_duplicate_buttons(self):
        self.assertEqual(list(self.pages), ['Library', 'Read', 'View'])
        self.assertEqual(len(self.actions), len(set(self.actions)))
        self.assertEqual(self.pages['Library'][0], ['dashboard', 'workspace', 'refresh'])
        self.assertIn('self.tabs.setCurrentIndex(0)', RIBBON)

    def test_removed_ribbon_buttons(self):
        for action in ('duplicate', 'rename', 'delete', 'external', 'folder', 'properties', 'print', 'exit', 'new_window', 'docs', 'tour', 'shortcuts', 'github', 'issues', 'about'):
            self.assertNotIn(action, self.actions)

    def test_reader_and_view_groups(self):
        read = [a for g in self.pages['Read'] for a in g]
        self.assertEqual(read, ['previous_page', 'next_page', 'goto', 'pdf_back', 'pdf_forward', 'contents', 'zoom_in', 'zoom_out', 'actual_size', 'fit_width', 'fit_page'])
        self.assertEqual(self.pages['View'][-1], ['tabs', 'context_tab', 'close', 'previous_context', 'next_context'])

    def test_all_ribbon_actions_are_owned_by_main_window(self):
        setup = method(APP, '_setup_commands')
        keys = set()
        for node in ast.walk(setup):
            if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store) and isinstance(node.value, ast.Name) and node.value.id == 'actions' and isinstance(node.slice, ast.Constant):
                keys.add(node.slice.value)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == 'actions' and node.func.attr == 'update':
                keys.update(k.value for k in node.args[0].keys)
        self.assertFalse(set(self.actions) - keys)

    def test_full_width_ribbon_above_splitter(self):
        build = ast.get_source_segment(APP, method(APP, '_build_desk'))
        self.assertEqual(build.count('self.main_layout.addWidget(self.shell_ribbon)'), 1)
        self.assertNotIn('content_layout.addWidget(self.shell_ribbon)', build)
        self.assertLess(build.index('self.main_layout.addWidget(self.shell_ribbon)'), build.index('self.main_layout.addWidget(self.splitter,1)'))
        self.assertIn('self.splitter.addWidget(self.side_panel); self.splitter.addWidget(self.content_panel)', build)
        self.assertIn('content_layout.addWidget(self.document_tabs)', build)
        self.assertIn('self.side_panel.setMinimumWidth(self.SIDEBAR_MIN_WIDTH)', build)

    def test_tour_describes_both_surfaces(self):
        tour = (ROOT / 'portadesk/widgets/window_parts/help_actions.py').read_text()
        self.assertIn('The Ribbon contains <b>Library, Read and View</b>', tour)
        self.assertIn('The AppMenu retains <b>File, Navigate, View, Settings and Help</b>', tour)

    def test_appmenu_retains_file_commands(self):
        setup = ast.get_source_segment(APP, method(APP, '_setup_commands'))
        for token in ('file.addAction(self.more_actions_menu.menuAction())', 'file.addAction(self.print_action)', 'file.addAction(self.exit_action)', 'self.workspace_menu.addAction(self.new_window_action)', 'bar.addMenu(self.help_menu)', "bar.addMenu('&Settings')"):
            self.assertIn(token, setup)


if __name__ == '__main__':
    unittest.main()
