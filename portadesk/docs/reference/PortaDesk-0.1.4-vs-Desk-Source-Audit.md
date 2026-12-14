# PortaDesk 0.1.4 versus MaqaronyDesk 1.1.5 and RiqatonyDesk 1.0.0

**Read-only forensic source comparison — 2026-12-10**

## Source authority and limits

Audited the actual archives:
- `PortaDesk-0.1.4-source.zip` (`portadesk/app.py`, `desk/*`, `workspace.py`, reader vendor code, QA and README).
- `MaqaronyDesk-1.1.5-source.zip` (principally `widgets/workspace`, `widgets/window_parts`, `widgets/dialogs/projects_dialog.py`, `services/project_registry.py`, `services/module_scanner.py`, `models/module_repository.py`, `controllers/file_actions.py`, and `widgets/main_window.py`).
- `RiqatonyDesk-1.0.0-source.zip` (matching shared family components).

This audit is of **implementation presence and source-level wiring**, not visual acceptance or live Qt behaviour. No Fedora GUI execution was performed. Statements about potential runtime impact are differentiated from confirmed absence of code. The previously reported 82 passing tests cover source logic; native Qt cases were not run.

## Overall conclusion

PortaDesk has genuine workspace registration, scanner/repository, filesystem tree, Dashboard/Grid/List, file-action services, PDF tab state, Orchid/Atelier choices and bounded QtPdf thumbnail code. It is **not** a feature-converged Desk application. The root cause is a sequence of truncated ports: the assistant copied the *idea* of Desk components into an approximately 2,000-line PortaDesk main-window class rather than first inventorying and porting the Desk interaction contracts. The frozen Portapad reader does not require the missing workspace features to be absent.

### F01 — Workspace registry: labels/relink/state omitted (HIGH, originated 0.1.0)

**Desk:** `services/project_registry.py:15–24, 28–35, 174–231, 251–268` uses stable project IDs, labels, relink and per-project state. `widgets/dialogs/projects_dialog.py:61–76, 162–198` offers Rename Label and Relink Folder.

**PortaDesk:** `desk/widgets/workspace_manager_dialog.py:34–49, 93–140` exposes Register/Open/Remove/Refresh/Close; `workspace.py` registers paths rather than comparable project records. The two management commands were never wired. Result: missing friendly names, recovery of moved workspaces and per-workspace UI continuity.

### F02 — Sidebar composition departed from Desk contract (HIGH, 0.1.1)

**Desk:** `widgets/workspace/navigation.py:456–536` builds **My Workspace → persistent Dashboard button → Expand All/Collapse All → loading indicator → native tree → bottom Refresh**.

**PortaDesk:** `app.py:543–577` builds **YOUR WORKSPACES → selector → Open/Refresh → tree → count**. No dedicated Dashboard button or Expand/Collapse controls. These are not cosmetic differences: they remove frequent actions from their agreed locations.

### F03 — Native tree drag **source** was never implemented (HIGH, 0.1.3)

**Desk:** `widgets/workspace/navigation.py:51–316, 501–525` uses a `NavigationTree` subclass, `mimeData`, `startDrag`, drag/drop mode, target highlighting, and managed/internal move signals.

**PortaDesk:** `app.py:558–573, 1328–1397` installs an event filter on a plain `QTreeWidget` viewport to *receive* URL drops. There is no tree `setDragEnabled(True)`, `mimeData`, `startDrag` or `QDrag` source implementation; `PdfCard`/`PdfListRow` (`app.py:69–140`) likewise contain no drag-source handlers. Hence external file URL drops may work, but the advertised drag of a managed PDF **from PortaDesk's own tree/card** onto folders is not implemented. This is a feature gap, not a native-test uncertainty.

### F04 — Sidebar activation/selection behaviour incomplete (MEDIUM, 0.1.1)

**Desk:** `widgets/workspace/navigation.py:556–586, 832–875` handles click, activation and keyboard navigation, including adjacent-file movement.

**PortaDesk:** `app.py:558–573, 926–959` wires double-click and selection changes; selecting a folder opens its view **only when Dashboard is already visible**, and a selected PDF is not opened by a single click. No Ctrl+Up/Ctrl+Down adjacent-file navigation command.

### F05 — Folder Dashboard reduced to root Dashboard reconfiguration (HIGH, 0.1.1)

**Desk:** dedicated `widgets/workspace/folder_dashboard.py:38–76, 76–187` offers folder path, New File, New Folder, Open Externally, Rename Folder, Delete Folder, scoped search, subfolder toggle and contextual drag/drop.

