# PortaDesk 2.1.4 — Native dropdowns and tab close alignment

## Lineage and scope
- Exact parent: `PortaDesk-2.1.3-source.zip`, SHA-256 `5bd52c7c6010992f011f193727fbfa497d0354cb35f7a5fb4e1ee6dc89b1fa8c`.
- Remove combo box frame, focus, disabled, padding and popup-specific rules from the application stylesheet. Native Qt draws the combo control and arrow using the existing Light/Dark palette. A child line-edit reset prevents the editable zoom combo from inheriting the standalone field border and padding. Shared view rules remain unchanged.
- Keep the existing document tab stylesheet and native Qt close buttons. A dedicated QTabBar subclass centres the existing button in the actual tab rectangle, guarding its edge inset (5 logical pixels) where space permits. Alignment follows layout, resize, show, style changes and native close button movement. No replacement glyphs, new icons, or close signal changes. Navigation tabs remain without a close control.
- No changes to PDF reader, workspace engines, commands, shortcuts, sidebar, Ribbon, themes' colour values or artwork. Public README and bundled copy updated in version only. Rejected 2.1.1 remains excluded.

## Validation
- 60 dependency-free automated tests passed; one additional native Qt geometry test skipped (PyQt6 unavailable). The historical appearance assertion that required styled combo boxes is deliberately revised to match the newly requested policy.
- Python source compilation, dependency-free version output, canonical layout and manifest verification passed.
- Native dropdown rendering, tab geometry across styles and tab close interaction are not certified. The new native geometry test is supplied for execution where PyQt6 is installed. The position adjustment is a source-level corrective, not a visual acceptance result.
- Compared to parent: 8 modified (including manifest), 4 added (including this report), 0 removed, 89 unchanged.
