# PortaDesk — adapted from MaqaronyDesk 1.1.5 HelpActionsMixin
# Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from PyQt6.QtCore import Qt, QTimer, QStandardPaths, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QCheckBox, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWizard, QWizardPage
from portadesk.services.documentation import resolve_readme, stage_readme
import sys

class HelpActionsMixin:
    def open_documentation(self):
        """Open the public README, not the historical reader manual."""
        try:
            readme = resolve_readme(self.runtime.launcher_root, self.runtime.package_root)
            if self.runtime.running_as_appimage or self.runtime.running_frozen:
                cache = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.CacheLocation)
                if not cache:
                    raise OSError("No writable documentation cache is available.")
                readme = stage_readme(readme, Path(cache) / "documentation", self.runtime.icon_path)
            if sys.platform in ('win32', 'darwin'):
                opened = QDesktopServices.openUrl(QUrl.fromLocalFile(str(readme)))
            else:
                opened = self.desktop_launcher.open_path(readme)
            if not opened:
                raise OSError("No desktop application could open the README.")
            return True
        except OSError as error:
            QMessageBox.warning(self, "Documentation — PortaDesk", str(error))
            return False

    def _show_quick_tour(self) -> None:
        """Show the richer first-run tour in Ricopad's wizard style."""
        if self.quick_tour_dialog is not None:
            self.quick_tour_dialog.show()
            self.quick_tour_dialog.raise_()
            self.quick_tour_dialog.activateWindow()
            return

        wizard = QWizard(self)
        wizard.setWindowTitle("Quick Tour — PortaDesk")
        wizard.setWindowIcon(self.windowIcon())
        wizard.setWizardStyle(QWizard.WizardStyle.ModernStyle)
        wizard.setModal(False)
        wizard.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        wizard.setMinimumSize(700, 470)
        wizard.setOption(QWizard.WizardOption.NoBackButtonOnStartPage, True)
        startup_checkbox = QCheckBox("Don't show Quick Tour on startup again", wizard)
        startup_checkbox.setChecked(bool(self.config.get("quick_tour_seen", False)))
        startup_checkbox.toggled.connect(
            lambda checked: self.config.set("quick_tour_seen", bool(checked), save=True)
        )
        wizard.setButton(QWizard.WizardButton.CustomButton1, startup_checkbox)
        wizard.setOption(QWizard.WizardOption.HaveCustomButton1, True)
        wizard.setButtonLayout([
            QWizard.WizardButton.CustomButton1,
            QWizard.WizardButton.Stretch,
            QWizard.WizardButton.BackButton,
            QWizard.WizardButton.NextButton,
            QWizard.WizardButton.FinishButton,
            QWizard.WizardButton.CancelButton,
        ])

        def add_page(title: str, subtitle: str, body: str, button=None) -> None:
            page = QWizardPage(wizard)
            page.setTitle(title)
            page.setSubTitle(subtitle)
            layout = QVBoxLayout(page)
            label = QLabel(body, page)
            label.setWordWrap(True)
            label.setTextFormat(Qt.TextFormat.RichText)
            layout.addWidget(label)
            if button is not None:
                layout.addWidget(button, 0, Qt.AlignmentFlag.AlignLeft)
            layout.addStretch(1)
            wizard.addPage(page)

        add_page(
            "Welcome to PortaDesk", "Browse and read your local PDF library.",
            "<p>The Ribbon contains <b>Library, Read and View</b>. The AppMenu retains <b>File, Navigate, View, Settings and Help</b>. "
            "Double-click a command-bar tab to collapse its controls; click a tab to expand them.</p>"
            "<p><b>Ctrl+T</b> opens a tab. <b>Ctrl+W</b> closes the current document tab or returns to Dashboard. "
            "<b>Ctrl+Tab</b> and <b>Ctrl+Shift+Tab</b> cycle tabs, or Ribbon pages when document tabs are disabled.</p>",
        )
        add_page(
            "Libraries and Dashboard", "Keep separate PDF collections.",
            "<p><b>File → Libraries → Open / Manage Libraries</b> registers, relabels, relinks or forgets a library. "
            "Forgetting a registration does not delete its files.</p>"
            "<p><b>Settings → App Dashboard</b> selects Summary Only, Document Table or both. "
            "Folder Dashboards use a document table. Double-click a document to open it.</p>",
        )
        add_page(
            "Folders and files", "Organise files without editing PDF content.",
            "<p>Use <b>New Folder</b> and <b>Import PDF</b> to organise your library. "
            "<b>Open External PDF</b> reads a PDF without importing it.</p>"
            "<p>Use <b>Ctrl+Up</b> and <b>Ctrl+Down</b> to navigate adjacent files. "
            "File operations are grouped under <b>File → More Actions</b>.</p>",
        )
        add_page(
            "Reading PDFs", "Use the native PDF reader.",
            "<p>In the PDF view, <b>Left/Right</b> moves between pages, <b>G</b> goes to a page, "
            "<b>C</b> toggles Contents, <b>W</b> fits width and <b>P</b> fits page.</p>"
            "<p>The library tree and Contents share an adjustable sidebar. "
            "<b>F10</b> enters Focused Mode; <b>F11</b> toggles full screen.</p>",
        )
        add_page(
            "PDF tools", "Read, print and join PDFs.",
            "<p>PDF page history and library history are separate commands in Navigate. "
            "Print and Join PDFs are in File. The reader does not edit the original PDF content.</p>",
        )
        shortcuts_button = QPushButton("Open Keyboard Shortcuts…", wizard)
        shortcuts_button.setAutoDefault(False)
        shortcuts_button.clicked.connect(self.show_keyboard_shortcuts_dialog)
        add_page(
            "Settings and help", "Make PortaDesk work the way you prefer.",
            "<p>Settings contains Dashboard, sidebar, launch-screen, tab and drag-and-drop preferences.</p>"
            "<p>Help → Documentation opens the public README. You can return to this Quick Tour "
            "at any time or browse the live Keyboard Shortcuts inventory.</p>",
            shortcuts_button,
        )
        def tour_finished(_result: int) -> None:
            self.quick_tour_dialog = None
            if self.current_module is not None:
                QTimer.singleShot(0, self.pdf_view.setFocus)

        wizard.finished.connect(tour_finished)
        self.quick_tour_dialog = wizard
        wizard.show()
        wizard.raise_()
        wizard.activateWindow()
