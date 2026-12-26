# Testing

The test suite is part of the tracked source and should run offline with real files or deterministic fixtures.

```bash
uv sync --locked
uv run pytest tests/ --cov=src --cov-branch --cov-report=term-missing
```

## Related gates

```bash
uv run ruff check src tests scripts && uv run mypy src && uv run python scripts/check_registry.py && uv run python scripts/check_docs_links.py
uv run python scripts/audit_project.py --report
uv run python scripts/build_figures.py
```

See [../verification.md](../verification.md) for expected scope and
[../manuscript/README.md](../manuscript/README.md) for manuscript checks.
