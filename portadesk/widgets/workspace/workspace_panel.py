# SPDX-License-Identifier: GPL-3.0-or-later
# PortaDesk — Copyright (C) 2026 Bruno Machado
"""Card-free workspace presentation; repository metadata only."""
from pathlib import Path
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QCheckBox, QListWidget, QListWidgetItem)
from .navigation import external_pdf_paths
from .inventory import (select_modules, summarise, format_size, normalise_layout, has_table,
                        HEADER_SORT_MODES, normalise_sort, header_sort_mode, sort_documents)

class WorkspacePanel(QWidget):
    module_open_requested = pyqtSignal(object)
    module_split_requested = pyqtSignal(object)
    module_preview_requested = pyqtSignal(object)
    module_remove_requested = pyqtSignal(object)
    document_context_requested = pyqtSignal(object, object)
    refresh_requested = pyqtSignal()
    create_file_requested = pyqtSignal()
    create_folder_requested = pyqtSignal()
    sort_mode_changed = pyqtSignal(str)
    view_mode_changed = pyqtSignal(str)

    def __init__(self, repository, parent=None, folder=None):
        super().__init__(parent)
        self.repository = repository
        self.folder = folder
        self._selected_path = None
        self._sort_mode = 'modified' if folder is None else 'title_az'
        self._loading = False
        self._view_mode = None
        self._disk_folders = ()
        self._recent = []
        self.setAcceptDrops(True)
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(26, 24, 26, 24)
        self.root.setSpacing(14)
        eyebrow = QLabel("PORTADESK  /  PERSONAL PDF LIBRARY")
        eyebrow.setObjectName("deskEyebrow")
        self.root.addWidget(eyebrow)
        self.title_label = QLabel('Library Dashboard' if folder is None else folder.name)
        self.title_label.setTextFormat(Qt.TextFormat.PlainText)
        self.root.addWidget(self.title_label)
        self.path_label = QLabel(); self.path_label.setTextFormat(Qt.TextFormat.PlainText)
        self.path_label.setWordWrap(True); self.root.addWidget(self.path_label)
        self.actions = QHBoxLayout(); self.actions.setSpacing(7); self.root.addLayout(self.actions)
        self.summary = QLabel(); self.summary.setTextFormat(Qt.TextFormat.PlainText)
        self.summary.setObjectName("deskSecondary")
        self.summary.setWordWrap(True); self.root.addWidget(self.summary)
        self.search_input = QLineEdit(self); self.search_input.hide()
        self.include_subfolders = QCheckBox('Include PDFs in nested folders', self)
        self.include_subfolders.setChecked(True); self.include_subfolders.hide()
        self._timer = QTimer(self); self._timer.setSingleShot(True); self._timer.setInterval(120)
        self._timer.timeout.connect(self.refresh_contents)
        for signal in (repository.module_added, repository.module_removed,
                       repository.module_changed, repository.module_path_changed,
                       repository.repository_reset):
            signal.connect(self.schedule_refresh)
        repository.module_path_changed.connect(self._rebind_recent)
        self.include_subfolders.toggled.connect(self.schedule_refresh)
        self.search_input.textChanged.connect(self.schedule_refresh)

    def add_action(self, text, callback):
        button = QPushButton(text, self); button.clicked.connect(lambda _checked=False: callback())
        self.actions.addWidget(button); return button

    def set_disk_folders(self, folders):
        self._disk_folders = tuple(folders); self.schedule_refresh()

    def reset_workspace(self, root):
        self._recent.clear(); self._disk_folders = (); self._selected_path = None
        self.title_label.setText(Path(root).name or str(root))
        self.path_label.setText(str(root)); self.schedule_refresh()

    def record_recent(self, module):
        if module.external: return
        self._recent = [module.path] + [p for p in self._recent if p != module.path]
        self._recent = self._recent[:10]; self.schedule_refresh()

    def _rebind_recent(self, module, old):
        self._recent = [module.path if p == old else p for p in self._recent]
        if self._selected_path == old: self._selected_path = module.path

    def set_loading(self, loading, message=None):
        self._loading = loading
        if loading:
            self._timer.stop(); self.summary.setText(message or 'Scanning library…')
        else:
            self.schedule_refresh()

    def set_loading_detail(self, detail):
        if self._loading: self.summary.setText(str(detail))

    def schedule_refresh(self, *_):
        if not self._loading and not self._timer.isActive(): self._timer.start()

    def scoped_modules(self):
        return select_modules(self.repository, self.folder.path if self.folder else None,
                              self.include_subfolders.isChecked() if has_table(self._view_mode) else True)

    def show_summary(self, entries, visible=None):
        count, size = summarise(entries)
        folder_count = sum(1 for p in self._disk_folders if self.folder is None or
                           (p != self.folder.path and p.is_relative_to(self.folder.path)))
        text = f'{count:,} PDF files  |  {format_size(size)}'
        if self.folder is None: text += f'  |  {folder_count:,} folders'
        if visible is not None: text += f'  |  Showing {visible:,}'
        self.summary.setText(text)

    def set_sort_mode(self, mode):
        self._sort_mode = normalise_sort(mode)
        self.schedule_refresh()

    def set_search_text(self, text): self.search_input.setText(text)
    def view_mode(self): return self._view_mode

    def dragEnterEvent(self, event):
        if external_pdf_paths(event.mimeData()):
            event.setDropAction(Qt.DropAction.CopyAction); event.accept()
        else: event.ignore()
    def dragMoveEvent(self, event): self.dragEnterEvent(event)
    def dropEvent(self, event):
        paths = external_pdf_paths(event.mimeData())
        if not paths: event.ignore(); return
        event.setDropAction(Qt.DropAction.CopyAction); event.accept()
        self.import_dropped(paths)

    def refresh_contents(self):
        raise NotImplementedError

