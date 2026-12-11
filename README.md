<p align="center">
  <a href="https://github.com/pythoine/portadesk">
    <img
      src="portadesk/assets/icons/portadesk.png"
      alt="PortaDesk"
      width="256"
    >
  </a>
</p>

# PortaDesk

**Friendly. Fast. Focused.**

PortaDesk is a desktop PDF reader and library manager built around [PortaPad](https://github.com/pythoine/portapad)'s read-only PDF reader. It combines registered libraries, folder navigation, searchable document tables and configurable document tabs while keeping PDF files in ordinary folders on disk.

Current release: **2.1.5**

Repository: <https://github.com/pythoine/portadesk>

## What PortaDesk is

PortaDesk is designed for people who want to organise and read a collection of PDF documents without introducing a private document format or a document database.

A library is an ordinary folder containing PDF files and subfolders. PortaDesk scans and watches the active library, and opens PDFs without editing their contents. External PDFs can also be opened without importing them into the library.

## Highlights

- Registered **Libraries** with recursive folder navigation and library switching.
- **My Library** sidebar with expandable folders and adjacent-file navigation.
- Three Library Dashboard layouts: **Summary Only**, **Document Table**, and **Summary + Document Table**.
- Table-only Folder Dashboard, with filename search and sortable Name, Folder, Size and Modified columns.
- **Single Page PDF reading** through Qt PDF, embedded Contents/bookmarks and page history.
- Full-width, text-only **Ribbon** and native AppMenu.
- Configurable document tabs, File Header, Focused Mode, and left/right sidebar placement.
- **Import PDF** and **Open External PDF** as distinct operations.
- File and folder organisation, including rename, duplicate, move and delete operations.
- PDF printing and a separate **Join PDFs** workflow.
- Application-owned Light and Dark appearance.
- Quick Tour, Keyboard Shortcuts, public documentation and project links.

## Interface

### Ribbon

The Ribbon is arranged above the library sidebar and content area.

- **Library** — Dashboard, library management, refresh, import, opening external PDFs, joining and library navigation.
- **Read** — page navigation, PDF history, Contents and zoom controls.
- **View** — presentation controls, Focused Mode and document tabs.

### AppMenu

**File · Navigate · View · Settings · Help**

The AppMenu retains file maintenance, printing, application settings and Help commands that do not need permanent Ribbon buttons. The Keyboard Shortcuts dialog lists available shortcuts.

## Libraries

Use **File → Libraries** to register, relabel, relink or switch libraries. Removing a registration does not delete the registered folder or its documents. Only the active library is scanned and watched.

**Refresh Library** rescans the active library. The navigation tree and document tables provide access to PDFs without constructing individual document cards.

### Import and external files

**Import PDF** copies a PDF into the active library. **Open External PDF** opens a PDF without importing it. Managed documents can be moved between library folders using the file-management workflows.

## Reading

PortaDesk provides Single Page reading, Previous/Next Page, Go To Page, PDF Back/Forward, Actual Size, Fit Width, Fit Page and zoom controls. The bottom reader bar provides common reading controls. Embedded PDF Contents are displayed alongside the library tree in an adjustable sidebar.

PDF files are opened read-only. The reader limits individual documents to 512 MiB and 10,000 pages. Joining PDFs creates a separate output file; it is not an editing mode.

## Document tabs

**Tabs Enabled** and **Tabs Disabled** are available through application settings. Document tabs provide navigation between documents and library/folder views. PDF page history remains separate from library navigation history.

## Useful keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl+O` | Open / Manage Libraries |
| `Ctrl+Alt+Shift+N` | New Window |
| `Ctrl+Shift+F5` | Refresh Library |
| `Ctrl+Shift+N` | New Folder |
| `Ctrl+Alt+Shift+I` | Import PDF |
| `Ctrl+Alt+Shift+O` | Open External PDF |
| `Ctrl+Shift+D` | Duplicate File |
| `F2` | Rename |
| `Ctrl+Shift+E` | Open Externally |
| `Ctrl+Shift+O` | Open Containing Folder |
| `F4` | Properties |
| `Ctrl+J` | Join PDFs |
| `Ctrl+P` | Print |
| `Ctrl+Q` | Exit |
| `Ctrl+Shift+W` | Dashboard |
| `Ctrl+Up` | Previous File |
| `Ctrl+Down` | Next File |
| `Alt+Up` | Library Back |
| `Alt+Down` | Library Forward |
| `Left` | Previous Page (PDF view) |
| `Right` | Next Page (PDF view) |
| `G` | Go To Page (PDF view) |
| `Alt+Left` | PDF Back |
| `Alt+Right` | PDF Forward |
| `Ctrl+T` | Open Tab |
| `Ctrl+W` | Close Tab / Dashboard |
| `Ctrl+Shift+Tab` | Previous Tab |
| `Ctrl+Tab` | Next Tab |
| `F11` | Full Screen |
| `F10` | Focused Mode |
| `Ctrl+Alt+Shift+S` | Show / Hide Status |
| `F9` | Show / Hide Sidebar |
| `C` | Contents (PDF view) |
| `Ctrl+Alt+Shift+F` | File Header |
| `Ctrl+=` | Zoom In |
| `Ctrl+-` | Zoom Out |
| `Ctrl+0` | Actual Size |
| `W` | Fit Width (PDF view) |
| `P` | Fit Page (PDF view) |
| `Shift+F9` | Toggle Sidebar Position |
| `F1` | Documentation |
| `Shift+F1` | Quick Tour |
| `Ctrl+Shift+/` | Keyboard Shortcuts |

Unmodified reading shortcuts apply when the PDF view has focus. When document tabs are disabled, `Ctrl+W` returns to Dashboard and `Ctrl+Tab` / `Ctrl+Shift+Tab` cycle Ribbon pages. `Ctrl+T` enables tabs if necessary and opens or reuses the navigation tab.

The complete live shortcut inventory is available from **Help → Keyboard Shortcuts**.

## Running from source

Python 3 and PyQt6 with Qt PDF support are required. PDF joining uses pypdf.

From the source root:

```bash
python -m pip install -r portadesk/requirements.txt
python main.py
```

To check the application version:

```bash
python main.py --version
```

## Validation

The source regression suite can be run from the source root:

```bash
python -m unittest discover -s portadesk/qa
python portadesk/qa/verify_source.py
```

## Configuration

PortaDesk stores application settings separately from PDF content using its per-user configuration. Library registration and preferences do not embed documents in the configuration.

## Scope

PortaDesk is a **PDF library manager and reader** with printing and PDF joining. **Join PDFs** combines existing PDF documents into a separate output file without modifying the originals. PortaDesk does not provide PDF page-content or annotation editing, OCR or an embedded browser. Native package availability depends on the distribution and its Qt PDF support.

## License

PortaDesk is licensed under the **GNU General Public License v3.0 or later**.

See `portadesk/LICENSE` for the complete license text.

## Links

- PortaDesk: <https://github.com/pythoine/portadesk>
- Issues: <https://github.com/pythoine/portadesk/issues>
- Suite Pythoine: <https://github.com/pythoine/suite>
- Publisher: <https://github.com/brunonlinespace>

Copyright © 2026 Bruno Machado.
