# Pythoine universal technical standard — Chunk 2
## Application identity and metadata

**Status:** Revised proposed mandatory technical standard; not a release authorisation.  
**Audience:** Application developers, packaging-factory maintainers and QA reviewers.  
**Targets:** Portable Python, AppImage, Windows EXE (OneFile and OneDir), Flatpak, where supported.  
**Use:** Self-contained. No prior conversation, application catalogue or particular factory version is required to understand the normative requirements. Historical implementation deviations are recorded separately in `Pythoine-Factory-Corrective-Audit-Register.md`.

**Scope:** Identity, metadata, source manifest and target integration consistency. No application renaming, launch redesign or appearance changes.

### 1. Objective

Every application MUST supply authoritative, accurate identity and capability metadata. All packaging factories MUST derive platform artifacts from that metadata through generic rules. No factory may infer a different identity or patch metadata on the basis of an application's name or ID.

### Universal architectural requirements (mandatory)

- Pythoine applications MUST use one canonical application source for Portable Python, Linux AppImage, Windows EXE and Linux Flatpak wherever the application and its dependencies genuinely support the target. Platform-specific behaviour is permitted; distribution-specific copies of the application are not the solution.
- Factories MUST be application-agnostic. No application catalogue, per-application factory profile, application-ID/name-based exception, special staging routine, resource substitution or compatibility rule may be required. A supported new application conforming to the contract MUST be accepted without changing factory source or adding a factory-side record.
- Applications own identity, entry points, runtime dependencies, resources, appearance and application-specific validation. Factories own generic discovery, validation, technology packaging, target-runtime selection and artifact production. Reusable technology rules (e.g. Qt6 plugins or native libraries) may depend on declared technology, target OS, architecture and capabilities, never application identity. A common publisher trust policy is not an application exception; it must be applied uniformly.
- Source-local declarations are permitted only under documented, validated generic schemas, as facts about requirements or resources, not as arbitrary build commands or transferred factory profiles. Unknown capabilities or unsupported targets MUST produce explicit diagnostics, not fabricated success or a new identity-based workaround.
- Preserve the latest accepted application's functionality, stable identities, user data, configuration, approved artwork and locked files. Audit first, change only proven noncompliance, increment the version for every distinct changed source, regenerate checksums and synchronise release metadata. Do not issue an application or factory release without authorisation. Do not silently expand scope.
- An existing exception is a migration defect, not a normative requirement. Preserve the last working release as a rollback baseline; validate the corrected application through a generic packaging path with the exception disabled in an isolated test build. Do not delete a working production path until its replacement is demonstrated. Do not add or expand exceptions during migration.
- Report separately what was inspected, tested in source, built natively, launched, functionally verified, failed, blocked or deferred. No mock, manifest check or build plan certifies a native artifact. If necessary sources or native environments are absent, record the limitation rather than guessing or declaring closure.

### 2. Common component manifest

Publish exactly one root `suite-pythoine-component.json` for an ordinary component. Preserve all existing fields, capabilities and extension semantics. Required common fields for a graphical Pythoine component are:

| Field | Contract |
|---|---|
| `id` | Stable, unique component identifier; safe lowercase ASCII token with letters, digits, hyphens or underscores; preserve existing identity. |
| `name` | Non-empty canonical display name, including correct case. |
| `version` | Current source release version, a safe path token; advance for distinct changes. |
| `publisher_id` | `brunonlinespace` for this family; preserve publisher identity, and any existing publisher/display fields. |
| `portable_command` | Argument vector `["main.py"]`; no shell command or absolute path. |
| `icon` | Source-root-relative path to the application's own valid PNG icon; optional application-owned ICO can be used for Windows. |
| `description` | Truthful description of actual capabilities. |
| `repository` | Canonical project repository URL. |
| `desktop_id` | Stable Linux desktop basename without `.desktop`; preserve the existing desktop launch identity. |
| `component_kind`, `capabilities`, `extensions` | Truthful component category, routing/open/create support and supported file extensions; empty/false when not supported. Preserve other existing capability fields. |

A canonical minimal example (illustrative fictional identity, not a registered app):

```json
{
  "id": "examplepad",
  "name": "ExamplePad",
  "version": "0.0.1",
  "publisher_id": "brunonlinespace",
  "portable_command": ["main.py"],
  "icon": "examplepad/assets/examplepad.png",
  "description": "Example text editor",
  "repository": "https://github.com/brunonlinespace/examplepad",
  "desktop_id": "examplepad",
  "appstream_id": "io.github.brunonlinespace.examplepad",
  "component_kind": "editor",
  "capabilities": {"routing": true, "open": true, "create": true},
  "extensions": [".txt"]
}
```

