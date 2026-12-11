# PortaDesk 2.1.3 — Tab navigation and public README corrective

## Lineage
- Parent: `PortaDesk-2.1.2-source.zip`
- Parent SHA-256: `0a35ecf336e05ed98dc5495c482151ee403069e36f56a9fbe29a47b1f75fcfb1`
- Rejected 2.1.1 remains excluded through the 2.1.2 lineage.

## Approved changes
- Shared QAction labels: Open Tab, Close Tab, Previous Tab, Next Tab. Move existing Close Tab action from File to Navigate, in a dedicated tab group. Existing shortcut bindings and callbacks unchanged; Ribbon uses the same actions, and Keyboard Shortcuts derives labels from the live menu. Quick Tour terminology aligned.
- Root README version, tab terminology, useful keyboard shortcuts (43 bindings), and Links section corrected. Family style reference: supplied `abskwondo.zip`, MaqaronyDesk/RiqatonyDesk README. Four links retain exactly the requested labels and destinations, with visible URL formatting `Label: <URL>`. No other public README edits. Bundled F1 fallback byte-identical to root README.
- Canonical source tree, logo, reader geometry, themes, PDF and library engines unchanged.

## Source comparison
- Modified: 8 (including manifest)
- Added: 3 (including this report)
- Removed: 0
- Unchanged: 86

Modified paths:
- `README.md`
- `portadesk/SOURCE_MANIFEST.sha256`
- `portadesk/app.py`
- `portadesk/app_constants.py`
- `portadesk/docs/README.md`
- `portadesk/qa/test_212_contract.py`
- `portadesk/widgets/window_parts/help_actions.py`
- `suite-pythoine-component.json`

## Validation
- 58 dependency-free regression tests passed before packaging, including three new source contract checks.
- All Python files compiled without writing bytecode.
- Source manifest regenerated with complete root-relative file coverage, excluding manifest itself.
- Native Qt tests not performed: PyQt6 is unavailable. Interactive shortcut dispatch and visual menu placement remain unverified.
- Existing Ctrl+W fallback to Dashboard, Ctrl+T opening/reusing a navigation tab and Ctrl+Tab / Ctrl+Shift+Tab fallback to Ribbon cycling are deliberately unchanged and documented.
