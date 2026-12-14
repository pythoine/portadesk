# PortaDesk 2.0.1 — appearance and AppMenu parity addendum

This addendum supersedes the 2.0.0 appearance requirement (F18) on the user's explicit instruction to remove all themes and toolbar icons. The original ledger below is historical, including its line numbers and then-current findings; it is not a fresh full audit.

| Area | 2.0.1 source outcome |
|---|---|
| F18 appearance | All bundled theme resources, appearance implementation, retro combo paint and theme command bindings removed. Native host Qt palette/style; no selectable application themes. |
| F17 command surface | Text-only Ribbon and reader buttons; no bundled command icon packs. Retains application artwork, native widget indicators and palette-based drag highlight/card painting. |
| File | Both Desk reference menu order: New Folder, Dashboard, Next/Previous File, Refresh Workspace, Workspace(s), Import File, Open External File, New Window, More Actions and Exit, plus PDF Close Context/Join/Print. |
| Workspace(s) | Manage action then dynamic registered workspace radio inventory; direct switching invokes existing workspace transition. |
| View | Full Screen, Show Status, then PDF Contents, File Header, zoom and fit. |
| Settings | Focused Mode, App Dashboard, App Sidebar, App Launch Screen, App File Launch, and retained reader App Drag-and-Drop. No App Theme or App Icons. |
| Help | Documentation, searchable Keyboard Shortcuts, About. Unavailable repository URLs not invented. |
| Verification | Source checks only; native menu presentation, submenu overflow, radio interaction and live workspace switching remain unverified. |

The PDF read-only contract excludes editing/formatting/dirty-save commands. The original reader manual is retained as historical reader-only documentation and may describe removed themes. No broader parity finding is closed by this addendum.

---

## Historical 2.0.0 ledger

# PortaDesk 2.0.0 — parity register (incomplete; not an acceptance ledger)

Authorities: exact MaqaronyDesk 1.1.5, RiqatonyDesk 1.0.0 and PortaPad 1.2.3 input ZIPs identified by SHA-256 in PROVENANCE.json. F01–F21 derive from the supplied historical audit, not from reuse of prior PortaDesk source. The entries below trace source locations and candidate intent; they do not certify exhaustive method/interaction parity. No user-approved exception IDs are available. All rows are owned by this 2.0.0 candidate; PDF adaptations are proposals, not approved exclusions.