`appstream_id` is the proposed common explicit metadata field, not a claim that all existing factories already consume it. It is required under the future graphical Linux metadata contract when an AppStream ID cannot be safely derived by the documented generic rule. Prefer declaring it explicitly for all applications. Do not overwrite `desktop_id` merely to change AppStream ID. The example is a target contract, not a guarantee of acceptance by existing factory versions. Optional platform fields must use a documented shared schema and be validated by consumers before adoption. Preserve the pre-existing manifest format of a legacy hub (`suite-pythoine.json`) until self-recognition, installation, upgrade and restore have been verified under a coordinated migration; do not add a duplicate manifest as a shortcut.

### 3. Identity across targets

- Keep component ID, Python package name, executable identity, icon identity, desktop launchable, StartupWMClass, file associations, configuration and user-data paths stable unless a separate migration is approved. Do not impose display-name or casing changes as packaging clean-up.
- Linux AppStream component ID MUST be valid and stable. Use the application-declared reverse-DNS identity or a documented deterministic generic derivation. Generated `.metainfo.xml` or `.appdata.xml` filename MUST match that identity; the `<launchable type="desktop-id">` value MUST match the actual installed `.desktop` filename. Desktop ID and AppStream ID need not be identical in native packages. Preserve desktop metadata, MIME declarations and approved icon references.
- Flatpak must use a valid stable application ID, with its exported desktop entry, AppStream and icon identity conforming to that target's naming rules. If a pre-existing native desktop name differs, document the platform mapping; do not change the native or Windows identity merely to satisfy the Flatpak export. Preserve installed Flatpak identity for updates. Any conflict requires a coordinated migration, not an identity-specific factory override.
- Windows EXE MUST derive executable/product/version metadata and icon from application-owned identity and a documented generic naming rule, preserving established output and Windows integration identity. A generic version-resource formatter may translate a supported source version to Windows numeric version fields, but must retain the full application version in textual metadata. Do not invent a version or product name. Linux metadata changes MUST NOT rename Windows artifacts, break user configuration or change file opening behaviour.
- Application-owned desktop metadata, AppStream, licensing, URLs, release history, MIME types and supported features must agree with the component manifest and real behaviour. Derive only what is unambiguous. When a required fact is absent, request or report it; do not fabricate licence, release date, capabilities or application-specific corrections. No deleted packaging directory should be recreated merely to store generated platform output.
- Declare target support and platform-specific capabilities accurately. Do not claim unsupported functionality just because a package can be generated. Source-local generic capability declarations are allowed; identity must not select dependencies, entry points, resources or a packaging strategy.

### 4. Source integrity and version contract

Keep one authoritative `SOURCE_MANIFEST.sha256` in the program package; use source-root-relative POSIX paths and SHA-256 for each covered file. For the new common convention, cover the complete issued source tree, including root launcher, metadata, approved documentation, resources and repository assets, excluding only the checksum manifest itself and non-release transient artifacts. Example line: `64-hex-digit-sha256  examplepad/assets/examplepad.png` (replace the placeholder with the actual digest). Reject missing, mismatched, duplicate, escaping or ambiguous paths; verify in a staged, immutable source copy. Do not silently accept partial coverage as full coverage. Older conventions must be audited and migrated explicitly; no duplicate or conflicting authoritative checksum lists. Hash verification proves byte integrity, not trust or functionality.

`main.py --version`, the manifest, application version constant, generated artifacts and release metadata MUST agree. Retain locked README contents; change only authorised version occurrences, or none when the README is absolutely immutable. No unrelated edits. Archive integrity and application version remain separate from factory version.

### 5. Acceptance criteria

- [ ] Audit source and compare each actual identity field with accepted baseline and metadata contract. Record all deliberate target-specific mappings; verify no unexpected changes to package, configuration or user-data names.
- [ ] Validate manifest schema, canonical root discovery, dependencies, icon, complete source checksums and version query. Reject altered files in a disposable test copy.
- [ ] Generate Linux desktop and AppStream metadata using the generic contract, validate with `appstreamcli validate --no-net` and applicable AppDir/tree validation. Verify actual filenames, launcher, icon, MIME types, licence and version; test Fedora and Linux Mint integration.
- [ ] Generate Windows EXE metadata for OneFile and OneDir; inspect executable identity, icon and version resources, run `--version` on Windows, verify accepted launch and file handling. Preserve existing user state.
- [ ] For supported Flatpak targets, validate manifest, exported refs/desktop/AppStream/icon, install and update under the same application ID; verify runtime permissions and document workflows. Do not infer installation or upgrade success from metadata generation.
- [ ] Verify Suite recognition, handover, active-version selection, upgrade, restoration and file routing for supported components. No identity migrations without approval.
- [ ] Prove generic metadata generation for a previously unknown compliant identity. No ID correction lists or per-app profiles. Record untested platforms and pending consumer schema changes.

### 6. Implementation instructions

Only correct demonstrated discrepancies. The proposed explicit AppStream field and any newly documented metadata declarations require coordinated consumer adoption; do not claim that adding a field alone changes factory behaviour. Keep historical factory deficiencies in the separate audit register, not in the application standard. Do not issue or alter factories under this chunk without separate authorisation.
