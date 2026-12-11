# Pythoine universal technical standard — Chunk 1
## Universal entry point and version reporting

**Status:** Revised proposed mandatory technical standard; not a release authorisation.  
**Audience:** Application developers, packaging-factory maintainers and QA reviewers.  
**Targets:** Portable Python, AppImage, Windows EXE (OneFile and OneDir), Flatpak, where supported.  
**Use:** Self-contained. No prior conversation, application catalogue or particular factory version is required to understand the normative requirements. Historical implementation deviations are recorded separately in `Pythoine-Factory-Corrective-Audit-Register.md`.

**Scope:** Launch architecture, freeze compatibility, dependency and resource discovery, version reporting. No appearance redesign or identity migration.

### 1. Objective

Every application MUST expose one supported public Python entry point, `main.py` at the canonical source root. The same entry point MUST run as Portable Python and be directly usable by generic freezing tools such as PyInstaller on Linux and Windows. Flatpak's packaged launcher MUST invoke this same entry point using the target runtime. Internal modules may exist and remain callable where already supported; they MUST NOT require special factory selection.

### Universal architectural requirements (mandatory)

- Pythoine applications MUST use one canonical application source for Portable Python, Linux AppImage, Windows EXE and Linux Flatpak wherever the application and its dependencies genuinely support the target. Platform-specific behaviour is permitted; distribution-specific copies of the application are not the solution.
- Factories MUST be application-agnostic. No application catalogue, per-application factory profile, application-ID/name-based exception, special staging routine, resource substitution or compatibility rule may be required. A supported new application conforming to the contract MUST be accepted without changing factory source or adding a factory-side record.
- Applications own identity, entry points, runtime dependencies, resources, appearance and application-specific validation. Factories own generic discovery, validation, technology packaging, target-runtime selection and artifact production. Reusable technology rules (e.g. Qt6 plugins or native libraries) may depend on declared technology, target OS, architecture and capabilities, never application identity. A common publisher trust policy is not an application exception; it must be applied uniformly.
- Source-local declarations are permitted only under documented, validated generic schemas, as facts about requirements or resources, not as arbitrary build commands or transferred factory profiles. Unknown capabilities or unsupported targets MUST produce explicit diagnostics, not fabricated success or a new identity-based workaround.
- Preserve the latest accepted application's functionality, stable identities, user data, configuration, approved artwork and locked files. Audit first, change only proven noncompliance, increment the version for every distinct changed source, regenerate checksums and synchronise release metadata. Do not issue an application or factory release without authorisation. Do not silently expand scope.
- An existing exception is a migration defect, not a normative requirement. Preserve the last working release as a rollback baseline; validate the corrected application through a generic packaging path with the exception disabled in an isolated test build. Do not delete a working production path until its replacement is demonstrated. Do not add or expand exceptions during migration.
- Report separately what was inspected, tested in source, built natively, launched, functionally verified, failed, blocked or deferred. No mock, manifest check or build plan certifies a native artifact. If necessary sources or native environments are absent, record the limitation rather than guessing or declaring closure.

### 2. Canonical launch and source contract