| Finding / contract | MaqaronyDesk source | RiqatonyDesk source | Candidate | Status | Implementation / adaptation | Acceptance test | Actual evidence |
|---|---|---|---|---|---|---|---|
| F01: Registry labels, relink, active workspace | `services/project_registry.py` ProjectRecord:L28, ProjectRegistry:L35; `widgets/dialogs/projects_dialog.py` ProjectsDialog:L30 | `services/project_registry.py` ProjectRecord:L28, ProjectRegistry:L35; `widgets/dialogs/projects_dialog.py` ProjectsDialog:L30 | `services/project_registry.py` ProjectRecord:L28, ProjectRegistry:L35; `widgets/dialogs/projects_dialog.py` ProjectsDialog:L30 | IMPLEMENTED / UNVERIFIED | Reuse registry and manager; relink missing folder and restore label/state | Create two labelled roots, rename/relink one, restart and switch | Pure registry test passes; dialogs untested |
| F02: Sidebar composition and controls | `widgets/workspace/navigation.py` external_markdown_paths:L37, NavigationTree:L51, DashboardNavigationButton:L317, NavigationWidget:L414 | `widgets/workspace/navigation.py` external_rtf_paths:L34, NavigationTree:L48, DashboardNavigationButton:L314, NavigationWidget:L410 | `widgets/workspace/navigation.py` external_pdf_paths:L37, NavigationTree:L51, DashboardNavigationButton:L317, NavigationWidget:L414 | IMPLEMENTED / UNVERIFIED | Direct navigation widget adapted to PDF, refresh, expand/collapse | Compare controls and order; activate Dashboard; expand/collapse | Source only |
| F03: Native drag source | `widgets/workspace/navigation.py` external_markdown_paths:L37, NavigationTree:L51, DashboardNavigationButton:L317, NavigationWidget:L414; `widgets/workspace/dashboard_card.py` DashboardCard:L19 | `widgets/workspace/navigation.py` external_rtf_paths:L34, NavigationTree:L48, DashboardNavigationButton:L314, NavigationWidget:L410; `widgets/workspace/dashboard_card.py` DashboardCard:L19 | `widgets/workspace/navigation.py` external_pdf_paths:L37, NavigationTree:L51, DashboardNavigationButton:L317, NavigationWidget:L414; `widgets/workspace/dashboard_card.py` DashboardCard:L19 | IMPLEMENTED / UNVERIFIED | Retain tree and card drag mechanisms | Drag PDF from tree and card into folder; cancel drag; verify disk | Source only |
| F04: Tree activation and keyboard selection | `widgets/workspace/navigation.py` external_markdown_paths:L37, NavigationTree:L51, DashboardNavigationButton:L317, NavigationWidget:L414 | `widgets/workspace/navigation.py` external_rtf_paths:L34, NavigationTree:L48, DashboardNavigationButton:L314, NavigationWidget:L410 | `widgets/workspace/navigation.py` external_pdf_paths:L37, NavigationTree:L51, DashboardNavigationButton:L317, NavigationWidget:L414 | IMPLEMENTED / UNVERIFIED | Retain tree events and connect PDF opening | Click/double click, Ctrl+Up/Down, select from Dashboard | Source only |
| F05: Separate folder Dashboard | `widgets/workspace/folder_dashboard.py` FolderDashboard:L38 | `widgets/workspace/folder_dashboard.py` FolderDashboard:L38 | `widgets/workspace/folder_dashboard.py` FolderDashboard:L38 | IMPLEMENTED / UNVERIFIED | Reuse distinct folder page; PDF import instead of new editable file | Open nested folder, search, sort, import and return | Source only |
| F06: Root Dashboard controls | `widgets/workspace/dashboard.py` FlowLayout:L44, CurrentPageStack:L160, DashboardWidget:L286 | `widgets/workspace/dashboard.py` FlowLayout:L44, CurrentPageStack:L160, DashboardWidget:L286 | `widgets/workspace/dashboard.py` FlowLayout:L44, CurrentPageStack:L160, DashboardWidget:L286 | IMPLEMENTED / UNVERIFIED | Direct Dashboard controls with PDF actions | Exercise sort directions, search, Grid/List, refresh | Source only |
| F07: Incremental card updates | `widgets/workspace/dashboard.py` FlowLayout:L44, CurrentPageStack:L160, DashboardWidget:L286; `widgets/workspace/dashboard_card.py` DashboardCard:L19 | `widgets/workspace/dashboard.py` FlowLayout:L44, CurrentPageStack:L160, DashboardWidget:L286; `widgets/workspace/dashboard_card.py` DashboardCard:L19 | `widgets/workspace/dashboard.py` FlowLayout:L44, CurrentPageStack:L160, DashboardWidget:L286; `widgets/workspace/dashboard_card.py` DashboardCard:L19 | IMPLEMENTED / UNVERIFIED | Retain card maintenance, adapt actions | Add/remove/rename PDF externally; observe retained selection and cards | Source only |
| F08: Workspace-specific state | `models/module_state_store.py` ModuleStateStore:L24; `services/project_registry.py` ProjectRecord:L28, ProjectRegistry:L35 | `models/document_state_store.py` DocumentStateStore:L24; `services/project_registry.py` ProjectRecord:L28, ProjectRegistry:L35 | `models/module_state_store.py` ModuleStateStore:L24; `services/project_registry.py` ProjectRecord:L28, ProjectRegistry:L35 | IMPLEMENTED / UNVERIFIED | Registry state and restore selected file/folder | Switch twice and restart; verify independent states | Registry persistence test only |
| F09: Application navigation history | `widgets/window_parts/navigation_history.py` NavigationHistoryMixin:L13 | `widgets/window_parts/navigation_history.py` NavigationHistoryMixin:L13 | `widgets/window_parts/navigation_history.py` NavigationHistoryMixin:L13 | IMPLEMENTED / UNVERIFIED | Adapt history and separate PDF history; forward added | Traverse Dashboard/folder/PDF backwards/forwards without changing PDF history | Source only |
| F10: Context tabs and close/rebind | `widgets/window_parts/document_tabs.py` DocumentTabsMixin:L15 | `widgets/window_parts/document_tabs.py` DocumentTabsMixin:L15 | `widgets/window_parts/document_tabs.py` DocumentTabsMixin:L15 | IMPLEMENTED / UNVERIFIED | Direct tab mixin; one original reader with per-tab view state | Open folder and file tabs; close, switch, rename and disable tabs | Source only |
| F11: Complete shell commands and shortcuts | `widgets/main_window.py` MainWindow:L89; `widgets/workspace/navigation.py` external_markdown_paths:L37, NavigationTree:L51, DashboardNavigationButton:L317, NavigationWidget:L414 | `widgets/main_window.py` MainWindow:L77; `widgets/workspace/navigation.py` external_rtf_paths:L34, NavigationTree:L48, DashboardNavigationButton:L314, NavigationWidget:L410 | `app.py` config_locations:L36, ReaderWindow:L47, run:L575 | DIFFERENT / NEEDS DECISION | Desk commands plus PDF commands; collisions and complete coverage not reconciled | Compare every menu/action/shortcut and test keyboard focus | Source only; full inventory comparison outstanding |
| F12: Shortcuts dialog inventory | `widgets/dialogs/shortcuts_dialog.py` _shortcut_tokens:L38, _shortcut_query_matches:L46, ShortcutsDialog:L54 | `widgets/dialogs/shortcuts_dialog.py` _shortcut_tokens:L38, _shortcut_query_matches:L46, ShortcutsDialog:L54 | `app.py` config_locations:L36, ReaderWindow:L47, run:L575 | DIFFERENT / NEEDS DECISION | Generate dialog from integrated actions rather than exact Desk catalog | Compare every menu, context shortcut and ribbon command to dialog | Source only; completeness unverified |
| F13: File/folder actions and collisions | `controllers/file_actions.py` FileActionsController:L44; `services/file_io.py` UnsupportedFileError:L19, FileTooLargeError:L23, FileStateChangedError:L27, FileState:L32, FileSnapshot:L53, absolute_user_path:L60 | `controllers/file_actions.py` FileActionsController:L45; `services/file_io.py` UnsupportedFileError:L19, FileTooLargeError:L23, FileStateChangedError:L27, FileState:L32, FileSnapshot:L53, absolute_user_path:L60 | `controllers/file_actions.py` FileActionsController:L43; `services/file_io.py` UnsupportedFileError:L19, FileTooLargeError:L23, FileStateChangedError:L27, FileState:L32, FileSnapshot:L53, absolute_user_path:L60 | DIFFERENT / NEEDS DECISION | PDF byte operations; adapted controller; cross-device moves may fail safely | Race, cancel/replace import, duplicate, rename, move, delete; multi-window tests | Exclusive install and byte read tests pass; controller not exercised |
| F14: Complete reader Properties | `widgets/main_window.py` MainWindow:L89; `controllers/file_actions.py` FileActionsController:L44 | `widgets/main_window.py` MainWindow:L77; `controllers/file_actions.py` FileActionsController:L45 | `app.py` config_locations:L36, ReaderWindow:L47, run:L575 | IMPLEMENTED / UNVERIFIED | Reuse original PDF properties for target where possible | Compare managed-card, tree, active PDF Properties including metadata | Source only |
| F15: Scanner policy | `services/module_scanner.py` ScanCancelled:L44, ScanSnapshot:L49, ModuleScanner:L59; `services/filesystem_watcher.py` _ScanThread:L32, FilesystemWatcher:L67 | `services/document_scanner.py` ScanCancelled:L44, ScanSnapshot:L49, DocumentScanner:L59; `services/filesystem_watcher.py` _ScanThread:L32, FilesystemWatcher:L67 | `services/module_scanner.py` ScanCancelled:L44, ScanSnapshot:L49, ModuleScanner:L59; `services/filesystem_watcher.py` _ScanThread:L32, FilesystemWatcher:L67 | IMPLEMENTED / UNVERIFIED | Retain scanner/watcher, change extension and ignore identity | Scan nested/ignored folders; cancel; changes while switching | Pure scan, cancellation and missing-root tests pass; Qt watcher untested |
| F16: Incremental repository | `models/module_repository.py` ModuleRepository:L30 | `models/document_repository.py` DocumentRepository:L30 | `models/module_repository.py` ModuleRepository:L30 | IMPLEMENTED / UNVERIFIED | Retain repository and incremental signals | Scan add/remove/rename; verify selection reconciliation | Source only |
| F17: Ribbon and command surface | `widgets/shell_ribbon.py` ShellRibbon:L19; `widgets/main_window.py` MainWindow:L89 | `widgets/shell_ribbon.py` RibbonScrollArea:L24, ShellRibbon:L67; `widgets/main_window.py` MainWindow:L77 | `widgets/shell_ribbon.py` ShellRibbon:L19; `app.py` config_locations:L36, ReaderWindow:L47, run:L575 | DIFFERENT / NEEDS DECISION | Maqarony renderer and PDF-specific grouping; Riqatony renderer differences unresolved | Compare groups, menus, icons, collapse, width and keyboard | Source only; precise visual/command parity unverified |
| F18: Approved appearance only | `widgets/theme.py` apply_theme:L8, effective_scheme:L56; `widgets/main_window.py` MainWindow:L89 | `widgets/theme.py` apply_theme:L8, effective_scheme:L58; `widgets/main_window.py` MainWindow:L77 | `app.py` config_locations:L36, ReaderWindow:L47, run:L575; `reader/appearance.py` configure_theme_root:L15, retro_theme_resources:L20, restore_original_window_appearance:L36, apply_retro_theme:L58, apply_linspectacles_theme:L141, _theme_standard_button_icons:L176 | DIFFERENT / NEEDS DECISION | Expose Orchid/Atelier labels with original PortaPad palettes; legacy reader assets/source remain | Compare approved themes and inspect all appearance entry points | Approved palette/artwork unavailable; not full source purge |
| F19: Native QA | `qa` | `qa` | `qa/` | MISSING | Source unit tests and manifest; native gate not run | Fedora native startup, every interactive path, shutdown and crash logs | Seven pure tests; PyQt6 unavailable |
| F20: Context-tab cancellation | `widgets/window_parts/document_tabs.py` DocumentTabsMixin:L15 | `widgets/window_parts/document_tabs.py` DocumentTabsMixin:L15 | `widgets/window_parts/document_tabs.py` DocumentTabsMixin:L15 | IMPLEMENTED / UNVERIFIED | Port tab mixin; read-only close workflow adapted | Cancel close/disable where prompted, confirm previous active context | Source only; suspected old issue not reproduced |
| F21: External PDF session survival | `widgets/main_window.py` MainWindow:L89; `widgets/window_parts/document_tabs.py` DocumentTabsMixin:L15 | `widgets/main_window.py` MainWindow:L77; `widgets/window_parts/document_tabs.py` DocumentTabsMixin:L15 | `app.py` config_locations:L36, ReaderWindow:L47, run:L575 | DIFFERENT / NEEDS DECISION | External tab/model and view state kept, not distinct live native reader sessions | Open external PDF, switch workspace and return; compare tabs and page | Source only; session fidelity not established |
| A01: Native PDF reader and ownership | `widgets/main_window.py` MainWindow:L89 | `widgets/main_window.py` MainWindow:L77 | `reader/portapad.py` register_window:L161, display_file_name:L169, app_dialog_title:L178, show_message:L185, confirm_message:L196, platform_config_locations:L210; `app.py` config_locations:L36, ReaderWindow:L47, run:L575 | IMPLEMENTED / UNVERIFIED | Subclass original PortaPad window; QtPdf, print, Contents, join retained | Open valid/corrupt/password PDF; print, join, zoom/fit, navigation and exit | Vendor source integrity; runtime not run |
| A02: PDF thumbnails | `widgets/workspace/dashboard_card.py` DashboardCard:L19 | `widgets/workspace/dashboard_card.py` DashboardCard:L19 | `widgets/workspace/dashboard_card.py` DashboardCard:L19 | MISSING | No dedicated PDF thumbnail renderer integrated | Open Dashboard of PDFs, verify real page thumbnails | Absent |
| A03: Editing-only commands | `widgets/main_window.py` MainWindow:L89; `widgets/shell_ribbon.py` ShellRibbon:L19 | `widgets/main_window.py` MainWindow:L77; `widgets/shell_ribbon.py` RibbonScrollArea:L24, ShellRibbon:L67 | `app.py` config_locations:L36, ReaderWindow:L47, run:L575; `widgets/shell_ribbon.py` ShellRibbon:L19 | DIFFERENT / NEEDS DECISION | No Markdown/RTF editing, blank PDF, dirty-editor policies; PDF analogues import/duplicate | Review every exclusion and obtain explicit approval | No approved exception IDs |
| A04: Multi-window, external changes, shutdown | `services/open_document_monitor.py` OpenDocumentMonitor:L24; `widgets/main_window.py` MainWindow:L89 | `services/open_document_monitor.py` OpenDocumentMonitor:L24; `widgets/main_window.py` MainWindow:L77 | `services/open_document_monitor.py` OpenDocumentMonitor:L24; `app.py` config_locations:L36, ReaderWindow:L47, run:L575 | IMPLEMENTED / UNVERIFIED | Port monitoring; original reader ownership; separate windows | Two windows open same file, external modify/remove, switch and exit | Source only |
| A05: Identity, help, packaging | `widgets/main_window.py` MainWindow:L89 | `widgets/main_window.py` MainWindow:L77 | `app.py` config_locations:L36, ReaderWindow:L47, run:L575; `README.md` (not located); `suite-pythoine-component.json` (not located) | DIFFERENT / NEEDS DECISION | New source identity, original PDF reader manual, not full Desk manual; repository unset | Strict Universal metadata, About, documentation, native packaging | --version passed; metadata blocked; no packaging |
| A06: Accessibility, geometry, focus, exact UI quality | `widgets/main_window.py` MainWindow:L89; `widgets/theme.py` apply_theme:L8, effective_scheme:L56 | `widgets/main_window.py` MainWindow:L77; `widgets/theme.py` apply_theme:L8, effective_scheme:L58 | `app.py` config_locations:L36, ReaderWindow:L47, run:L575; `widgets` | DIFFERENT / NEEDS DECISION | Source-derived components integrated; no pixel or accessibility acceptance | Compare both reference apps at multiple DPI/widths and keyboard-only navigation | Native test unavailable |

