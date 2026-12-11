# PortaDesk — Binding Engineering Directive and Desk-Parity Contract

**Status:** Proposed standing project instructions for user approval  
**Date:** 2026-12-10  
**Scope:** All future PortaDesk planning, implementation, auditing, testing, packaging and release reporting.

## 1. Non-negotiable objective

**Build PortaDesk as PortaPad PDF technology integrated with the complete applicable Desk experience of MaqaronyDesk and RiqatonyDesk.** PortaDesk must be behaviourally and functionally equivalent to its authoritative Desk references in every domain that applies to PDF workspace management, and must meet the same usability, architectural robustness, completeness and release-quality standards.

**No approximation rule:** Do not substitute a simplified, superficially similar or independently invented feature for a corresponding Desk feature. Every applicable Desk behaviour is **required by default**. A deviation, omission or deferral is permissible only after it has been identified, explained and explicitly approved by the user. Passing unit tests does not establish feature parity.

## 2. Immutable authority and precedence

For every feature, use the following sources as the authority in their respective domains:

| Domain | Authoritative reference |
| --- | --- |
| Desk workspace shell, filesystem tree, navigation, Dashboard, folder Dashboard, workspace registry, tab conventions, menus, Ribbon, contextual actions, keyboard shortcuts, drag-and-drop, settings and UI quality | Exact supplied **MaqaronyDesk 1.1.5** and **RiqatonyDesk 1.0.0** source archives, with relevant shared Desk modules considered |
| PDF rendering, QtPdf controls, document navigation, printing, joining, PDF Properties and reader-specific behaviours | Exact supplied **PortaPad 1.2.3** source technology |
| Proven PDF window ownership / lifecycle recovery reference | **PortaDesk 0.0.2**, which the user confirmed worked on Fedora; preserve its Portapad-derived window architecture |
| Current issued PortaDesk functionality, for regression and change tracking only | **PortaDesk 0.1.4** source candidate; **not** proof of Desk parity or native acceptance |
| Packaging, identity, manifests and applicable technical policies | Supplied **Pythoine Universal Technical Standards** and the project's explicit user rules |
| Product-specific approved identity and appearance | PortaDesk identity and exactly **Orchid (light)** and **Atelier (dark)**; no resurrected obsolete appearance options |

**Where MaqaronyDesk and RiqatonyDesk differ**, record the difference explicitly and seek the user's choice before implementing one as if it were authoritative. The reference archives must actually be opened and analysed: names, memory, summaries and previous claims do not substitute for source examination. Never invent a missing authority or repository URL.

## 3. Define parity by observable behaviour, not resemblance

A feature counts as at parity only when its applicable **location, visibility, terminology, order, enabled/disabled rules, mouse behaviour, keyboard behaviour, shortcuts, drag-and-drop semantics, context-menu routing, state persistence, error handling, cancellation, multi-window safety, navigation consequences and visual hierarchy** are matched and tested. Adapt wording, icons and commands only where PDF semantics genuinely require it; document each adaptation.

The standard is **behavioural equivalence and equal quality**, not necessarily byte-for-byte shared code or identical colours across different products. Preserve PortaDesk's approved visual identity. Do not interpret legitimate PDF-specific differences as permission to reduce general Desk functionality.

## 4. Mandatory complete parity ledger — before implementation

Before proposing the next implementation release, examine both Desk reference applications and PortaDesk's current source. Produce a full source-grounded **Desk-to-PortaDesk Parity Ledger**, including at minimum:

- Workspace registry and manager; labels, relinking, switching and per-workspace remembered state.
- Sidebar, Dashboard entry, Expand/Collapse, refresh, folder/file tree, mouse and keyboard activation.
- Root Dashboard and folder Dashboard, visible controls, search, sorting, Grid/List, selected cards, incremental updates and drag-source/drop-target behaviour.
- Workspace-context and document-context tabs; application Back/Forward history distinct from PDF page history; external documents and tab lifecycle.
- File/folder operations, import collision workflows, confirmations, undo/rollback where supported, missing files, external changes and cancellation.
- AppMenu/Ribbon/toolbar command inventories, groupings, labels, icon families, contextual routing and accurate Help → Keyboard Shortcuts.
- Appearance, settings, persistence, dialog layout, responsive dimensions, focus, accessibility, keyboard navigation and visual polish.
- Scanner/repository/watcher policies, ignore rules, event semantics, background-worker shutdown and performance safeguards.
- PDF-specific reader controls, Contents, Print, Join, Properties, page/zoom/fit state, including any corresponding differences that are genuinely inapplicable to PDF.

