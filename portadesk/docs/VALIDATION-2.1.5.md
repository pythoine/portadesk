# PortaDesk 2.1.5 — Single README corrective

Corrects the version identifier of the previously misnumbered single-README source. The earlier README-only 2.1.4 reissue is the parent; the exact single-README intermediate and parent checksums are recorded in PROVENANCE-2.1.5.json.

- Source F1 opens the root README directly. No duplicate public README is maintained in docs.
- Frozen builds must bundle the root README at the expected resource location; runtime staging remains a generated cache, not a second source document.
- Scope acknowledges PDF joining. No additional functional changes relative to the single-README intermediate.
- Only version identity, provenance, validation and source manifest changed relative to the intermediate. Historical release records remain intact.

Validation: see the accompanying external validation report for fresh-archive results. Native Qt and real frozen-build tests remain outstanding unless explicitly reported there.
