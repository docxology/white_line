"""Check relative Markdown links and generated-figure prerequisites."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from white_line.links import docs_link_report

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Print the link audit and exit non-zero only for unexplained link errors.

    Missing generated figures declared in ``data/generated_figures.json`` are
    reported clearly with the ``scripts/build_figures.py`` remedy, because a
    clean checkout legitimately has no ``output/figures/`` until that build
    runs.
    """

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root",
        type=Path,
        default=PROJECT_ROOT,
        help="project tree whose Markdown links to audit",
    )
    args = parser.parse_args()
    report = docs_link_report(args.project_root.resolve())
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
