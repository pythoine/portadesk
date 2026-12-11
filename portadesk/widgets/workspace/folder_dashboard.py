# SPDX-License-Identifier: GPL-3.0-or-later
from PyQt6.QtCore import pyqtSignal
from portadesk.models.workspace_folder import WorkspaceFolder
from .workspace_panel import PresentationPanel

class FolderDashboard(PresentationPanel):
    open_external_requested = pyqtSignal(object)
    rename_folder_requested = pyqtSignal(object)
    remove_folder_requested = pyqtSignal(object)
    create_file_requested = pyqtSignal(object)
    create_folder_requested = pyqtSignal(object)
    external_files_dropped = pyqtSignal(object, object)
    def __init__(self, folder, repository, parent=None, *, mode=None):
        super().__init__(repository, parent, folder)
        self.path_label.setText(str(folder.path))
        self.add_action('Import PDF…', lambda: self.create_file_requested.emit(self.folder.path))
        self.add_action('New Folder', lambda: self.create_folder_requested.emit(self.folder.path))
        self.add_action('Open Externally', lambda: self.open_external_requested.emit(self.folder.path))
        self.add_action('Rename Folder', lambda: self.rename_folder_requested.emit(self.folder.path))
        self.add_action('Delete Folder', lambda: self.remove_folder_requested.emit(self.folder.path))
        self.actions.addStretch(1); self.build_presentation("table")
    def import_dropped(self, paths): self.external_files_dropped.emit(paths, self.folder.path)
    def update_folder_path(self, new_path):
        self.folder = WorkspaceFolder(new_path, self.folder.workspace_root)
        self.title_label.setText(self.folder.name); self.path_label.setText(str(self.folder.path))
        self.schedule_refresh()
