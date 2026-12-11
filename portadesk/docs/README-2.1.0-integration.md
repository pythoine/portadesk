# PortaDesk 2.1.0

**Fresh source integration candidate — not native-accepted.**

PortaDesk combines the supplied PortaPad 1.2.3 reader with directly adapted MaqaronyDesk 1.1.5 library components, compared against RiqatonyDesk 1.0.0. The previous PortaDesk implementation is not used as the application foundation; the original Phase 1 appearance and logo are retained. PDF reading is read-only; the filesystem library provides organisation and import rather than blank-document creation.

## Portable launch

Python with QtPdf-enabled PyQt6 is required. PDF joining uses pypdf.

```sh
python -m pip install -r requirements.txt
python main.py
python main.py --version
```

`main.py` is the public entry point. The candidate uses isolated configuration in `brunonlinespace/portadesk2`. Original PortaPad reader modules and bundled reader documentation are retained under `portadesk/reader/`; the reader manual is not a complete PortaDesk manual.

## Validation and limitations

See `PARITY-LEDGER.md`, `VALIDATION.md`, and `PROVENANCE.json`. Full interactive Desk parity, approved appearance fidelity, native Fedora startup/shutdown, and packaging have not been verified. Repository: [PortaDesk](https://github.com/pythoine/portadesk). Do not treat this candidate as an accepted baseline.

GPL-3.0-or-later; copyright Bruno Machado. Original upstream source notices are preserved.
