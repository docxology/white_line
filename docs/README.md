# White Line documentation

This folder explains the source contract and publication workflow. Start with
[architecture.md](architecture.md) for the executable model, then read
[review_protocol.md](review_protocol.md) before interpreting a report. The
technical folder contract is [AGENTS.md](AGENTS.md); repository orientation is
the root [README.md](../README.md) and its working rules are in
[AGENTS.md](../AGENTS.md).

- [Python API and local tooling](api/README.md) describes imports, report and transport formats, and CLI behavior.
- [Development](development.md) covers setup, verification, and the pinned
  render and validation commands.
- [Manuscript source](manuscript/README.md) indexes the White Line paper, its
  bibliography, and its configuration.
- [Publication and citation](publication.md) records identifiers and deposit
  requirements.
- [Standalone use](standalone.md) describes what an independent clone can run.
- [Release notes](releases/README.md) and the [project log](TODO.md) record prior
  checks and current work.
- [architecture.md](architecture.md) — module layout, the staged
  `assess_absence` semantics, report traceability, typed intake events, the
  review protocol, the invariant battery with defined-defect detection tests, and
  the registry digest/manifest.
- [review_protocol.md](review_protocol.md) — the human follow-up loop and its
  explicit non-claims.
- [reproducibility.md](reproducibility.md) — source, figure, render, and audit
  ordering for a reviewable publication bundle.
- [registry-contract.md](registry-contract.md) — the versioned editable
  registry data file, validation rules, canonical digest binding, and edit
  workflow.
- [visual_language.md](visual_language.md) — the editorial visual system,
  non-claim safeguards, and preview/promotion workflow for generated figures.
- [scholarship_map.md](scholarship_map.md) — the scholarship-to-design
  translation and explicit boundaries around what the package does not claim
  to solve.
- [Witness contracts](witness_contracts.md) describes report archives and validation.
- [claim_boundaries.md](claim_boundaries.md) — the release claim register,
  evidence classes, and explicit empirical non-claims.
- [correspondence.md](correspondence.md) — external design reviews received
  and the adopted/deferred/declined decision record.
- [Dated review records](reviews/README.md) — the independent audit and its response.
- [AGENTS.md](AGENTS.md) — technical ownership, document boundaries, and
  verification commands for this folder.

The typed vocabulary lives in `src/white_line/model/`, the eleven-record
ledger in `src/white_line/registry.py` loaded from package data
`src/white_line/data/registry.json`, the staged assessor in
`src/white_line/assessor.py`, the structural checks in
`src/white_line/invariants.py`, and the canonical serialization plus review
manifest in `src/white_line/serialization.py`. The bounded human follow-up
protocol lives in `src/white_line/protocol.py`. Pure descriptive analyses —
decay-horizon sweeps (`decay_timeline`, `decay_transition_offsets`), the
ordered-pair conflict table (`reconciliation_matrix`), and per-report
distributions (`events_tally`, `coverage_matrix`, `expiry_horizon`) — live in
`src/white_line/analysis.py`; they are computed through `assess_absence` and
back five of the generated figures plus the manuscript's distributional-views
section. The witness layer lives beside them: the state factorization in
`src/white_line/facets.py`, return contracts in `src/white_line/returns.py`,
and the cross-instrument report envelope in `src/white_line/envelope.py`,
pointing at the complete-report serialization in
`src/white_line/serialization.py`. Two shipped batteries —
`invariant_defect_battery` in
`src/white_line/invariants.py` and `scoring_branch_battery` in
`src/white_line/worked_examples.py` — run the structural checks against planted
defects and the scoring rule against one input per branch, and back two more
figures. `src/white_line/formalism.py` reads the manuscript's fenced
definition and proposition blocks the way the renderer's numbering filter does,
so the audit and the tests share one reading of them.
`white_line.figures.build_figures` writes its assets to `output/figures/`, and
`white_line.audit.audit_project` checks source/render agreement;
`scripts/build_figures.py` and `scripts/audit_project.py` are their
command-line entry points. `white_line.links.docs_link_report` audits relative
Markdown links with the generated-figure manifest at
`data/generated_figures.json`; `scripts/check_docs_links.py` is its
command-line entry point. The plate count lives in
[development.md](development.md) and in `tests/test_figures.py`, the only two
places to update when a plate is added.

Agent-facing operating guidance: the repository-root [AGENTS.md](../AGENTS.md)
(working contract and invariants) and the local skill at
[.agents/skills/white-line/SKILL.md](../.agents/skills/white-line/SKILL.md).

Boundaries and cross-references among the works are stated inside this
repository in
[manuscript/01b_line_set_relationship.md](manuscript/01b_line_set_relationship.md).
The original four colors are Red, Black, Golden, and White. Current membership
belongs to the
[line_set](https://github.com/docxology/line_set) wrapper for declared membership
and shared framing. The other public instrument repositories are
[Silver](https://github.com/docxology/silver_line),
[Violet](https://github.com/docxology/violet_line),
[Blue](https://github.com/docxology/blue_line),
[Green](https://github.com/docxology/green_line),
[Copper](https://github.com/docxology/copper_line), and
[Iron](https://github.com/docxology/iron_line).
[Witness Register](https://github.com/docxology/witness_register)
co-registers reports and relations without aggregation and is not a color.
Installation is separate from membership. Nothing here imports or depends on a
sibling instrument. Copper's dimensioned resource accounting does not quantify
White's gaps or prove fair allocation. Missing recovery evidence can be a White
absence; Iron's recorded scenario-target comparisons do not promise recovery.

## Repository-standard documentation

- [Documentation index](documentation-index.md) — complete index of documents under `docs/`.
- [Repository standard](repository-standard.md) — the docxology public-repository standard followed here.
- [Verification](verification.md) — exact reproducible verification commands and what they prove.
- Guides: [getting started](guides/getting-started.md), [testing](guides/testing.md), [manuscript rendering](guides/manuscript-rendering.md), [versioning and releases](guides/versioning-and-releases.md).
- [Manuscript](manuscript/README.md) · [API reference](api/README.md) · [Release notes v0.9.2](releases/v0.9.2.md)
