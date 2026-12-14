# SPDX-License-Identifier: GPL-3.0-or-later
from PyQt6.QtCore import pyqtSignal
from .workspace_panel import PresentationPanel

class DashboardWidget(PresentationPanel):
    external_files_dropped = pyqtSignal(object)
    manage_workspaces_requested = pyqtSignal()
    def __init__(self, repository, states, parent=None, *, mode=None):
        super().__init__(repository, parent)
        self.add_action('Import PDF…', self.create_file_requested.emit)
        self.add_action('New Folder', self.create_folder_requested.emit)
        self.add_action('Refresh Library', self.refresh_requested.emit)
        self.add_action('Manage Libraries', self.manage_workspaces_requested.emit)
        self.actions.addStretch(1)
        self.build_presentation(mode)
    def import_dropped(self, paths): self.external_files_dropped.emit(paths)