from datetime import datetime
from PyQt6.QtCore import QAbstractTableModel, QModelIndex, QMimeData
from PyQt6.QtGui import QDrag
from PyQt6.QtWidgets import QTableView, QAbstractItemView, QHeaderView, QComboBox
from .navigation import MODULE_MIME_TYPE

SORT_MODES = [('Modified (newest first)', 'modified'), ('Modified (oldest first)', 'modified_asc'),
              ('Name A–Z', 'title_az'), ('Name Z–A', 'title_za'),
              ('Folder A–Z', 'folder_az'), ('Folder Z–A', 'folder_za'),
              ('Size (smallest first)', 'size_asc'), ('Size (largest first)', 'size_desc'),
              ('Created (newest first)', 'created')]

class DocumentTableModel(QAbstractTableModel):
    HEADERS = ('Name', 'Folder', 'Size', 'Modified')
    def __init__(self, parent=None):
        super().__init__(parent); self.rows = []
    def rowCount(self, parent=QModelIndex()): return 0 if parent.isValid() else len(self.rows)
    def columnCount(self, parent=QModelIndex()): return 0 if parent.isValid() else len(self.HEADERS)
    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.HEADERS[section] if 0 <= section < len(self.HEADERS) else None
        return None
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self.rows): return None
        module = self.rows[index.row()]
        if role == Qt.ItemDataRole.ToolTipRole: return str(module.path)
        if role != Qt.ItemDataRole.DisplayRole: return None
        col = index.column()
        if col == 0: return module.filename
        if col == 1: return module.folder or '.'
        if col == 2: return format_size(module.size)
        if col == 3:
            try: return datetime.fromtimestamp(module.modified).strftime('%Y-%m-%d %H:%M')
            except (ValueError, OSError, OverflowError): return '—'
        return None
    def replace(self, rows):
        self.beginResetModel(); self.rows = rows; self.endResetModel()
    def flags(self, index):
        flags = super().flags(index)
        return flags | Qt.ItemFlag.ItemIsDragEnabled if index.isValid() else flags