## Open decisions and gaps

MaqaronyDesk is the primary shell source because it contains the applicable import/drop implementation. The full bidirectional Desk method and command inventory was not completed. RiqatonyDesk Ribbon layout and other non-identical behaviours require explicit decisions. The exact approved PortaDesk logo/palette, 0.0.2 native lineage, and 0.1.4 source are absent from the supplied archive. The previous implementation is intentionally not reused. The full pre-implementation approval ledger was not delivered before integration; this is a disclosed process deviation. No parity rows are marked MATCHED & VERIFIED.


## 2.0.3 independent scalability experiment

QTableView + QAbstractTableModel on root and folder Dashboard; metadata rows, debounced filtering/sorting, nested-folder option, selected-row context actions, double-click/Enter open and internal move drag via original controller.

List/Grid card parity deliberately superseded by requested experiment; no card inventory in either view. Root and folder page actions retained, original sidebar remains eager but insertion optimized. Native parity and screenshot correction remain unverified. See VALIDATION.md.


## 2.0.4 — User-selectable card-free Dashboard layouts

User accepted both independent presentation experiments and requested choice or combination. F05/F06: root Summary Only, Document Table or Summary + Document Table; folder Summary Only or Document Table independently. F07: per-document cards remain deliberately removed; bounded recent list and metadata model replace cards. Settings → App Dashboard contains exclusive checked choices for both contexts, persisted in application configuration. Default combined root and table folder. No change to sidebar/scanner/watcher/PDF engine or native appearance. F19 still requires native Qt acceptance; 17 source/dependency-free checks passed. The supplied 2.0.1 runtime error log confirms the `_update_window_title` defect already corrected in 2.0.2 and 2.0.3; fix retained.