**Each row must record:** immutable reference archive; source file/symbol/line or UI location in **each** Desk; exact observed contract; PortaDesk source location; parity status; proposed implementation; allowed PDF adaptation; test method; actual test evidence; user-approved exception ID if any; and owning release.

Use only these status labels: **MATCHED & VERIFIED**, **IMPLEMENTED / UNVERIFIED**, **MISSING**, **DIFFERENT / NEEDS DECISION**, **PDF-INAPPLICABLE / APPROVED**, **DEFERRED / APPROVED**, or **DEFECTIVE**. Never label something complete because it exists by name, a source string is present, or an adjacent capability exists.

**There is no silent exclusion.** If a reference feature is not applicable to a read-only PDF product (for example Markdown editing, RTF formatting or unsaved editing state), state the specific technical reason, its PDF analogue if any, and obtain approval for the exclusion. No requirement to invent a PDF editor or a blank-PDF authoring feature.

## 5. Implementation method: direct reference, minimal adaptation

1. **Inspect first, code second.** Identify the reference class, model, service, action and interaction path before writing any replacement.
2. **Reuse Desk source components wherever safely reusable**, maintaining their behaviour and semantic contract. Adapt the document engine boundaries to PDF; do not transplant editor-specific Markdown/RTF ownership into the PDF reader.
3. **Preserve the working Portapad-derived Qt reader/window lifecycle.** The failed PortaDesk 0.0.3–0.0.8 QMainWindow/PdfReaderPage/session-manager line is rejected and must not be resurrected without a separately approved architecture experiment and native evidence.
4. **No competing parallel implementations.** Prefer one authoritative registry, navigation service, repository, file-action coordinator and appearance controller; do not introduce a second system beside an existing functional one.
5. **No opportunistic edits.** Every altered source file must correspond to an approved parity item, an essential integration dependency or a demonstrated corrective. All unaffected assets and source bytes must be preserved.
6. **Keep source lineage exact.** Each distinct source ZIP gets a new, sequential ordinary version; never reuse an issued version or pretend an unissued specification is an implemented parent.
7. **No invented functionality or unapproved simplification.** If direct portability is unsafe, describe the specific technical blocker and a behaviourally equivalent alternative for approval **before treating it as delivered**.

## 6. Objective, source-backed acceptance tests

For each parity-ledger row, specify at least one test that can fail when the corresponding Desk behaviour is absent. Where appropriate, run the same user action sequence in a reference Desk and PortaDesk, recording expected vs actual behaviour and any approved PDF distinction.

Tests must cover real interactions and side effects: menu and Ribbon commands, controls and their positions, shortcuts, keyboard focus, file selection, single/double-click, context menus, actual drag start **and** drop, sorting, state restoration, workspace switching, multiple windows, external-file conflicts, import cancellation, and clean exit. Mocked or AST/string tests are supplementary, not substitutes.

**Native Qt/Fedora verification is a separate release gate:** normal startup/close, no SIGSEGV/core dump, PDF opening, multiple tabs, multiple windows, relevant background operations and every new interactive feature. Record the Python/PyQt6/Qt/SIP environment and exit code. A skipped native Qt test is **NOT PASS** and must not count toward native acceptance. If native verification is unavailable, say precisely that; do not claim the release works or has achieved parity.

Source QA additionally requires regression tests, provenance checks, import/syntax checks, source-manifest integrity, unmodified-vendor checks, and no unsupported dependencies. The strict repository metadata blocker must be reported independently rather than hidden or resolved with an invented URL.

## 7. Quality means the whole user workflow

Do not equate algorithmic correctness with a finished feature. Every feature must include, where applicable, its discoverable control, appropriate placement, menu/Ribbon/context/shortcut parity, active target selection, state feedback, error messaging, persistence and cross-window reconciliation. A successful filesystem move with no in-app drag source is **incomplete**; a Dashboard with cards but no reference sorting or folder commands is **incomplete**; a shortcut dialog that omits Desk actions is **incomplete**.

