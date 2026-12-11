# Pythoine packaging factories — corrective audit register

**Status:** Open findings from a targeted source review, 5 December 2026. This is a migration record, not a normative application standard or a release authorisation. The companion three universal technical standards define the intended architecture. No application or factory has been changed.

## 1. Evidence and boundaries

The three original Chunk 1–3 specifications were reviewed in full. The following exact archives were inspected; SHA-256 values identify the bytes reviewed. The EXE payload was extracted from the host archive, not reconstructed.

| Source | SHA-256 |
|---|---|
| Pythoine-Universal-AppImage-Factory-10.zip | `36bd45f2b3b4cfa9575f71a347fd7b128f63a91d5b9af063e89c32a237529c32` |
| Pythoine EXE Factory 8 payload (`factories/pythoine-exe-factory/payload.zip` inside brunonlinespace 0.1.8) | `10dc67ef997dc3ecf23ec7b54b7adab130ac4e398422ae3427a0663e61654d32` |
| Pythoine-Universal-Flatpak-Factory-6.zip | `f32ab929fabc43a956ff0aa2361745623b77d8001a8c030e13a7c74fdbc1f05d` |
| brunonlinespace-0.1.8-source.zip | `b014dff949dd005250934e1d64f7dfcdc5df0a67695356762d5e318a562d19f6` |

The host and Flatpak archive hashes agree with their supplied sidecars. The supplied AppImage archive matches the host's embedded payload. The EXE digest is independently calculated, not an externally supplied authentication assertion. Paths and functions below are relative to the corresponding extracted factory root.

This register records confirmed code structures and contract gaps, not proof that each current app uses the corresponding workaround. Latest accepted application sources require separate audits. No native builds, installs or graphical tests were performed in this documentation revision. Severity is a proposed migration priority; it is not a claim of a presently observed crash.

## 2. AppImage Factory 10

| ID | Priority | Confirmed deviation / source evidence | Required corrective outcome |
|---|---|---|---|
| AI-01 | High | `factory/pythoine_factory.py:155`, `load_profile()` requires `profiles/<id>.json`; 15 JSON profiles. `inspect` and build call this function. Unknown identities are rejected. | Replace identity-based selection with generic contract discovery, dependencies, technology hooks and application-owned declarations. Remove the production profile directory and mandatory catalogue; prove unknown-app acceptance. |
| AI-02 | High | Five profiles choose internal analysis entries, not root `main.py` (see table below). | Make root entry directly freeze-compatible in affected sources; generic factory freezes it. Retain runtime behaviour and test without old profile. |
| AI-03 | High | `normalize_manifest()` (line 137) supplies defaults based on `suite-pythoine` ID; `LEGACY_APPSTREAM_IDS` and `appstream_component_id()` (465–473) apply five identity-based corrections. | Derive component kind, capabilities and distinct desktop/AppStream identity from application-owned metadata or uniform validated rules. Legacy manifest migration requires explicit compatibility tests. |
| AI-04 | High | 16 factory QSS files under `resources/`, eight profile-specific `theme_environment` declarations, RiqatonyPad iconset declaration. `generate_apprun()` (416) consumes factory theme arguments when configured; `run_theme_matrix()` (755) injects environment values. | Audit actual app dependence; test native appearance without factory resource injection. Replace testing selection with application-owned supported modes. Remove factory styles and application-specific overrides only after parity is proven. |
| AI-05 | Medium | `generate_desktop()` (439 vicinity) draws summary, categories, icon name, MIME and WM class from profiles. `generate_metainfo()` (475) hardcodes project licence GPL-3.0-or-later and extends short descriptions; no common explicit `appstream_id` consumer. | Authoritative generic metadata input, preserve launcher identity, validate licence and release facts rather than inventing them. Compare generated AppStream/desktop metadata and routing for all supported apps. |

### AI-02: historical analysis entries

| Component | Existing profile entry (package-relative unless root: prefix) |
|---|---|
| Kapitulindo | `kapitulindo.py` |
| MaqaronyPad | `app.py` |
| Portapad | `portapad.py` |
| RiqatonyPad | `app.py` |
| Texypad | `app.py` |

The other ten profiles select `root:main.py`: Beespector, brunonlinespace, JSTS Pad, MaqaronyDesk, Nuxpad, Python Lair, RiqatonyDesk, Sheepy Pad, Suite Pythoine and Timblee Pad. This describes the factory configuration, not certification of their current source launchers.

### AI-03: identity corrections

