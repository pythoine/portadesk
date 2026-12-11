# PortaDesk — Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep Qt's real document-tab close buttons centred within styled tabs."""
from PyQt6.QtCore import QEvent, QTimer
from PyQt6.QtWidgets import QTabBar


class DocumentTabBar(QTabBar):
    """Preserve native close buttons, their signals and Qt's tab lifecycle.

    The custom tab stylesheet and the host style can disagree about the
    close control's position. Adjust only its placement after Qt's layout.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._aligning = False
        self._close_alignment_timer = QTimer(self)
        self._close_alignment_timer.setSingleShot(True)
        self._close_alignment_timer.timeout.connect(self._align_close_buttons)

    def _schedule_close_alignment(self):
        if hasattr(self, '_close_alignment_timer') and not self._aligning:
            self._close_alignment_timer.start(0)

    def tabLayoutChange(self):
        super().tabLayoutChange()
        self._schedule_close_alignment()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._schedule_close_alignment()

    def showEvent(self, event):
        super().showEvent(event)
        self._schedule_close_alignment()

    def changeEvent(self, event):
        super().changeEvent(event)
        self._schedule_close_alignment()

    def eventFilter(self, watched, event):
        if event.type() in (QEvent.Type.Move, QEvent.Type.Resize):
            self._schedule_close_alignment()
        return super().eventFilter(watched, event)

    def _align_close_buttons(self):
        self._aligning = True
        try:
            for index in range(self.count()):
                rect = self.tabRect(index)
                if rect.isEmpty():
                    continue
                for side in (QTabBar.ButtonPosition.LeftSide,
                             QTabBar.ButtonPosition.RightSide):
                    button = self.tabButton(index, side)
                    if button is None:
                        continue  # Navigation tabs deliberately have no close control.
                    button.installEventFilter(self)
                    # Keep Qt's reserved horizontal button slot; only correct
                    # an edge collision. Centre vertically in the actual tab.
                    inset = 5
                    low = rect.left() + inset
                    high = rect.right() + 1 - inset - button.width()
                    x = max(low, min(button.x(), high)) if high >= low else button.x()
                    y = rect.top() + (rect.height() - button.height()) // 2
                    if button.x() != x or button.y() != y:
                        button.move(x, y)
        finally:
            self._aligning = False
