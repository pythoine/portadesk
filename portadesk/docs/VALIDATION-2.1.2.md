# PortaDesk 2.1.2 — Technical standards and public documentation

## Lineage and scope

- Exact parent: PortaDesk-2.1.0-source.zip, SHA-256 `5064e4293970fb0927d98bdedfc7d27b211508a289dced9aa15d124b4ecc624d`.
- Parent source manifest verified. Rejected 2.1.1 excluded entirely.
- Public README structure based on supplied Abskwondo archive's MaqaronyDesk, RiqatonyDesk and PortaPad README references; no borrowed feature claims or packaging scripts.
- Supplied Universal Technical Standards archive SHA-256 `aa170ab45482dc41572ca63270767ddbd86ce10ad4681e84988483d8b4f11276`. The three chunks are normative for this audit; the factory corrective register is historical context.
- Old public README archived verbatim at `portadesk/docs/README-2.1.0-integration.md`. Historical validation, provenance and parity ledger retained with 2.1.0 filenames. New public README and packaged copy are byte-identical.

## Compliance assessment

| Area | Source result | Native evidence |
|---|---|---|
| Chunk 1: root entry | Existing guarded executable main.py retained byte-for-byte; deferred GUI import and dependency-free version query. Runtime dependencies moved unchanged to package requirements.txt. Existing CLI and in-process new-window ownership unchanged. | Portable GUI and generic frozen launches not run. |
| Chunk 1: resources and storage | Existing package-relative resource resolver retained. F1 resolves public README first, falls back to identical packaged copy and stages README plus original logo for frozen/AppImage host handoff. Flatpak detection avoids a new default library in immutable installation paths. Existing user config and portable default library preserved. | Actual bundle resource collection, host association and Flatpak handoff not run. Linux host launcher relies on xdg-open or gio; non-Linux external-file/browser workflows in inherited DesktopLauncher remain unverified and Linux-oriented. |
| Chunk 2: identity | Stable id/desktop id portadesk, publisher brunonlinespace, reverse-DNS appstream_id, repository, icon, extension category, disabled Suite routing/open/create and empty extensions preserved. Description and version corrected. | Factory consumer support, generated desktop/AppStream metadata, Windows resources, Flatpak identity and Suite recognition not exercised. |
| Chunk 2: source integrity | Exactly three root files plus portadesk directory. One authoritative package SOURCE_MANIFEST.sha256 covers all issued files except itself. QA relocated; scan tests exclude QA code, not runtime code. | Archive integrity is not a native build test. |
| Chunk 3: appearance | Existing self-contained Light/Dark palette and stylesheet, Ribbon, geometry and artwork retained byte-for-byte. No factory QSS or added theme modes. | Portable/AppImage/EXE/Flatpak visual equivalence not tested. |

## Validation

- 55 dependency-free regression tests (50 inherited, 5 new) run on fresh extraction; see release check output accompanying delivery.
- Python source compiled without generating bytecode. Isolated `python -S main.py --version` validates exact version output, no GUI dependency or configuration side effects, from a different working directory with spaces and non-ASCII characters.
- Manifest full coverage and rejection of changed bytes checked. PNG signature, exact repository links, root structure, documentation fallback and durable staged logo checked.
- 56 protected reader/widget/controller/model/asset/service files verified byte-identical against 2.1.0, plus main.py and app.py. No changes to rejected geometry, PDF rendering, tables, scanner, appearance, file actions or settings semantics.

## Outstanding gates

PyQt6 is not installed in this environment. Native Qt runtime, F1 launching an actual desktop Markdown association, normal GUI startup/shutdown, PDF workflows, all native packaging and metadata generation, and Suite install/upgrade/restore/routing remain untested. Generic factories were not supplied and were not modified. No claim of full cross-platform compliance or native acceptance. This is a source-level corrective candidate. The inherited Linux-oriented external launcher may require a separate cross-platform corrective once native validation is available.