The legacy correction set is `maqaronydesk`, `maqaronypad`, `riqatonydesk`, `riqatonypad`, `python-lair`. The factory adds the `io.github.brunonlinespace.` prefix when `desktop_id` equals the listed component ID. Do not replace desktop IDs blindly: desktop filenames are also derived from `desktop_id`. Coordinate separate AppStream identity consumption and legacy Suite manifest migration. The existing factory does not use the newly proposed `appstream_id` field.

### AI-04: appearance declarations

| Component | Factory theme environment | Special observation |
|---|---|---|
| JSTS Pad | `JSTS_PAD_APPIMAGE_THEME` | Two QSS files |
| Kapitulindo | `KAPITULINDO_APPIMAGE_THEME` | Two QSS files |
| Nuxpad | `NUXPAD_APPIMAGE_THEME` | Two QSS files |
| Portapad | `PORTAPAD_APPIMAGE_THEME` | Two QSS files |
| RiqatonyPad | `RIQATONYPAD_APPIMAGE_THEME` | Two QSS files; `RIQATONYPAD_APPIMAGE_ICONSET` |
| Sheepy Pad | `SHEEPY_PAD_APPIMAGE_THEME` | Two QSS files |
| Texypad | `TEXYPAD_APPIMAGE_THEME` | Two QSS files; destination `packaging/appimage/styles` |
| Timblee Pad | `TIMBLEEPAD_APPIMAGE_THEME` | Two QSS files |

The seven other profiles do not supply these application-specific QSS pairs. They remain profile-driven and are not thereby universally compliant. Beespector and MaqaronyPad may be useful structural/appearance references, but require their own audits. Do not copy the 16 stylesheets into application source as a shortcut.

## 3. EXE Factory 8

**Correction to the earlier architectural description:** the EXE factory is not merely a generic builder with a few in-code exceptions. It contains three separate, factory-owned JSON compatibility profiles under `factory/compatibility/`, looked up by component ID. It also includes dedicated staging code. This violates the application-agnostic requirement, although other identities can use the generic path.

| ID | Priority | Confirmed deviation / source evidence | Required corrective outcome |
|---|---|---|---|
| EX-01 | High | `factory/factory.py:353–371`, `load_compatibility()` and `validate_compatibility()` read per-ID JSON and enforce its required paths; `inspect` loads it at 454–455. Three profiles are listed below. | Delete identity-based lookup after generic builds reproduce accepted behaviour. Move factual application requirements into a common validated source contract only where conventional discovery is insufficient; do not relocate a verbatim build profile. |
| EX-02 | High | `stage_riqatonypad()` (731–778) copies modules, creates a `riqatony_pad.widgets` alias, flattens asset directories and copies a specifically named RTF document. `build_context_root()` (781–787) dispatches a named app-specific strategy. | Correct the application's own imports/resource lookup and package namespace; generic staging must preserve canonical structure. Preserve approved RTF functionality and artwork; remove alias fabrication and dedicated stage. |
| EX-03 | High | `discover_generic_freeze_entrypoint()` (840–861) can replace a `runpy.run_path` launcher with an inferred inner module; error asks for a compatibility rule if ambiguous. `generic_runtime_data()` (864 onwards) can flatten resources for that path. | Direct root freezing for all compliant sources. Remove alternate-entry inference and resource flattening for the new contract. Return clear noncompliance diagnostics for legacy launchers, not requests for another per-ID rule. |
| EX-04 | Medium | `validate_manifest()` (172) requires `id`, `name`, `version`, `portable_command`, `icon`, `publisher_id`; `find_source_root()` (191 onwards) accepts both component and legacy hub manifests. Requirements and source checksum discovery are separate conventions. | Retain the common field union; converge on generic metadata and checksum rules without breaking valid existing source/legacy hub recognition during migration. Uniform publisher trust is allowed, not an app-specific exception. |
| EX-05 | Medium | The compatibility JSON files contain app-specific version/smoke/QA arguments and archive-marker assertions. `qa/release_check.py` has `EXPECTED_ID_SET` for the three profiles. | Preserve application-owned functional validation; use generic probe schema and toolkit checks. Replace tests asserting production profile inventory with tests of generic discovery and absence of per-app production branches. Named regression fixtures are allowed, not production dependencies. |