## 2.0.5 corrective
# PortaDesk 2.0.5 — shell and lifecycle corrective

Parent: exact PortaDesk 2.0.4 source SHA-256 `6b5c5626947797dcc86c0c0d146169d0bd190a61f2d120a22f3b027060e7fe27`.

## Scope
- Folder Dashboard fixed to the model-backed table; retire the obsolete preference. Root Dashboard retains all three modes.
- PDF controls below the reader; escaped Desk-style display name and path header.
- Shared vertical splitter for library tree and native PDF Contents, horizontal splitter for reader width. Independent visibility, retained left/right choice, remembered Contents fraction.
- Library naming in live menus, dialogs, status and new default folder; preserve configuration keys, existing paths and historical documentation.
- File/Navigate/View menu regrouping; Libraries submenu includes New Window; Show Sidebar in View; no inline shortcut hints in action labels. Existing PDF-focus C/W/P/G and arrow handlers retained.
- Original MaqaronyDesk About and Closing dialogs adapted with correct identity and actual config directory. Repository link omitted because no URL supplied.
- Visible loading indicator, scan completion/failure cleanup, saved window geometry, staged close and scanner timeout recovery. Normal Qt shutdown retained rather than original Desk hard process exit.

## Validation
- Python compilation: PASS.
- 24 dependency-free tests: PASS (17 existing, with superseded layout/menu expectations updated; 7 new source-contract tests).
- 5,000 synthetic PDF metadata records: PASS (not a live GUI benchmark).
- `python main.py --version`: PortaDesk 2.0.5.
- Runtime PyQt6/QtPdf unavailable: no native launch, splitter drag, keyboard dispatch, modal close, scanner timeout or actual large-library GUI tests performed. Static assertions do not establish interactive correctness.
- PDF join engine, repository, file-I/O helpers, original artwork and document table rendering unchanged. Reader source changes limited to action labels and diagnostic branding. Scanner change limited to public error wording; watcher modified for recovery.