**PortaDesk:** `app.py:579–652, 981–1110` reuses one general Dashboard, changes its heading, breadcrumbs, filter and cards. Rename/remove-folder exist only through a tree context menu (`app.py:959–979`); no prominent contextual folder action row. It does not reproduce the separate folder-page workflow. Blank PDF creation is **intentionally outside PortaDesk scope**; the equivalent safe folder actions and PDF import controls are the legitimate parity targets.

### F06 — Root Dashboard controls incomplete (HIGH, 0.1.4)

**Desk:** `widgets/workspace/dashboard.py:286–343, 344–511` has search, New File/New Folder, Refresh, Grid/List and Sort (Title A–Z, Title Z–A, Last Created, Last Modified). `widgets/main_window.py:1350–1398` restores per-workspace view/sort/search.

**PortaDesk:** `app.py:579–652, 1063–1110` has search, Open Workspace, Import PDF, Grid/List and optional recursive scope. **No Dashboard sorting**, no persistent per-workspace search/view, no root Dashboard New Folder or Refresh button (they exist elsewhere). PDF creation is intentionally unavailable and should not be counted as a defect by itself.

### F07 — Dashboard cards rebuilt rather than incrementally maintained (MEDIUM, 0.1.4)

**Desk:** `widgets/workspace/dashboard.py:308–343, 543–735, 793–980` keeps persistent path-keyed cards, batches/debounces search and updates individual cards on repository signals. `widgets/workspace/dashboard_card.py` includes selection and mouse-drag initiation.

**PortaDesk:** `app.py:1063–1110` resets thumbnail generation, calls `deleteLater()` for every visible card, and constructs up to 180 fresh widgets after search changes or scan refresh. Cards have only Open buttons and context-menu callbacks; no card selection or drag-source behaviour. That is a structural source-level difference and a plausible UI-performance/preview-churn risk, **not a measured slowdown**.

### F08 — Workspace-specific state omitted (HIGH, 0.1.0–0.1.4)

**Desk:** `services/project_registry.py:15–24` records collapsed folders, Dashboard query/sort/view and last folder/file. `widgets/main_window.py:1350–1406` restores/saves these per active workspace.

**PortaDesk:** `desk/layout_settings.py:17–26` stores global sidebar/tabs/gallery/geometry. `app.py:878–924` retains expanded nodes during one refresh only; `app.py:711–733` resets the active document on workspace switch; `app.py:1891–1898` returns to workspace root. There is no comparable per-workspace restoration after switching/restarting. The current single-reader design does not justify omitting metadata state.

### F09 — Application-level navigation history missing (HIGH, 0.1.2)

**Desk:** `widgets/window_parts/navigation_history.py:13–81` maintains bounded back-navigation across Dashboard, folders and documents.

**PortaDesk:** `app.py:516–521` exposes inherited Portapad `back_action`/`forward_action` operating on *PDF page* navigation. No PortaDesk history tokens for Dashboard/folders/PDFs. These are different domains; advertising a Navigate tab does not deliver Desk navigation history.

### F10 — Dashboard/folder context tabs missing (HIGH, 0.1.2)

**Desk:** `widgets/window_parts/document_tabs.py:57–85, 115–162, 184–214` represents Dashboard/folder context as temporary navigation tabs alongside document tabs, with context-aware close/open flows.

**PortaDesk:** `app.py:376–387, 1403–1740` stores only PDF pathname tabs and changes `QStackedWidget` to Dashboard without creating a Dashboard/folder tab. Tabs Disabled uses one shared reader (a deliberate protective architecture decision), but even under Tabs Enabled the Desk context-tab semantics were not ported.

### F11 — Incomplete shell shortcuts and command coverage (MEDIUM)

**Desk:** `widgets/main_window.py` and `widgets/window_parts/layout_controls.py` provide Shift+F9 sidebar-side toggle, F11 Full Screen, contextual F2, Ctrl+Up/Down adjacent file, direct Grid/List toggle, and import/external-file shortcuts.

**PortaDesk:** `app.py:450–468` creates only F9/F10/Ctrl+Tab/Ctrl+Shift+Tab as Desk shortcuts; other ad hoc QActions provide Dashboard and Refresh. There is no Desk Shift+F9, F11, adjacent file or Gallery-toggle shortcut; `F2` comes from the **inherited reader active-file rename** rather than dispatching to the selected tree item. File/header setting is not the same as full Desk command parity.

