# Source data

`claim_ledger.json` records where the manuscript explains each registered
numeric claim; `tests/test_claim_ledger.py` re-derives each value against that
manuscript line and the live package. `formalism_claim_ledger.json` declares
the manuscript's formalism-block labels and facet-lattice numbers so the render
engine's evidence registry resolves the `[@def:...]`/`[@prop:...]`
cross-references. `generated_figures.json` declares the generated figure
targets embedded by the manuscript so a clean checkout can report them as a
`scripts/build_figures.py` prerequisite rather than dead links. These are source
metadata, not observation ledgers. The editable absence registry lives with the
package at
[`src/white_line/data/registry.json`](../src/white_line/data/registry.json)
and is governed by the
[registry data contract](../docs/registry-contract.md).

Keep paths relative to the project and validate the rendered package after
editing. See [AGENTS.md](AGENTS.md), [../docs/reproducibility.md](../docs/reproducibility.md),
[../docs/registry-contract.md](../docs/registry-contract.md), and [../README.md](../README.md).

Project root: [AGENTS.md](../AGENTS.md) and [README.md](../README.md).
