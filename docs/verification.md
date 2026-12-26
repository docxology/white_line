# Verification — white_line

A typed absence ledger for epistemic gaps, ethical restraint, and contemplative negative space, with staged assessment, decay of stale namings, and structural invariant checks.

Run these commands from a clean checkout. They validate repository tests, metadata, manuscript sources, and API documentation without network access unless a command explicitly says otherwise.

## Setup

```bash
uv sync --locked
```

## Primary gate

```bash
uv run pytest tests/ --cov=src --cov-branch --cov-report=term-missing
```

## Additional repository gates

| Surface | Command |
| --- | --- |
| Lint, types, registry, and docs links | `uv run ruff check src tests scripts && uv run mypy src && uv run python scripts/check_registry.py && uv run python scripts/check_docs_links.py` |
| Project audit report | `uv run python scripts/audit_project.py --report` |
| Build manuscript figures (needs rsvg-convert) | `uv run python scripts/build_figures.py` |

## Public-repository standard checks

These repository-local scripts check the metadata and documentation surfaces required by [repository-standard.md](repository-standard.md):

```bash
uv run --no-sync python scripts/check_versioning.py --root .
uv run --no-sync python scripts/check_manuscript.py --root . --validate-only
uv run --no-sync python scripts/check_manuscript.py --root . --render
uv run --no-sync python scripts/check_manuscript.py --root . --check-render
```

- API reference freshness: `uv run --no-sync python scripts/build_api_docs.py --root . --check`

## What each check proves

- `scripts/check_versioning.py` verifies that the version matches across the package metadata, `CITATION.cff`, and the newest released `CHANGELOG.md` heading.
- `scripts/check_manuscript.py` validates `docs/manuscript/config.yaml`, confirms every listed section exists and is non-empty, rejects unresolved `{{token}}`/`<<TOKEN>>` placeholders, and writes or verifies a deterministic SHA-256 render manifest under `output/manuscript/`.
- `scripts/build_api_docs.py --check` (where present) verifies that `docs/api/index.md` matches the generated AST-based source index.
- The repository test gates above cover the domain code and fixtures described in the linked guides.

Record exact command output when changing results, figures, or manuscript claims. Passing these checks establishes the documented structural and test properties; it is not a claim of scientific review.
