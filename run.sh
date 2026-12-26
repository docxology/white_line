#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
uv run --no-sync python scripts/check_versioning.py --root .
uv run --no-sync python scripts/check_manuscript.py --root . --validate-only
uv run --no-sync python scripts/check_manuscript.py --root . --render
uv run --no-sync python scripts/check_manuscript.py --root . --check-render
uv run --no-sync python scripts/build_api_docs.py --root . --check
# Repository gate: uv run pytest tests/ -q
