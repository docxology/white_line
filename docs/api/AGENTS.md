# API reference guidance

Follow [documentation ownership](../AGENTS.md) and the
[package contract](../../src/white_line/AGENTS.md).
Check supported imports against
[`white_line.__all__`](../../src/white_line/__init__.py) and verify descriptions
against the source owner and its tests. Keep compatibility imports
and submodule-only helpers explicit.

Document what each operation receives, returns, and checks. Apply the
[claim boundaries](../claim_boundaries.md) to all examples and descriptions.
Keep executable review recipes in [Review protocol](../review_protocol.md)
and publication commands in [Development](../development.md).

Start at the [API index](README.md), then use the
[native and publication gates](../development.md) when qualifying changes.
