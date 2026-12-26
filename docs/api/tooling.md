# Project tooling

## Registry, versions, and invariants

[`WHITE_RECORDS`, `record_ids()`, and `records_by_kind()`](../../src/white_line/registry.py)
provide the shipped registry tuple, IDs in registry order, and every kind's
group of records. They load from validated package data at
`src/white_line/data/registry.json`; `load_registry_data(path=None)`,
`validate_registry_document(document)`, `RegistryData`, and
`RegistryValidationError` expose the schema/digest validation explicitly.
[`__version__`, `LEDGER_VERSION`, and
`LEDGER_VERSION_DIGEST`](../../src/white_line/version.py) identify the package
edition and the pinned ledger revision and content. The manuscript
configuration is the authority for the package edition. See the
[registry contract](../registry-contract.md) and
[development guide](../development.md) for edit, validation, and release checks.

[`LedgerCheck`](../../src/white_line/invariants.py) records the name, result,
and detail of a structural check. `all_ledger_checks(records=WHITE_RECORDS)`
returns the ordered suite. `ledger_sound(records=WHITE_RECORDS)` is true if
all checks pass.

| Check | What it checks |
| --- | --- |
| `ids_are_distinct`, `ids_are_canonical_slugs` | Record IDs are unique and use the canonical lowercase slug syntax. |
| `fields_are_inhabited` | Every record ID, title, description, and prompt is a nonblank string. |
| `kinds_are_valid_and_covered` | Each kind is typed and all kinds are represented. |
| `horizons_are_positive` | Each review horizon is a positive integer. |
| `serialization_is_stable` | Canonical serialization builds and parses, and the registry digest is order-independent. |

`defect_registries(records=WHITE_RECORDS)` returns a registry with one
designed defect per structural check. `invariant_defect_battery(records=WHITE_RECORDS,
registries=None)` returns `DefectProbe` outcomes for the clean registry and
the matching defects. A failure of the battery indicates disagreement with
its expected checks.

## Worked fixtures

[`WORKED_AS_OF`, `worked_intake_observations()`, and
`worked_report()`](../../src/white_line/worked_examples.py) describe the
deterministic intake and reconciliation example. `EXPIRY_AS_OF`,
`expiry_observations()`, and `expiry_report()` are the constructed,
demonstration-only refresh-queue fixture: they are not accumulated review
history, and their helper and figure metadata say so. These functions return
supplied fixture observations or computed reports.

`scoring_branch_observations()` lists one input per branch.
`scoring_branch_battery(branches=None)` returns `ScoringProbe` records with
the branch, supplied case, and resulting finding.
`intake_reachability_battery(probe_inputs=None)` returns the
`IntakeProbe` records produced by the designed intake cases. Those include
the input, intended code, and event emitted by assessment. The helper
`intake_probe_inputs()` and result type `IntakeProbe` belong to
`white_line.worked_examples`.

## Figures and formalism

[`FIGURE_PLATES`, `FigurePlate`, and
`build_figures(project_root=None)`](../../src/white_line/figures/)
define the ordered plates and generate their SVG/PNG output and registry
under `output/figures/`. The builder returns image and registry artifact paths and uses
`rsvg-convert` from the system. Figure registry entries carry `demonstrative`
and `demonstration_note`; the refresh-queue plate is explicitly a demonstration
fixture over constructed input, not accumulated review history. The figure subpackages own
[canvas](../../src/white_line/figures/canvas.py), [metrics](../../src/white_line/figures/metrics.py),
[palette](../../src/white_line/figures/palette.py), [plate specifications](../../src/white_line/figures/plates/),
and [legibility](../../src/white_line/figures/legibility.py). These are the
internal interfaces used by the builder and verification scripts. See
[visual language](../visual_language.md) and the
[figure guide](../../src/white_line/figures/README.md).

The [formalism module](../../src/white_line/formalism.py) reads authored
definitions and propositions through `read_manuscript(manuscript_dir)` and
`parse_blocks(sources)`, returning `FormalismBlock` records.
`FORMALISM_PREFIXES` and `FORMALISM_TITLES` describe the block vocabulary.
`declared_prefixes(blocks)` collects prefixes found in parsed blocks.
`strip_code(text)` masks literal code while preserving source offsets.
`split_citations(text, prefixes)` separates formal references from
bibliography keys. `hand_written_numbers(text)` reports manually typed
formalism numbers outside literal code.

## Audit and commands

[`audit_project(project_root, records=WHITE_RECORDS)`](../../src/white_line/audit.py)
returns `schema_version`, `passed`, `checks`, `errors`, `warnings`, and
the registry and source digest fields plus the fingerprinted source paths.
`digest_inputs(project_root)` returns the source fingerprint and paths.
`figure_link_errors(referenced_figures, registered_files, referenced_labels,
registered_labels)` compares manuscript and registry references in both
directions. `render_dependent_error(error)` recognizes issues decidable
after rendering. `source_blocking_errors(errors)` and
`manifest_blocking_errors(errors)` implement CLI and manifest policy.
`write_source_manifest(project_root, report)` writes the fingerprint from
the supplied audit report.

Run the [scripts](../../scripts/README.md) from the White Line repository.
The [development guide](../development.md) owns the exact invocation order.

| Script | Input and result |
| --- | --- |
| `check_registry.py` | Takes no options. Prints version, count, and digest for a structurally valid built-in ledger. A failed check exits unsuccessfully. |
| `build_figures.py` | Accepts `--project-root`. Regenerates figure artifacts for that project and prints the output path and counts. |
| `check_figure_layout.py` | Takes no options. Inspects printed label sizes and overflow. It exits unsuccessfully on a detected failure. |
| `audit_project.py` | Accepts `--project-root`, `--report`, `--write-manifest`, and `--require-render`. Prints the audit JSON. `--report` also writes it under `output/reports/`. `--write-manifest` writes the source fingerprint only when `manifest_blocking_errors` allows the write, then reruns the audit. Before render, its exit status can defer render-dependent errors while the JSON remains failed. `--require-render` enforces the release check. |
| `check_docs_links.py` | Accepts `--project-root`. Audits relative Markdown links; missing generated figures declared in `data/generated_figures.json` are reported with the `scripts/build_figures.py` remediation, while unexplained dead links and repository-escaping links exit unsuccessfully. |

[API index](README.md)