Payload diff excluding release evidence: {'added': 3, 'modified': 20, 'removed': 0, 'unchanged': 50}.

## Decisions and outstanding work
Menu arrangement is a proposed regrouping, not independently accepted. Contents is below the library tree, moves with the sidebar; C/W/P are PDF-view scoped to avoid search-field conflicts. Existing configuration namespace and registered paths preserved. New default library folder name used only where old default does not exist. Original historical PortaPad manual not rewritten. Canonical repository remains unset. Native acceptance outstanding.


## 2.0.6 Help and AppMenu corrective

# PortaDesk 2.0.6 — Help and AppMenu corrective

Parent: exact `PortaDesk-2.0.5-source.zip` SHA-256 `b098c066e3554c0e96b413999a0793f3ca378739cddd8227c6511891887f1b4f`.

## Implemented
- Documentation/F1 opens root public README using host association, no candidate message or inherited PDF manual invocation. Identical package docs copy for frozen resources; immutable bundle README copied to a content-addressed persistent cache before launch. Missing source or failed launch produces an actionable warning. Windows/macOS use Qt desktop services; Linux uses existing DesktopLauncher. No native launcher test performed.
- Help command order follows both supplied original Desk references: Documentation; Quick Tour and Keyboard Shortcuts; GitHub Repository and Raise an Issue; About. The last two network actions are explicitly disabled with explanatory tooltips because repository identity is null, not guessed. Quick Tour adapted directly from MaqaronyDesk 1.1.5 wizard, with PDF-specific content, Shift+F1, first startup scheduling and persisted opt-out. Keyboard Shortcuts existing recursive live inventory retained; reopening hidden dialog now shows it.
- AppMenu: File groups library management, creation/import/open/close, file actions, PDF tools and exit. Navigate groups library browsing, page movement, PDF history and context tabs. View groups display modes, visible panels and zoom; Focused Mode moved from Settings. Settings retains persistent preferences only. Ribbon command grouping aligned with the new menu structure; no new icon or theme assets. Existing QAction callbacks and keyboard assignments retained.
- Root README version only; PDF reader, workspace engine, configuration namespace, assets, prior Dashboard/layout and scanner lifecycle unchanged. The historical manual remains bundled but no longer targeted by Help.

