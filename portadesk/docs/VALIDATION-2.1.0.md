# PortaDesk 2.1.0 — Simplified Ribbon and full-width top bar

Parent: `PortaDesk-2.0.9-source.zip` SHA-256 `650703b616813c7b21270039b776a1542f08b993ba7b72824c357bdde87e6053`.

## Scope
- Ribbon task tabs: Library (Dashboard, Libraries, Refresh, New Folder, Import, Open External PDF, Join PDFs, adjacent file and library history); Read (PDF page/history, Contents, zoom and fit); View (full screen, focused mode, status, sidebar, header, context tabs and tab mode).
- Duplicate File, Rename, Delete File, Open Externally, Open Containing Folder, Properties, Print and Exit removed from Ribbon only. New Window, settings and Help commands remain available through their unchanged AppMenu routes. No QAction or menu command removed.
- Ribbon now occupies the full-width main vertical layout above the horizontal splitter. Both left and right sidebar positions and shared Contents split remain intact. Document tabs stay above document area only. Original collapse and keyboard cycling implementation retained.
- Quick Tour wording updated to distinguish the three Ribbon tabs from the unchanged AppMenu.
- Root and bundled public README updated only for version. Logo, appearance stylesheet, PDF engine, table sorting, scanner, watcher, repository, file operations and configuration untouched.

## Verification
- 50/50 dependency-free tests passed, including seven new AST/source tests for the Ribbon command inventory, grouping, QAction ownership, AppMenu retention and full-width layout.
- Prior 2.0.8 appearance test updated only to supersede the now-obsolete beside-sidebar placement assertion; original style and geometry checks remain.
- Python compilation and dependency-independent `--version` passed.
- Payload counts excluding provenance, manifest, ledger and validation: {'unchanged': 72, 'modified': 8, 'added': 1}; no removals. Exact modified/added set verified against parent. AppMenu setup unchanged byte-for-byte at method level (checked during packaging).

## Decisions and limitations
- Version 2.1.0 follows ordinary decimal carry. Three task tabs chosen without prescribing exact user-approved labels; Library is the default. New Window, Settings and Help are AppMenu-only to avoid duplicating lower-frequency actions; tab mode remains a View convenience. No changes to document tab semantics.
- PyQt6 is unavailable in this environment. GUI interaction, full-width rendering, resize behavior, tab switching and Focused Mode require native desktop validation. No native or distribution build performed.
