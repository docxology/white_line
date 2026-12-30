# White Line

**White Line v2026.12.29 (development)** by Daniel Ari Friedman. [Verified v0.9.2 source archive](https://doi.org/10.5281/zenodo.24124429) · [Publication and citation guide](docs/publication.md) · [Python API](docs/api/README.md)

White Line is the absence ledger in the [Line Set](https://github.com/docxology/line_set). It records
epistemic gaps, ethical restraint, and contemplative negative space without
collapsing them into one claim or asserting a literal invisible causal force.

The executable `assess_absence` returns typed findings with states
`NAMED`, `UNRESOLVED`, `WITHHELD`, or `NOT_RECORDED`. It is not a detector of
hidden causes, a completeness score, a moral authority, or a substitute for
consent and security review.

Assessment is staged: untrusted input is set aside with intake notes rather
than crashing or vanishing, conflicting observations resolve toward the more
cautious state, and dated namings decay to `UNRESOLVED` past each record's
review horizon. A retained observation with a non-ISO `observed_on` records
`UNDATED_OBJECT`: the observation remains visible while its date stays outside
decay accounting. Each report records its review date, registry digest, and
typed intake events so a later review can reconstruct what happened. A
structural invariant battery (`all_ledger_checks`) guards the registry's
shape; `invariant_defect_battery` runs that battery over a registry carrying
exactly the defect each check guards against, and refuses to return unless the
targeted check rejected it, so detection is a shipped call rather than a claim.
`registry_manifest` provides an order-independent digest for change
review. The editable registry source is the validated package data file
`src/white_line/data/registry.json`, documented with its schema, digest, and
provenance binding in [docs/registry-contract.md](docs/registry-contract.md).
The bounded `review_directives` protocol names follow-up without
producing an approval or safety verdict. See
[docs/architecture.md](docs/architecture.md),
[docs/review_protocol.md](docs/review_protocol.md), and the release
[claim boundaries](docs/claim_boundaries.md).

The witness layer makes one report transportable without changing what it may
claim. `report_facets` factors each finding's single caution-ordered state
into the three questions it compresses — epistemic settlement, disclosure
stance, and temporal status — with `project_facets` proven to recover the
shipped state from the facets, decay included. `return_contracts` reads each
review horizon forward as an obligation: a trigger, a due date proven at the
decay boundary, the artifact class that would count as a return, and an
acceptance condition under which an honest answer may remain unresolved and a
withholding is confirmed rather than disclosed. `report_envelope` wraps the
complete report in the cross-instrument envelope (`line.report-envelope/1.0`)
— a digest pointer to `canonical_report` plus the instrument's non-claims —
so one line's report can be archived beside its siblings' without ranking,
merging, or reinterpreting any of them. Reconciliation likewise preserves
what it resolves: a conflict's displaced state stays typed on the intake
event while the cautious resolution stands.

The pure `white_line.analysis` module makes that contract inspectable without
changing it: `decay_timeline` and `decay_transition_offsets` sweep review dates
to show how dated namings migrate to `UNRESOLVED` past their horizons,
`reconciliation_matrix` tabulates every ordered-pair conflict resolution,
`expiry_horizon` lists current dated namings nearest their review boundary,
and `events_tally` / `coverage_matrix` summarize one report's intake events
and kind-by-state distribution. These views back five of the generated figures
and the manuscript's distributional-views section; none of them is a
completeness, diligence, or negligence score. `expiry_horizon` in particular
returns a refresh schedule for supplied observations and deliberately omits two
classes of naming — one that cannot be dated, and one that has already decayed
— which the refresh-queue figure draws as labeled bands rather than dropping.
That figure is a demonstration fixture over constructed input, not accumulated
review history, and its registry metadata and labels state that explicitly.

White Line is standalone and lives in its own repository. The original four
colors were [Red](https://github.com/docxology/red_line) (refusal and personal
security boundaries), [Black](https://github.com/docxology/black_line)
(disciplined work), [Golden](https://github.com/docxology/golden_line)
(aspiration and direction), and White (absence, withholding, and epistemic
restraint). Current membership belongs to the Line Set declaration, including
[Silver](https://github.com/docxology/silver_line) (memory, custody, succession,
and deliberate lapse/release), [Violet](https://github.com/docxology/violet_line)
(affected-party consent, never inferred from silence), [Blue](https://github.com/docxology/blue_line)
(ongoing stewardship), [Green](https://github.com/docxology/green_line)
(capacity under cultivation), [Copper](https://github.com/docxology/copper_line)
(dimensioned finite resource use, outstanding commitments, and attributed
burdens), and [Iron](https://github.com/docxology/iron_line) (recorded recovery
exercises compared with scenario-specific targets).

The colorless [line_set](https://github.com/docxology/line_set) wrapper declares
membership and shared framing; [Witness Register](https://github.com/docxology/witness_register)
co-registers reports and relations without aggregation. Neither is a color.
Membership does not make a sibling a dependency: each work is its own public
repository, and installation is separate. White Line copies no sibling prose,
registries, or implementation modules and imports none of them. These references
are orientation, not dependencies. Copper does not turn White's gaps into
quantities or prove fair allocation. Missing recovery evidence can be a White
absence; only Iron makes its native target comparisons, without promising future
recovery.

```mermaid
flowchart LR
    O[Supplied observations] --> I[Intake]
    I --> R[Reconciliation]
    R --> S[Scoring]
    S --> W[WhiteReport]
    W --> D[review_directives]
    W --> A[analysis]
    A --> F[figures]
    W --> U[audit]
    F --> U
```

The diagram is a data-flow map, not a claim that observations are complete,
true, safe, authorized, or attributable to any person or cause.

## Quick start

From a fresh clone, install `uv` and the librsvg rasterizer described in the
[development guide](docs/development.md). The repository's `.python-version`
selects Python 3.15 for these commands. The test suite builds figures if
`output/figures/` is missing.

```bash
uv sync --locked
uv run --locked python scripts/check_registry.py
uv run --locked python scripts/build_figures.py
uv run --locked python scripts/check_docs_links.py
uv run --locked pytest tests/ --cov=src --cov-branch --cov-report=term-missing
uv run --locked python scripts/audit_project.py --report
```

`scripts/build_figures.py` needs `rsvg-convert` from librsvg on `PATH`; that is
a system rasterizer, not a Python dependency, and the build says so plainly if
it is missing. On a clean checkout, the manuscript's generated figure links
resolve only after that build; `data/generated_figures.json` declares the
generated targets, and `scripts/check_docs_links.py` reports missing ones with
the `scripts/build_figures.py` remedy rather than as unexplained dead links.

Find the [documentation index](docs/README.md) for the ledger contract and
publication workflow. Build and validate the manuscript from
[its canonical source](docs/manuscript/README.md) with the pinned template
commands in the [development guide](docs/development.md#render-and-validate-the-manuscript).
The [standalone guide](docs/standalone.md) describes checks a single clone can run.
A passing strict post-render audit means the local source and rendered bundle
agree structurally; a source-only zero exit code does not. Neither verifies the
truth of observations.

Agent-facing guidance lives in [AGENTS.md](AGENTS.md) (working contract and
invariants) and the local skill at
[.agents/skills/white-line/SKILL.md](.agents/skills/white-line/SKILL.md)
(operational walkthrough with a worked example and gotchas).

## License and citation

White Line code is licensed under MIT and its documentation/prose under CC BY
4.0; see [LICENSE](LICENSE) and [CITATION.cff](CITATION.cff). Verification
commands live in [docs/verification.md](docs/verification.md), and release
history is in [CHANGELOG.md](CHANGELOG.md).