## Evidence
- 29/29 dependency-free tests passed (24 previous, five new; one superseded menu-order assertion updated).
- Python syntax compilation passed; main.py --version reports PortaDesk 2.0.6.
- README resolution, packaged fallback, missing-file error and byte-identical cache persistence tested without Qt.
- Native Qt/PDF, modal wizard behavior, host launch, actual menu rendering and keyboard dispatch not tested: PyQt6 is unavailable. No claim of complete interactive Help parity. Repository and issue actions remain disabled pending canonical URL. Root README is the existing brief candidate description, not a comprehensive user manual.
- Payload diff excluding release evidence: {'unchanged': 67, 'modified': 6, 'added': 4}.

## Decisions
Menu regrouping is a proposed implementation, not previously approved exact ordering. Startup Quick Tour uses the original Desk default (shown unless the user opts out); no configuration migration. Root README preferred over old manual at user request. No changes to the PDF reader implementation.


## 2.0.8 appearance corrective (2.0.7 appearance rejected)

# PortaDesk 2.0.8 — Appearance corrective

Status: source candidate; native visual acceptance outstanding.

Parent: `PortaDesk-2.0.6-source.zip` SHA-256 `33518d49e22a415a10ff0b62aa1138ce3fadbcd9526c36c172ce9a75cc809c5b`. The rejected 2.0.7 appearance is not the baseline. Its theme preference/menu wiring is selectively reused, with styling replaced. Appearance reference: `PortaDesk-0.1.3-source(1).zip` SHA-256 `7b6717851176657f2e3704279d730b146ba4f75280a488eef910387aef59b931`; `portadesk/app.py`, `_apply_desk_style`, `_make_ribbon`, `_make_workspace_sidebar`, `_make_dashboard`.