**Correction to the short-form audit:** An inherited **Status Bar** checkable action DOES exist in Portapad (`vendor/portapad/portapad.py:1867–1870, 2084–2086`) and persists its state. What is missing is the Desk-specific shortcut and Configure-level arrangement, **not** the status feature itself.

### F12 — Keyboard Shortcuts dialog inventories only inherited PDF commands (HIGH)

**Desk:** the corresponding dialog inventories live Desk actions, including workspace/navigation/layout actions.

**PortaDesk:** `vendor/portapad/portapad.py:3136–3184` hard-codes File/Navigate/View/Help groups of Portapad actions. It does not include the PortaDesk-created Dashboard, workspace, scan/import, sidebar, Focused Mode or document-tab actions. Thus Help → Keyboard Shortcuts is incomplete for this application.

### F13 — PDF file actions are present but not fully converged (MEDIUM, 0.1.3)

**Desk:** `controllers/file_actions.py:230–338, 1013–1051` presents import collision choices Replace / Keep Both / Skip, and uses context-sensitive target operations; other editor-specific dirty-document operations are intentionally irrelevant to read-only PDF.

**PortaDesk:** `desk/file_actions.py` uses strict no-clobber copy semantics (safer default) and `app.py:1126–1175` summarizes conflicts after the batch; there is no interactive collision-resolution workflow. This is a **parity difference requiring a policy decision**, not permission to auto-enable overwrites. PortaDesk does include rename, duplicate, move, delete and safe empty-folder actions through context menus.

### F14 — `Properties` on managed card is less complete than existing reader properties (MEDIUM)

**Portapad:** `vendor/portapad/portapad.py:2935–2990` has a dedicated PDF Properties dialog with file/document fields.

**PortaDesk:** the tree/card menu uses `app.py:1203–1211`, a compact QMessageBox containing filename, path, size and modified time instead of invoking the original detailed PDF Properties UI. The inherited active-reader `F4` remains available, so this is inconsistent entry-point parity, not total loss of Properties.

### F15 — Scanner is not a full port of Desk policy (LOW/MEDIUM, 0.1.1)

**Desk:** `services/module_scanner.py:19–41, 59–87, 177–210` implements ignored build/cache directories plus `.mepynamu-ignore`; RiqatonyDesk has a counterpart.

**PortaDesk:** `desk/workspace_scanner.py:41–107` traverses every non-symlink subfolder (up to 5,000 inventory entries) and has no workspace ignore-file parser or equivalent directory policy. A PDF-specific ignore policy must be designed rather than copying Markdown ignore paths uncritically; the missing configurability is genuine.

### F16 — Repository has no incremental signals and selection reconciliation is weaker (MEDIUM, 0.1.1)

**Desk:** `models/module_repository.py`/`document_repository.py` are QObject models with add/remove/change/path-changed/reset signals, feeding navigation and persistent Dashboard cards.

**PortaDesk:** `desk/document_repository.py:1–39` replaces the complete snapshot dictionary on scan acceptance and returns path-set differences. `app.py:838–924` then rebuilds the tree, restoring only expanded folders and the tracked folder selection, not necessarily the highlighted document. `app.py:1063–1110` rebuilds all cards. This omits the Desk incremental view-update contract.

### F17 — Ribbon and command surface is a prototype rather than Desk parity (MEDIUM)

**Desk:** `widgets/shell_ribbon.py` plus `widgets/main_window.py` construct grouped, icon-supported command surfaces and align commands across AppMenu and Ribbon.

**PortaDesk:** `app.py:493–542` creates a 105px `QTabWidget` with text-only buttons for File/Navigate/View/Configure/Help. It presents a useful subset of PDF commands, but does not reproduce grouped command geometry, icon use, full contextual actions or the Desk-level configuration organisation. PDF-specific restructuring is appropriate; using a plain set of buttons and calling it Desk convergence is not.

### F18 — Appearance migration is only a *surface* removal, not a source-level purge (MEDIUM, 0.1.4)

**User requirement:** only Orchid and Atelier; old theme machinery removed rather than hidden.

**PortaDesk:** `app.py:141–298` overrides active theme painting and deletes 42 legacy theme-resource files, but `app.py:266–283` still **hides/disables** inherited `retro_theme_action`, renames the inherited Light/Dark actions, and retains two menu entry points; the vendor reader still contains its old appearance code. Thus the active choice set is only Orchid/Atelier, but the historic machinery has not actually been eliminated. This conflicts with the purging goal unless an explicit exception is accepted for immutable upstream vendored code.

### F19 — QA did not establish Desk behaviour parity (HIGH, process finding)