Appearance acceptance requires consistent spacing, typography, control dimensions, enabled/disabled/hover/focus states, PDF readability, widgets and dialogs. For Orchid/Atelier, the final **active** choices must be exactly those two, with no legacy actions accidentally exposed. Any retained vendor-internal theme code needs an explicitly documented compatibility boundary; hiding legacy menu items alone is not equivalent to full removal.

## 8. Freeze, exception and stop rules

- **Freeze** a functional reference or previously user-accepted baseline unless its change is approved and evidence demonstrates preservation.
- **Stop claiming completion** when a parity item is missing, behaviour differs without approval, native testing is skipped, or a source comparison is unavailable.
- **Do not silently decide** that a reference behaviour is unnecessary, too complex, too risky or can be deferred. Record the problem and request an exception decision when a choice is genuinely needed.
- **Do not stack known defects.** A candidate with a reproduced segfault, startup failure, corruption risk or major parity regression cannot become an accepted baseline merely because a later feature is planned.
- **Never represent a source candidate as a working/native-accepted release**. The user explicitly determines acceptance; passing source tests or the assistant's confidence cannot grant it.
- If work must remain partial, identify precisely which parity rows are done, missing, unverified or blocked. Do not fill gaps with reassuring language.

## 9. Delivery requirements for every specification and release

### Before authorising implementation

Deliver a source-grounded scope showing the complete reference-feature inventory relevant to the release, exact UI/behavioural acceptance criteria, protected code, source lineage, explicit differences, and dependencies on unresolved issues. The user must know what is not being delivered.

### When issuing a candidate ZIP

Provide the exact parent ZIP and SHA-256, per-file added/modified/removed diff, source provenance, tests actually run and skipped, updated ledger with evidence, regression risks, asset-preservation checks, open exceptions, metadata gate results, and a native Fedora checklist. Do not use celebratory language suggesting completion if parity or native acceptance is outstanding.

### When declaring a feature or release complete

Require all applicable ledger rows for that scope to be **MATCHED & VERIFIED**, all exceptions explicitly approved, source checks passed, native tests passed, and the user's acceptance recorded. If any condition is unfulfilled, label the output a **candidate** or **partial recovery**, not completed convergence.

## 10. Immediate PortaDesk reconciliation obligation

Before more feature development, treat PortaDesk 0.1.4 as an **issued source candidate, not a confirmed parity or Fedora-accepted baseline**. Use the existing `PortaDesk-0.1.4-vs-Desk-Source-Audit.md` as a starting register of **21 findings**, not a guarantee that the audit is exhaustive. Reopen and compare all authoritative reference code; audit for additional omissions. Specifically include registry labels/relink, sidebar controls, drag sources, Dashboard sort and folder commands, per-workspace state, navigation history/context tabs, keyboard actions, shortcuts-dialog coverage, incremental cards, import-conflict semantics and full appearance ownership. Distinguish confirmed absence from suspected runtime defects.

**Do not implement a new release until the complete parity ledger and an ordered closure scope have been presented for user approval.** Remediation should restore Desk-equivalent behaviours around the proven PDF architecture, not recreate a new PDF host.

## 11. Mandatory self-audit before every answer claiming progress

Ask and answer with evidence:

1. **Did I inspect the actual applicable source for both Desk references and PortaPad?**
2. **Which exact reference behaviours were required, and where are their PortaDesk counterparts?**
3. **Did I port a genuine feature or merely build something that resembles it?**
4. **What did I omit, simplify, rename, move or change; where is explicit user approval?**
5. **Can the acceptance test detect a missing control or missing interaction, not merely a function name?**
6. **Have I tested real Qt behaviour and shutdown, or only Python logic?**
7. **Is the reported version truly the exact lineage claimed, and are frozen files still identical?**
8. **Am I calling an unverified candidate 'complete', 'parity', 'fixed' or 'working' without evidence?**

If any answer is unfavourable or unknown, disclose it and do not assert completion.

---

**Governing principle:** *Reference fidelity before implementation speed. Observable parity before test-count confidence. Native evidence before acceptance. No deviation without explicit approval.*

**This contract does not itself approve any code changes, release, architecture replacement or deviation.**