## Changes
- Exact 0.1.3 Light/Dark colour tuples and accent colours; self-contained flat control stylesheet plus adapted original Desk-specific rules. No forced Fusion style; native style primitives remain underneath explicit control styling. No retro/Breeze/LinSpectacles assets or theme implementation imported.
- Ribbon uses individual QAction-backed text buttons, original 9/5 px margins and 7 px spacing. Horizontal overflow accommodates the current full command inventory; tabs, action groups and collapse behavior retained. Ribbon and document tabs sit beside the full-height adjustable sidebar, above the content stack. Sidebar position indexing updated accordingly.
- Sidebar uses original 9/10/9/9 margins, small heading, no folder icons, reduced indentation and borderless tree. Native branch primitives retained; exact original branch drawing not asserted.
- Dashboard uses 26/24 px margins, 14 px spacing, original eyebrow and 24 px title hierarchy, library name heading, flat primary action, subdued metadata. New table styled in the original palette with 30 px alternating rows and no heavy gridlines. Recent list hidden when empty and height limited to actual rows. All three root modes and folder table-only mode remain.
- Global controls styled for flat buttons, inputs, menus, headers, scrollbars, tabs and dialogs. PDF page rendering and reader source untouched.

## Validation
- 36/36 dependency-free tests passed (`python -m unittest discover -s qa -v`); includes original 5,000-file metadata regression, preference persistence, source-level stylesheet scope, Ribbon geometry, layout wiring and card-free checks.
- Python compilation passed; `python main.py --version` prints `PortaDesk 2.0.8`.
- Exact unchanged Ribbon action inventory verified via AST comparison against 2.0.6.
- Reader, models, file-action controllers, artwork and existing scanner/watcher files byte-identical to 2.0.6. Root README version-only.
- Payload counts (excluding manifest, provenance, ledger, validation): {'unchanged': 67, 'modified': 10, 'added': 2}.