| Profile file | Principal historical treatment |
|---|---|
| `factory/compatibility/nuxpad.json` | Root `main.py`; specific assets/licence mappings, required paths, release QA and `--nuxpad-smoke-test`; Qt archive assertions. |
| `factory/compatibility/maqaronypad.json` | `maqarony_pad/app.py`; assets mapped to `assets` at bundle root; module exclusions, `--maqaronypad-smoke-test`, Qt archive assertions. |
| `factory/compatibility/riqatonypad.json` | `riqatonypad-runtime-v1` stage; staged `app.py`; flattened icons, ribbons, styles, templates, documentation; explicit alias hidden import, named QA and smoke checks. |

Do not preserve the profile as a standard or make the app conform to the flattened legacy layout. Preserve user-visible functionality and a known working release while proving the generic replacement. The existing generic resource collector's standard directory list is a useful starting point, not evidence that all current resources are packaged. Test OneFile and OneDir independently, including clean Windows environments and correct GUI appearance.

## 4. Flatpak Factory 6

The reviewed discovery and preparation paths are catalogue-less, based on component metadata, Qt technology and capability declarations. No comparable per-application profile was identified in those paths. This is a targeted observation, not exhaustive certification of every production module.

| ID | Priority | Confirmed gap / source evidence | Required corrective outcome |
|---|---|---|---|
| FP-01 | Medium | `factory.py:analyse()` (161 onwards) checks source-local metadata and `portable_command`, then derives `aid = PREFIX + cid` (193); does not consume proposed explicit `appstream_id`. Desktop and AppStream use that target ID. | Coordinate explicit/common metadata and generic target naming without changing installed Flatpak identities or native desktop identities inadvertently. |
| FP-02 | Medium | `factory.py:snapshot()` and `analyse()` generate a source fingerprint/hash map. The common issued package-local `SOURCE_MANIFEST.sha256` is not verified in this preparation path. | Add generic authoritative manifest verification and distinguish staging fingerprints from verification of the issued source manifest. |
| FP-03 | High acceptance gap | `CONTRACT.md`, `VALIDATION.md` and `docs/FINDINGS_REGISTER.md`: native Flatpak build, install, application functionality, signing and client update acceptance remain outstanding. | Execute the existing native Fedora acceptance procedure; do not call a preparation or mock-based result production validation. |
| FP-04 | Medium scope limit | `CONTRACT.md`: Qt6 preparation only; native dependency recipes limited, runtime extension activation and source-only Python distributions deferred. Limited generic MIME mapping, sandbox capability policy and explicit smoke test declaration. | Preserve generic technology-based architecture. Extend only when approved and actually required; report unsupported technologies and target permissions truthfully. Do not add app-ID workarounds. |

Uniform publisher trust, platform restrictions, reusable capability policies, SDK-dependent dependency resolution and native-library recipes are not application-specific exceptions. They may remain if genuinely generic and documented. Flatpak repository publication is outside the three application-standard chunks.

## 5. Migration order and closure evidence

1. Agree the universal standards and their common metadata conventions. The explicit `appstream_id` field, complete package-local checksum convention and generalised source-owned capability/probe declarations are proposed target contracts, not automatically implemented in all existing consumers.
2. Audit each latest accepted application against all three chunks. Record the exact source hash, actual defects and no-change decisions. Preserve locked README/artwork, engines, identities, platform behaviour and supported workflows. Reference app names only in audit records/tests, not factory production rules.
3. Specify independent factory releases to replace historical profile/compatibility paths. Implement technology-based logic, not a renamed catalogue. Use a generic test mode or isolated candidate to prove compliance; do not turn transitional workarounds into permanent rules.
4. Execute a generic-path regression matrix for every previously supported application, plus synthetic previously unknown identities. Test renamed synthetic identities with identical declared requirements, unsupported technology, invalid metadata, tampered source and missing dependencies. Verify absence of production identity-keyed branches and app-specific resource substitution.
5. Run actual Portable, AppImage (Fedora and Linux Mint), Windows EXE (OneFile/OneDir) and supported Flatpak builds and application acceptance. Compare against working baselines. Archive the exact sources, commands, environment, results, checksums and explicit blockers. Never claim success for unexecuted native tests.
6. Retire historical workarounds only when generic replacements meet the appropriate release gates; keep rollback archives outside the new production code. Any change to application or factory source requires its own version and authorisation. No releases are proposed as already issued by this register.

**Current disposition:** AI-01–05 and EX-01–05 are open; FP-01–04 remain open or pending acceptance. This register supplements, not replaces, the existing Factory 6 audit and validation documentation. The proposed standards do not themselves close any finding.