- Root `main.py` MUST be the actual analysis entry for freezing, with normal imports or a callable application entry function that the freezer can analyse. Do not merely spawn another Python interpreter, run an unbundled source file or depend on the caller's working directory. Use an import-safe main guard where appropriate; avoid GUI startup or filesystem mutations when imported for analysis.
- The component manifest is `suite-pythoine-component.json` at the root, with `portable_command` exactly `["main.py"]`. A pre-existing Suite hub manifest named `suite-pythoine.json` is a legacy migration matter: do not rename it blindly or publish duplicate root identities. Generic discovery must ultimately operate on the common contract.
- `python main.py` MUST launch normally; preserve supported document arguments, CLI options, exit codes, existing smoke tests, Suite routing, handover, process ownership and normal startup. Preserve the executable bit and Python shebang for direct Linux launch; Windows must not rely on either.
- Use explicit imports or documented technology-based collection for dynamically imported code. Internal imports and package namespaces MUST remain valid when frozen. No factory may select a different analysis entry based on application ID, flatten a particular application's modules, fabricate alias packages or require an external Python interpreter to launch a frozen application.
- Declare runtime dependencies in an unambiguous `requirements.txt` at the program package or source root. Preserve existing root `pyproject.toml` and optional feature requirements when used; do not introduce conflicting dependency lists. Target-specific requirements may use standard environment markers. External executables and native libraries must be explicitly declared through a common technology/capability contract; unsupported target dependencies must be reported, not silently stripped. Build-tool dependencies belong to the factory, not the application runtime requirements unless genuinely used at runtime.
- Application runtime resources (assets, icons, styles, templates, docs, data, helper files) MUST be discoverable from the source and available at equivalent logical locations in frozen and installed layouts. Resolve relative to the application/package or a deliberate runtime resource abstraction, not the current directory. Support OneFile temporary extraction, OneDir bundle, AppImage mount and Flatpak installed paths without writing to immutable resources. Keep writable configuration and user files separate. Standard resource directories or validated source-relative resource declarations may drive generic collection; preserve package namespaces rather than inventing per-app mappings.
- Factories MUST package a staged copy without editing the canonical source. Generate target wrappers only for generic runtime setup and argument forwarding, not application-specific transformations. Existing helper-process workflows must remain functional; distinguish bundled helpers from deliberately external tools and do not assume that `sys.executable` is a standalone Python interpreter in frozen mode.

### 3. Version and validation interface

`python main.py --version` MUST print one unambiguous line `<manifest name> <manifest version>` and exit zero without opening a window, starting a background process, changing preferences, requiring a display or importing GUI/runtime-only dependencies. The frozen executable and installed launcher MUST expose the same argument and result. A Windows GUI-subsystem executable may require a generic output-capture mechanism in the build harness; it must not silently succeed with no verifiable result or open an unwanted console during ordinary use.

Version text MUST agree with the component manifest and distribution metadata. Version checks must not be bypassed for particular applications. Existing application-owned smoke arguments may be retained. If smoke probes are declared, use a bounded argument vector, explicit expected outcome and timeout; do not guess commands or run untrusted application code during source inspection. A startup probe is not a functional smoke test.

### 4. Acceptance criteria

- [ ] Audit the exact latest accepted source: root launcher, real imports, runtime requirements, existing CLI and resource paths; report if already compliant.
- [ ] Verify source integrity, root identity and version consistency. Run dependency-free `python -S main.py --version` in an isolated environment; check output, status and absence of GUI/storage side effects.
- [ ] Run Portable on supported Linux and Windows targets, including launch from another directory and paths containing spaces/non-ASCII text; open documents and exercise existing CLI and smoke workflows where supported.
- [ ] Build in an isolated generic PyInstaller configuration using root `main.py`, without any app-specific factory profiles, alternate analysis entries, staging code or hidden-import exceptions. Validate required imports and resource paths in Linux frozen layout and Windows OneFile and OneDir; launch each and test `--version`, normal startup and document handling.
- [ ] Test actual AppImage on Fedora and Linux Mint; test Windows EXE on Windows (including clean user environment). Where Flatpak is supported, resolve dependencies in the target SDK, build, install and run it in the sandbox; validate argument forwarding, resources and document access. Unsupported targets require an explicit reason.
- [ ] Compare the established working baseline with the generic build: no regression in existing behaviour, resources, appearance or preferences. Record every unexecuted check.
- [ ] On the factory side, prove an arbitrary new conforming application can be discovered, planned, built and tested without an identity-based rule or factory edit. Renaming a synthetic component identity while preserving its declared requirements must not change the packaging strategy.

### 5. Implementation instructions

Review rather than rewrite working launchers. Do not reorganise modules simply to satisfy a historical builder layout. Do not alter theme engines, identifiers or routing in this chunk. If a legacy builder depends on an alternate entry or a transformed runtime, record the defect and propose a coordinated generic replacement; use an isolated test configuration first. No production factory change or release is authorised by this document alone.
