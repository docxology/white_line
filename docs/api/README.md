# White Line API

White Line is a Python 3.11+ library. Import supported names from
[`white_line`](../../src/white_line/__init__.py). The package's `__all__` is the
public import inventory. The pages below group those names by the module
that implements them.

| Task | Reference |
| --- | --- |
| Submit observations, interpret findings, and choose follow-up | [Assessment and review](assessment.md) |
| Analyze the report or compare review dates | [Analysis](analysis.md) |
| Archive reports and derive facets, returns, or transport records | [Witness and archive formats](witness.md) |
| Inspect the registry, build figures, or audit an edition | [Project tooling](tooling.md) |

Choose an explicit review date for a reproducible assessment and retain the
producing registry with the report. [Review protocol](../review_protocol.md)
provides worked examples. [Witness contracts](../witness_contracts.md)
explains registry binding, compatibility, and archive limits.

The package operates on supplied records. A finding, directive, tally,
or passing audit establishes only the corresponding record or structural
property under [White Line's claim boundaries](../claim_boundaries.md).
Transport consists of serialized records passed by value. The distribution
provides no network service or installed command entry point. The repository's
local script interfaces are described in [Project tooling](tooling.md).

See the [documentation index](../README.md), [API editing guidance](AGENTS.md),
and [project README](../../README.md).

## Generated symbol index

The [generated index](index.md) lists the public modules, classes, functions,
signatures, and docstrings. It is generated from the source by
`scripts/build_api_docs.py` (AST-based; no imports or network required). Do not
hand-edit it; regenerate after changing public modules or docstrings:

```bash
python scripts/build_api_docs.py --root . --write
python scripts/build_api_docs.py --root . --check
```