## Limitations and decisions
- PyQt6 unavailable: no GUI render or live theme-switch test was performed. Source-derived fidelity is not proof of pixel parity. Verify both themes, toolbar overflow, menu arrows, dialogs, sidebar positions, Focused Mode, PDF controls and table scrolling on native Qt.
- New card-free tables have no original 0.1.3 counterpart; their styling is an adaptation. Sidebar is still the 2.x tree with adjustable Contents; old dock and card layout were not reinstated. Current complete Ribbon command list is preserved rather than reducing it to the shorter historical one.
- Light default, persisted Light/Dark only. Native operating-system window decorations/global menu may retain host styling. Repository URL remains unset as before.


# PortaDesk 2.0.9 — Table sorting, identity and sidebar corrective

Parent: `PortaDesk-2.0.8-source.zip` SHA-256 `2b5e7f72e1bf66fd8c66b868018c721e63a2be5f2ab80c160af3107683723c74`.
Phase 1 logo reference: `PortaDesk-0.1.3-source(1).zip` SHA-256 `7b6717851176657f2e3704279d730b146ba4f75280a488eef910387aef59b931`.

## Changes
- All four document table headers (Name, Folder, Size, Modified) are clickable in root and folder Dashboards, alternating ascending/descending. The existing dropdown remains synchronized, including the creation-time option. Sorts use metadata, not formatted size/date text; stable path tie-breaker. Root sort preference uses existing per-library persistence; folder sort is local to its panel.
- Canonical repository `https://github.com/pythoine/portadesk` in constants, component metadata, Help actions, About and README. Issue URL derived as `/issues`. No remote availability assertion.
- Original Phase 1 logo copied without modification into the declared app icon path; application and window icons resolve this resource, as does About. Logo SHA-256 `d29427d7aea56a1887cbc19b507a85a6e50ce3e683afcdf2f974262f3bb6ba34`. Inherited vendor PDF reader assets unchanged.
- Explicit 240 logical pixel minimum width on the shared sidebar (both sides and Contents-only mode); 420 pixel content minimum, using existing restoration intent. Saved undersized widths clamp to floor. Explicit hide and Focused Mode remain available. Vertical Contents divider is unchanged.

## Validation
- 43/43 dependency-free tests passed, including 7 new sort/identity/sidebar tests. Python compileall and dependency-independent `--version` passed.
- Phase 1 icon verified byte-identical. Reader, model, file-action and appearance stylesheet files byte-identical to 2.0.8.
- Payload diff (excluding manifest, provenance, validation and ledger): {'unchanged': 69, 'modified': 10, 'added': 1}; no removals.
- Fresh extracted release checks performed during packaging (manifest, tests, version and ZIP integrity).

## Decisions and limitations
- Chose 240 px minimum (user did not specify exact width). Existing dropdown kept rather than removing an existing control; root sort persisted using existing settings. README edits limited to version, canonical repository and accurate original appearance/logo lineage. No other layout or theme changes.
- PyQt6 is unavailable in this environment. Native header click/arrow rendering, drag resizing, hide/restore, menu launch and window/icon appearance must be tested on the user's Qt desktop. No AppImage or Portable build was executed. The supplied URL is authoritative, not independently checked online. No claim of complete parity or native acceptance.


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