`portadesk/qa/test_gallery_architecture_014.py` contains AST/string checks such as presence of a QThreadPool, QPdfDocument and Appearance-menu labels. `PortaDesk-0.1.4-Validation.md` reports 82/82 source tests, no native Qt test run, and strict repository metadata blocked. These are useful limited checks but cannot prove GUI keyboard interaction, drag-source behaviour, menu parity, real thumbnail rendering, visual consistency or clean native shutdown.

There is no published component-by-component Desk acceptance ledger demonstrating these missing features against the two supplied reference archives. The omissions survived because the test coverage followed the truncated implementation, rather than treating the reference Desk apps as the acceptance baseline.

### F20 — Potential context-tab cancellation bug requires native reproduction (MEDIUM, suspected)

`app.py:1677–1709` attempts fallback tabs after closing the current PDF and removes candidate tabs whenever `load_file(candidate)` fails. `load_file` can return False when the user **cancels** an externally changed PDF prompt (`app.py:1591–1606`). That means a valid tab may be removed merely because the user declined a reload. This is a source-supported control-flow defect, but actual Qt signal sequencing and user-visible outcome require native testing. It is independent of the missing Desk navigation-tab feature.

### F21 — Externally opened PDF sessions do not survive workspace switching (MEDIUM)

Desk repositories deliberately preserve externally opened transient documents independently of the scanned workspace (`models/module_repository.py` and `models/document_repository.py`, `replace_all`). PortaDesk `app.py:711–733` clears all tab entries and closes the reader when switching roots, including external PDFs. This was documented as a current limitation, but it is an explicit missing Desk lifecycle capability, not genuine parity.

## Features correctly present / not defects by themselves

- Real PDF QtPdf engine from Portapad, printing, Contents and Join PDFs.
- Registration lock and atomic workspace registration writes; safe workspace unregistration does not delete files.
- Cancellable background PDF inventory, bounded watches, periodic rescanning and snapshot metadata.
- PDF-only tree, root/folder filtering and breadcrumbs; genuine List/Grid option.
- File-action controller with path checks, no-clobber rename/move/copy/delete and cancellable transfers.
- Page/zoom/Fit Width/Fit Page state snapshot code and guarded PDF opening; one physical PDF reader retained by deliberate recovery design.
- Two active appearance choices and separate thumbnail-generation source code. **Actual GUI rendering is not verified.**
- No requirement for document editing, save/dirty semantics, Markdown preview, RTF formatting, Locked Editor, or creation of blank PDFs: these are domain-specific Desk features and must not be labelled omissions without new approval.
- Inherited Portapad Status Bar exists, and the original reader Properties dialog exists; the shortcomings are command integration and alternate entry points.

## Why the release line diverged

**0.1.0:** registry and dialog were implemented independently without Desk IDs, relink, rename and per-workspace state. **0.1.1:** scanner/tree concept ported but no `NavigationWidget` contract, incremental view repository or full folder page. **0.1.2:** PDF state addressed but not Desk application history or context tabs. **0.1.3:** file-operation primitives and receiving drops implemented, without a drag source and full collision UX. **0.1.4:** themes and thumbnails added while Dashboard sorting, persistent cards, card interactions, full appearance purge and command parity remained incomplete. Each release's tests validated what was written, not what was missing.

## Recommended recovery order (not an implementation authorisation)

1. **Freeze 0.1.4 as a source candidate; native Fedora status unresolved.** Build a Desk parity ledger with reference UI/control, PortaDesk implementation, missing status and real Qt test for each feature.
2. Repair the **navigation and workspace contract** without altering the Portapad class: Dashboard/Expand/Collapse, relabel/relink and per-workspace state, real tree mouse/keyboard/drag sources.
3. Recover **Dashboard and folder workflow**: sort/refresh/folder actions, persistent cards, selection, drag starts and incremental repository signalling.
4. Add **Desk navigation history and context tabs** around the existing single physical PDF reader (without introducing the failed 0.0.3 independent-reader architecture).
5. Finish **command parity**: contextual F2, sidebar-position command, Full Screen, adjacent-file navigation, accurate shortcuts inventory and consistent Properties.
6. Resolve **appearance ownership** explicitly: keep immutable vendor code behind a well-defined upstream compatibility boundary, or approve a controlled isolation that removes legacy theme machinery from PortaDesk without altering PDF technology. Audit on native Fedora.
7. Require full native interaction and shutdown validation, not source-string assertions. Keep the repository identity blocker separate.

**No files or application code were modified during this audit.**