class DocumentTable(QTableView):
    def __init__(self, panel):
        super().__init__(panel); self.panel = panel
        self.setDragEnabled(True); self.setAcceptDrops(True); self.viewport().setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setObjectName("deskDocumentTable")
        self.setAlternatingRowColors(True); self.setShowGrid(False); self.verticalHeader().hide()
        self.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.verticalHeader().setDefaultSectionSize(30)
    def startDrag(self, supported_actions):
        index = self.currentIndex()
        if not index.isValid(): return
        module = self.model().rows[index.row()]
        mime = QMimeData(); mime.setData(MODULE_MIME_TYPE, str(module.path).encode('utf-8'))
        drag = QDrag(self); drag.setMimeData(mime); drag.exec(Qt.DropAction.MoveAction)
    def dragEnterEvent(self, event): self.panel.dragEnterEvent(event)
    def dragMoveEvent(self, event): self.panel.dragMoveEvent(event)
    def dropEvent(self, event): self.panel.dropEvent(event)
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.panel.open_index(self.currentIndex()); return
        super().keyPressEvent(event)

class PresentationPanel(WorkspacePanel):
    """One shared card-free panel, with a lazily constructed table."""
    def build_presentation(self, mode=None):
        self.recent_list = None
        self.table = None
        self.model = None
        self.sort_combo = None
        self.summary_panel = QWidget(self)
        overview = QVBoxLayout(self.summary_panel)
        overview.setContentsMargins(0, 0, 0, 0)
        self.browse_hint = QLabel('Browse and open PDF files using the sidebar.')
        overview.addWidget(self.browse_hint)
        if self.folder is None:
            overview.addWidget(QLabel('Recently opened (this session)'))
            self.recent_empty = QLabel("No PDFs opened yet in this session.")
            self.recent_empty.setObjectName("deskSecondary")
            overview.addWidget(self.recent_empty)
            self.recent_list = QListWidget(self.summary_panel)
            self.recent_list.setObjectName("deskRecentList")
            self.recent_list.setMaximumHeight(160)
            self.recent_list.itemActivated.connect(self._open_recent)
            overview.addWidget(self.recent_list)
            self.recent_list.hide()
        self.root.addWidget(self.summary_panel)
        self.table_panel = QWidget(self)
        self.table_layout = QVBoxLayout(self.table_panel)
        self.table_layout.setContentsMargins(0, 0, 0, 0)
        self.root.addWidget(self.table_panel, 1)
        self.bottom_space = QWidget(self)
        self.root.addWidget(self.bottom_space, 1)
        self.set_view_mode(mode)

    def _build_table(self):
        controls = QHBoxLayout(); self.table_layout.addLayout(controls)
        self.search_input.setPlaceholderText('Search PDF filenames or titles…')
        self.search_input.setClearButtonEnabled(True)
        controls.addWidget(self.search_input, 1); self.search_input.show()
        self.sort_combo = QComboBox(self.table_panel)
        for label, mode in SORT_MODES: self.sort_combo.addItem(label, mode)
        self.sort_combo.setCurrentIndex(self.sort_combo.findData(self._sort_mode))
        self.sort_combo.currentIndexChanged.connect(self._sort_changed); controls.addWidget(self.sort_combo)
        if self.folder is not None:
            self.table_layout.addWidget(self.include_subfolders); self.include_subfolders.show()
        self.model = DocumentTableModel(self)
        self.table = DocumentTable(self); self.table.setModel(self.model)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionsClickable(True)
        header.sectionClicked.connect(self._header_clicked)
        self._sync_sort_controls()
        for col, width in ((1, 190), (2, 100), (3, 145)): self.table.setColumnWidth(col, width)
        self.table.doubleClicked.connect(self.open_index)
        self.table.selectionModel().currentChanged.connect(self._selection_changed)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._context)
        self.table_layout.addWidget(self.table, 1)

    def set_view_mode(self, mode):
        mode = normalise_layout(mode, folder=self.folder is not None)
        if mode == self._view_mode: return
        self._view_mode = mode
        show_table = has_table(mode)
        if show_table and self.table is None: self._build_table()
        self.summary_panel.setVisible(mode != 'table')
        self.browse_hint.setVisible(mode == 'summary')
        self.table_panel.setVisible(show_table)
        self.bottom_space.setVisible(not show_table)
        if not show_table and self.model is not None:
            self.model.replace([])
            self._selected_path = None
        if mode == 'table' and self.recent_list is not None:
            self.recent_list.clear()
        self.refresh_contents()
        self.view_mode_changed.emit(mode)

    def _open_recent(self, item):
        module = self.repository.get(item.data(Qt.ItemDataRole.UserRole))
        if module is not None: self.module_open_requested.emit(module)

    def _refresh_recent(self):
        if self.recent_list is None or self._view_mode == 'table': return
        self.recent_list.clear()
        for path in self._recent[:10]:
            module = self.repository.get(path)
            if module is None or module.external: continue
            item = QListWidgetItem(module.filename)
            item.setData(Qt.ItemDataRole.UserRole, str(path)); item.setToolTip(str(path))
            self.recent_list.addItem(item)
        count = self.recent_list.count()
        self.recent_empty.setVisible(count == 0)
        self.recent_list.setVisible(count > 0)
        if count:
            self.recent_list.setFixedHeight(min(160, count * max(24, self.recent_list.sizeHintForRow(0)) + 4))

    def _sort_changed(self, *_):
        self._apply_user_sort(self.sort_combo.currentData())
    def _header_clicked(self, column):
        if 0 <= column < len(HEADER_SORT_MODES):
            self._apply_user_sort(header_sort_mode(column, self._sort_mode))
    def _apply_user_sort(self, mode):
        self.set_sort_mode(mode)
        if not self._loading:
            self._timer.stop()
            self.refresh_contents()
        self.sort_mode_changed.emit(self._sort_mode)
    def _sync_sort_controls(self):
        if self.sort_combo is None: return
        was_blocked = self.sort_combo.blockSignals(True)
        self.sort_combo.setCurrentIndex(self.sort_combo.findData(self._sort_mode))
        self.sort_combo.blockSignals(was_blocked)
        header = self.table.horizontalHeader()
        for column, pair in enumerate(HEADER_SORT_MODES):
            if self._sort_mode in pair:
                direction = Qt.SortOrder.AscendingOrder if self._sort_mode == pair[0] else Qt.SortOrder.DescendingOrder
                header.setSortIndicator(column, direction)
                header.setSortIndicatorShown(True)
                return
        # Creation date has no displayed column; keep the combo as its indicator.
        header.setSortIndicatorShown(False)
    def set_sort_mode(self, mode):
        super().set_sort_mode(mode)
        self._sync_sort_controls()
    def _selection_changed(self, current, previous):
        self._selected_path = self.model.rows[current.row()].path if current.isValid() and 0 <= current.row() < len(self.model.rows) else None
    def open_index(self, index):
        if index.isValid() and 0 <= index.row() < len(self.model.rows): self.module_open_requested.emit(self.model.rows[index.row()])
    def _context(self, pos):
        index = self.table.indexAt(pos)
        if index.isValid():
            self.table.setCurrentIndex(index)
            self.document_context_requested.emit(self.model.rows[index.row()], self.table.viewport().mapToGlobal(pos))
    def refresh_contents(self):
        if self._loading or self._view_mode is None: return
        entries = self.scoped_modules()
        self._refresh_recent()
        if not has_table(self._view_mode):
            self.show_summary(entries)
            return
        query = self.search_input.text().casefold().strip()
        rows = sort_documents((m for m in entries if not query or query in m.search_filename or query in m.search_title), self._sort_mode)
        selected = self._selected_path
        self.model.replace(rows)
        self._selected_path = None
        if selected is not None:
            for row, module in enumerate(rows):
                if module.path == selected:
                    self.table.setCurrentIndex(self.model.index(row, 0)); break
        self.show_summary(entries, len(rows))
