# PortaDesk
# Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shell-owned MaqaronyPad command surface for PortaDesk.

The ownership boundary follows Rico Plus: MainWindow owns QAction objects while
ShellRibbon owns their tab/page/button presentation and collapse lifecycle.
Native text-only command presentation.
"""
from __future__ import annotations

from PyQt6.QtCore import QEvent, Qt, pyqtSignal
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QScrollArea, QSizePolicy, QTabWidget, QToolButton, QVBoxLayout, QWidget,
)


class ShellRibbon(QWidget):
    """Persistent Plus-owned command surface with native text-only buttons."""

    collapsed_changed = pyqtSignal(bool)

    def __init__(self, actions: dict[str, QAction], parent=None) -> None:
        super().__init__(parent)
        self.actions = actions
        self._collapsed = False
        self._expanded_minimum_height = 0
        self._expanded_maximum_height = 16777215
        self.buttons: list[QToolButton] = []
        self.pages: list[QScrollArea] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self.tabs = QTabWidget(self)
        self.tabs.setObjectName("portaDeskShellRibbon")
        self.tabs.setDocumentMode(True)
        self.tabs.setMovable(False)
        self.tabs.setTabsClosable(False)
        self.tabs.setTabPosition(QTabWidget.TabPosition.North)
        self.tabs.tabBar().setExpanding(False)
        self.tabs.tabBar().setUsesScrollButtons(True)
        self.tabs.tabBar().installEventFilter(self)
        self.tabs.currentChanged.connect(self._sync_collapsed_page)
        layout.addWidget(self.tabs)

        self._build_pages()
        self.tabs.setCurrentIndex(0)  # Library is the primary landing surface.

    def _a(self, name: str) -> QAction:
        return self.actions[name]

    @staticmethod
    def _style_button(button: QToolButton) -> None:
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        button.setMinimumHeight(30)
        button.setObjectName("deskRibbonButton")
        button.setAutoRaise(False)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        action = button.defaultAction()
        if action is not None and action.menu() is not None:
            button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)

    def _add_action(self, row: QHBoxLayout, page: QWidget, action: QAction) -> None:
        button = QToolButton(page)
        button.setDefaultAction(action)
        self._style_button(button)
        button.setAccessibleName(
            action.text().split("\t", 1)[0].replace("&", "").replace("…", "").strip()
        )
        row.addWidget(button)
        self.buttons.append(button)

    def _build_pages(self) -> None:
        # The Ribbon is a task surface, not a mirror of the AppMenu.
        # File maintenance, printing, exit, settings and help remain in AppMenu.
        pages = {
            "Library": [["dashboard", "workspace", "refresh"], ["new_folder", "import", "open", "join"], ["previous_file", "next_file", "workspace_back", "workspace_forward"]],
            "Read": [["previous_page", "next_page", "goto"], ["pdf_back", "pdf_forward"], ["contents"], ["zoom_in", "zoom_out", "actual_size", "fit_width", "fit_page"]],
            "View": [["fullscreen", "focused"], ["status", "sidebar", "file_header"], ["tabs", "context_tab", "close", "previous_context", "next_context"]],
        }

        for name, groups in pages.items():
            # Original Desk's individual buttons and 9/5 px margins, with
            # horizontal overflow for the larger 2.x command inventory.
            scroll = QScrollArea(self.tabs)
            scroll.setObjectName("deskRibbonScroll")
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            page = QWidget(scroll)
            page.setObjectName("deskRibbonPage")
            row = QHBoxLayout(page)
            row.setContentsMargins(9, 5, 9, 5)
            row.setSpacing(7)
            for index, action_names in enumerate(groups):
                if index:
                    row.addSpacing(5)
                for action_name in action_names:
                    self._add_action(row, page, self._a(action_name))
            row.addStretch(1)
            page.setMinimumWidth(row.minimumSize().width())
            scroll.setWidget(page)
            # Reserve space for horizontal overflow without clipping controls.
            scroll.setFixedHeight(max(40, row.sizeHint().height()) + scroll.horizontalScrollBar().sizeHint().height() + 2)
            self.pages.append(scroll)
            self.tabs.addTab(scroll, name)


    def cycle_tab(self, step: int) -> None:
        if self.tabs.count():
            self.tabs.setCurrentIndex((self.tabs.currentIndex() + step) % self.tabs.count())

    def set_collapsed(self, collapsed: bool, *, emit: bool = True) -> None:
        collapsed = bool(collapsed)
        if collapsed == self._collapsed:
            return
        self._collapsed = collapsed
        current = self.tabs.currentWidget()
        if collapsed:
            if current is not None:
                current.setVisible(False)
            self._expanded_minimum_height = self.tabs.minimumHeight()
            self._expanded_maximum_height = self.tabs.maximumHeight()
            height = max(self.tabs.tabBar().height(), self.tabs.tabBar().sizeHint().height(), 1) + 2
            self.tabs.setMinimumHeight(height)
            self.tabs.setMaximumHeight(height)
        else:
            self.tabs.setMaximumHeight(self._expanded_maximum_height)
            self.tabs.setMinimumHeight(self._expanded_minimum_height)
            if current is not None:
                current.setVisible(True)
        self.tabs.updateGeometry()
        if emit:
            self.collapsed_changed.emit(collapsed)

    def _sync_collapsed_page(self, _index=None) -> None:
        if self._collapsed and self.tabs.currentWidget() is not None:
            self.tabs.currentWidget().setVisible(False)

    def eventFilter(self, obj, event) -> bool:
        if obj is self.tabs.tabBar():
            if event.type() == QEvent.Type.MouseButtonPress and self._collapsed and event.button() == Qt.MouseButton.LeftButton:
                index = self.tabs.tabBar().tabAt(event.position().toPoint())
                if index >= 0:
                    self.tabs.setCurrentIndex(index)
                    self.set_collapsed(False)
                    return True
            if event.type() == QEvent.Type.MouseButtonDblClick and not self._collapsed and event.button() == Qt.MouseButton.LeftButton and self.tabs.tabBar().tabAt(event.position().toPoint()) >= 0:
                self.set_collapsed(True)
                return True
            if event.type() == QEvent.Type.Wheel:
                delta = event.angleDelta().y()
                if delta and self.tabs.count() > 0:
                    self.cycle_tab(-1 if delta > 0 else 1)
                    return True
        return super().eventFilter(obj, event)
