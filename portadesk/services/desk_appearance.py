# PortaDesk — Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""Self-contained PortaDesk Light/Dark appearance for the card-free 2.x shell.

The two eight-colour tuples and accent colours come from the old
PortaDeskWindow._apply_desk_style, not the inherited reader theme engine.
"""
from typing import NamedTuple


class DeskColours(NamedTuple):
    background: str
    sidebar: str
    paper: str
    surface: str
    text: str
    muted: str
    border: str
    selection: str


COLOURS = {
    'light': DeskColours('#EEE9F0', '#F4EDF5', '#FFFFFF', '#FAF7FA', '#382442', '#786A80', '#DCD2DF', '#E8D9ED'),
    'dark': DeskColours('#211D29', '#1D1924', '#302937', '#2B2533', '#F5EEF8', '#C0B4C8', '#49404F', '#4A2857'),
}
ACCENT = '#E72586'
PRIMARY = '#C91877'


def normalise_theme(value):
    return value if isinstance(value, str) and value in COLOURS else 'light'


def apply_application_palette(application, selected):
    """Use a single application palette for all current and future dialogs."""
    from PyQt6.QtGui import QColor, QPalette
    selected = normalise_theme(selected)
    c = COLOURS[selected]
    palette = QPalette(application.style().standardPalette())
    roles = QPalette.ColorRole
    colours = {
        roles.Window: c.background, roles.WindowText: c.text,
        roles.Base: c.paper, roles.AlternateBase: c.surface,
        roles.Text: c.text, roles.Button: c.surface, roles.ButtonText: c.text,
        roles.Highlight: c.selection, roles.HighlightedText: c.text,
        roles.ToolTipBase: c.surface, roles.ToolTipText: c.text,
        roles.BrightText: '#FFFFFF', roles.Link: '#9B286F' if selected == 'light' else '#F38AC6',
        roles.LinkVisited: '#786A80' if selected == 'light' else '#C0B4C8',
        roles.PlaceholderText: c.muted, roles.Mid: c.border,
        roles.Dark: c.border, roles.Shadow: c.sidebar,
        roles.Light: c.paper, roles.Midlight: c.surface,
    }
    for role, colour in colours.items():
        palette.setColor(role, QColor(colour))
    for role in (roles.WindowText, roles.Text, roles.ButtonText, roles.HighlightedText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor(c.muted))
    application.setPalette(palette)
    application.setStyleSheet(control_stylesheet(selected))


def control_stylesheet(selected):
    """PortaDesk-owned flat control rendering, not an imported theme pack.

    Combo frames and arrows are native; only the embedded editable field
    is cleared of standalone line-edit decoration. Native indicators remain. No PDF page
    painting selectors or global QWidget font overrides are used.
    """
    c = COLOURS[normalise_theme(selected)]
    return f'''
    QMainWindow, QDialog, QWidget#centralWidget {{ background: {c.background}; color: {c.text}; }}
    QPushButton, QToolButton {{ background: {c.surface}; color: {c.text}; border: 1px solid {c.border}; border-radius: 4px; padding: 5px 12px; min-height: 18px; }}
    QPushButton:hover:enabled, QToolButton:hover:enabled {{ background: {c.selection}; }}
    QPushButton:pressed, QToolButton:pressed, QPushButton:checked, QToolButton:checked {{ background: {c.selection}; border-color: {ACCENT}; }}
    QPushButton:disabled, QToolButton:disabled {{ color: {c.muted}; background: {c.background}; border-color: {c.border}; }}
    QPushButton:focus, QToolButton:focus {{ border-color: {ACCENT}; }}
    QPushButton:default {{ border-color: {ACCENT}; }}
    QToolButton::menu-indicator {{ subcontrol-origin: padding; subcontrol-position: bottom right; }}
    QLineEdit, QSpinBox, QDoubleSpinBox {{ background: {c.paper}; color: {c.text}; border: 1px solid {c.border}; border-radius: 4px; padding: 4px 7px; min-height: 20px; selection-background-color: {c.selection}; selection-color: {c.text}; }}
    QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{ border-color: {ACCENT}; }}
    QLineEdit:disabled, QSpinBox:disabled {{ color: {c.muted}; background: {c.background}; }}
    QComboBox > QLineEdit {{ background: transparent; border: 0; border-radius: 0; padding: 0; min-height: 0; }}
    QMenuBar {{ background: {c.background}; color: {c.text}; }}
    QMenuBar::item {{ padding: 5px 9px; background: transparent; }}
    QMenuBar::item:selected {{ background: {c.selection}; }}
    QMenu {{ background: {c.surface}; color: {c.text}; border: 1px solid {c.border}; padding: 4px; }}
    QMenu::item {{ padding: 5px 26px 5px 22px; border-radius: 3px; }}
    QMenu::item:selected {{ background: {c.selection}; color: {c.text}; }}
    QMenu::item:disabled {{ color: {c.muted}; }}
    QMenu::separator {{ height: 1px; background: {c.border}; margin: 4px 7px; }}
    QGroupBox {{ border: 1px solid {c.border}; border-radius: 5px; margin-top: 10px; padding-top: 8px; }}
    QGroupBox::title {{ subcontrol-origin: margin; left: 9px; padding: 0 4px; color: {c.text}; }}
    QToolTip {{ background: {c.surface}; color: {c.text}; border: 1px solid {c.border}; padding: 4px; }}
    QStatusBar {{ background: {c.background}; color: {c.muted}; }}
    QStatusBar::item {{ border: 0; }}
    QTabWidget::pane {{ border: 1px solid {c.border}; background: {c.surface}; border-radius: 4px; }}
    QTabBar::tab {{ background: {c.surface}; color: {c.muted}; border: 1px solid {c.border}; border-top-left-radius: 4px; border-top-right-radius: 4px; padding: 7px 16px; margin-right: 2px; }}
    QTabBar::tab:selected {{ color: {c.text}; border-bottom: 2px solid {ACCENT}; font-weight: 700; }}
    QTabBar::tab:hover:!selected {{ background: {c.selection}; }}
    QSplitter::handle {{ background: {c.border}; }}
    QSplitter::handle:horizontal {{ width: 4px; }}
    QSplitter::handle:vertical {{ height: 4px; }}
    QScrollBar:vertical {{ background: {c.background}; width: 10px; margin: 0; }}
    QScrollBar:horizontal {{ background: {c.background}; height: 10px; margin: 0; }}
    QScrollBar::handle {{ background: {c.border}; border-radius: 4px; min-width: 24px; min-height: 24px; }}
    QScrollBar::handle:hover {{ background: {c.muted}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    QTableView, QListView, QTreeView {{ background: {c.paper}; alternate-background-color: {c.surface}; color: {c.text}; border: 1px solid {c.border}; border-radius: 4px; selection-background-color: {c.selection}; selection-color: {c.text}; }}
    QHeaderView::section {{ background: {c.surface}; color: {c.text}; border: 0; border-bottom: 1px solid {c.border}; padding: 6px 9px; font-weight: 600; }}
    QTableView::item:selected, QListView::item:selected, QTreeView::item:selected {{ background: {c.selection}; color: {c.text}; }}
    QProgressBar {{ background: {c.paper}; color: {c.text}; border: 1px solid {c.border}; border-radius: 4px; text-align: center; }}
    QProgressBar::chunk {{ background: {PRIMARY}; border-radius: 3px; }}
    '''


def shell_stylesheet(selected):
    """Original 0.1.3 Desk selectors mapped to the current widgets.

    Preserve the original palette, typographic hierarchy and spacing; the
    table is a new surface and uses the same Desk design vocabulary.
    """
    c = COLOURS[normalise_theme(selected)]
    return f'''
    QWidget#deskMain, QWidget#deskDashboard {{ background: {c.background}; color: {c.text}; }}
    QFrame#deskSidebar, QWidget#contentsPanel {{ background: {c.sidebar}; color: {c.text}; border: 0; }}
    QLabel#deskSidebarHeading, QLabel#deskEyebrow {{ color: #A75699; font-weight: 700; font-size: 10px; letter-spacing: 1px; }}
    QLabel#deskBigTitle {{ color: {c.text}; font-size: 24px; font-weight: 700; }}
    QLabel#deskSecondary {{ color: {c.muted}; font-size: 11px; }}
    QLabel#deskFileHeader {{ background: {c.surface}; color: {c.text}; padding: 5px 12px; border-radius: 4px; }}
    QTreeWidget#deskWorkspaceTree, QTreeView#contentsTree {{ background: {c.sidebar}; border: 0; color: {c.text}; }}
    QTreeWidget#deskWorkspaceTree::item, QTreeView#contentsTree::item {{ padding: 2px 0; }}
    QTreeWidget#deskWorkspaceTree::item:selected, QTreeView#contentsTree::item:selected {{ background: {c.selection}; color: {c.text}; border-left: 3px solid {ACCENT}; }}
    QTabWidget#portaDeskShellRibbon::pane {{ border: 1px solid {c.border}; background: {c.surface}; border-radius: 5px; }}
    QTabWidget#portaDeskShellRibbon QTabBar::tab {{ background: {c.surface}; color: {c.muted}; padding: 7px 16px; }}
    QTabWidget#portaDeskShellRibbon QTabBar::tab:selected {{ color: {c.text}; border-bottom: 2px solid {ACCENT}; font-weight: 700; }}
    QWidget#deskRibbonPage, QScrollArea#deskRibbonScroll {{ background: {c.surface}; border: 0; }}
    QToolButton#deskRibbonButton {{ background: {c.background}; border: 0; padding: 5px 10px; border-radius: 4px; color: {c.text}; }}
    QToolButton#deskRibbonButton:hover:enabled, QToolButton#deskRibbonButton:checked {{ background: {c.selection}; }}
    QToolButton#deskRibbonButton:disabled {{ color: {c.muted}; background: transparent; }}
    QTabBar#deskDocumentTabs::tab {{ background: {c.surface}; color: {c.muted}; padding: 7px 13px; border: 1px solid {c.border}; }}
    QTabBar#deskDocumentTabs::tab:selected {{ background: {c.selection}; color: {c.text}; border-bottom: 2px solid {ACCENT}; }}
    QPushButton#deskPrimaryButton:enabled {{ background: {PRIMARY}; color: white; border: 0; padding: 9px 15px; border-radius: 5px; }}
    QPushButton#deskPrimaryButton:hover:enabled {{ background: #A81969; }}
    QTableView#deskDocumentTable {{ background: {c.paper}; alternate-background-color: {c.surface}; gridline-color: {c.border}; border: 1px solid {c.border}; border-radius: 5px; }}
    QListWidget#deskRecentList {{ border: 1px solid {c.border}; border-radius: 5px; }}
    QListWidget#deskRecentList::item {{ padding: 4px 7px; }}
    '''
