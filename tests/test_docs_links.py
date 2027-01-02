"""Focused tests for generated-figure-aware Markdown link auditing."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from white_line.figures import FIGURE_PLATES
from white_line.links import (
    GENERATED_FIGURES_BUILD_COMMAND,
    GENERATED_FIGURES_GENERATOR,
    GENERATED_FIGURES_MANIFEST,
    GENERATED_FIGURES_SCHEMA,
    docs_link_report,
    load_generated_figure_manifest,
    validate_generated_figure_manifest,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _copy_manifest(root: Path) -> Path:
    destination = root / GENERATED_FIGURES_MANIFEST
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(PROJECT_ROOT / GENERATED_FIGURES_MANIFEST, destination)
    return destination


def _write_manuscript_link(root: Path, target: str) -> Path:
    manuscript = root / "docs" / "manuscript"
    manuscript.mkdir(parents=True, exist_ok=True)
    path = manuscript / "01_example.md"
    path.write_text(
        f"# Minimal fixture {{#sec:minimal-fixture}}\n\n![Figure]({target})\n",
        encoding="utf-8",
    )
    return path


def test_generated_figure_manifest_matches_the_registered_plates() -> None:
    manifest, error = load_generated_figure_manifest(PROJECT_ROOT)
    assert error is None
    assert manifest is not None
    assert manifest.schema_version == GENERATED_FIGURES_SCHEMA
    assert manifest.generator == GENERATED_FIGURES_GENERATOR
    assert manifest.build_command == GENERATED_FIGURES_BUILD_COMMAND
    assert "scripts/build_figures.py" in manifest.build_command
    assert manifest.output_directory == "output/figures"
    assert manifest.figures == tuple(f"{plate.name}.png" for plate in FIGURE_PLATES)
    assert len(manifest.figures) == 17


def test_generated_figure_manifest_rejects_bad_schema() -> None:
    document = json.loads(
        (PROJECT_ROOT / GENERATED_FIGURES_MANIFEST).read_text(encoding="utf-8")
    )
    document["schema_version"] = "white-line.generated-figures/9.0"
    with pytest.raises(ValueError, match="schema_version"):
        validate_generated_figure_manifest(document)
    document = json.loads(
        (PROJECT_ROOT / GENERATED_FIGURES_MANIFEST).read_text(encoding="utf-8")
    )
    document["figures"] = ["../outside.png"]
    with pytest.raises(ValueError, match="plain .png filename"):
        validate_generated_figure_manifest(document)


def test_clean_checkout_reports_missing_generated_figures_with_the_build_remedy(
    tmp_path: Path,
) -> None:
    _copy_manifest(tmp_path)
    _write_manuscript_link(tmp_path, "../../output/figures/white_expiry_queue.png")
    assert not (tmp_path / "output" / "figures").exists()

    report = docs_link_report(tmp_path)
    assert report["passed"] is True
    assert report["unresolvable_links"] == []
    assert report["missing_generated"]
    message = report["missing_generated"][0]["message"]
    assert "scripts/build_figures.py" in message
    assert "not built yet" in message
    assert report["warnings"] == [message]
    assert report["generated_figures"]["missing"] == [
        "output/figures/white_expiry_queue.png"
    ]


def test_clean_checkout_without_manifest_still_names_the_build_remedy(
    tmp_path: Path,
) -> None:
    _write_manuscript_link(tmp_path, "../../output/figures/white_expiry_queue.png")
    report = docs_link_report(tmp_path)
    assert report["passed"] is True
    assert report["missing_generated"]
    assert "scripts/build_figures.py" in report["missing_generated"][0]["message"]
    assert report["generated_figures"]["manifest"] is None


def test_built_checkout_passes_when_generated_figures_exist(tmp_path: Path) -> None:
    _copy_manifest(tmp_path)
    _write_manuscript_link(tmp_path, "../../output/figures/white_expiry_queue.png")
    built = PROJECT_ROOT / "output" / "figures" / "white_expiry_queue.png"
    assert built.is_file(), built
    figure_dir = tmp_path / "output" / "figures"
    figure_dir.mkdir(parents=True)
    shutil.copyfile(built, figure_dir / built.name)

    report = docs_link_report(tmp_path)
    assert report["passed"] is True
    assert report["unresolvable_links"] == []
    assert report["missing_generated"] == []
    assert report["warnings"] == []
    assert report["generated_figures"]["present"] == [
        "output/figures/white_expiry_queue.png"
    ]


def test_undeclared_output_figure_remains_an_unexplained_dead_link(
    tmp_path: Path,
) -> None:
    _copy_manifest(tmp_path)
    _write_manuscript_link(tmp_path, "../../output/figures/not_registered.png")

    report = docs_link_report(tmp_path)
    assert report["passed"] is False
    assert report["unresolvable_links"] == [
        "docs/manuscript/01_example.md -> ../../output/figures/not_registered.png"
    ]
    assert report["missing_generated"] == []
    assert any("points at nothing" in error for error in report["errors"])


def test_check_docs_links_script_reports_clean_checkout_prerequisite(
    tmp_path: Path,
) -> None:
    _copy_manifest(tmp_path)
    _write_manuscript_link(tmp_path, "../../output/figures/white_expiry_queue.png")
    completed = subprocess.run(
        [
            sys.executable,
            "scripts/check_docs_links.py",
            "--project-root",
            str(tmp_path),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    payload = json.loads(completed.stdout)
    assert payload["passed"] is True
    assert any("scripts/build_figures.py" in item for item in payload["warnings"])


def test_check_docs_links_script_fails_for_an_unexplained_dead_link(
    tmp_path: Path,
) -> None:
    _copy_manifest(tmp_path)
    _write_manuscript_link(tmp_path, "../../docs/ghost.md")
    completed = subprocess.run(
        [
            sys.executable,
            "scripts/check_docs_links.py",
            "--project-root",
            str(tmp_path),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 1, completed.stderr
    payload = json.loads(completed.stdout)
    assert payload["passed"] is False
    assert any("points at nothing" in error for error in payload["errors"])


@pytest.mark.parametrize("root_is_file", [False, True])
def test_check_docs_links_rejects_an_invalid_root(
    tmp_path: Path, root_is_file: bool
) -> None:
    root = tmp_path / "not-a-project"
    if root_is_file:
        root.write_text("A file, not a project directory.\n", encoding="utf-8")

    completed = subprocess.run(
        [
            sys.executable,
            "scripts/check_docs_links.py",
            "--project-root",
            str(root),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 1, completed.stderr
    payload = json.loads(completed.stdout)
    assert payload["passed"] is False
    assert payload["scanned_files"] == 0
    assert payload["errors"] == [f"project root is not a directory: {root.resolve()}"]


@pytest.mark.parametrize(("fence", "other"), [("````", "~~~~"), ("~~~~", "````")])
def test_links_before_and_after_fenced_examples(
    tmp_path: Path, fence: str, other: str
) -> None:
    (tmp_path / "README.md").write_text(
        "[before](before.md)\n"
        f"  {fence}markdown\n"
        "[example](./placeholder.md)\n"
        f"{other}\n"
        f"{fence[:-1]}\n"
        f"{fence} still code\n"
        "[another](inside.md)\n"
        f"   {fence}{fence[0]} \t\n"
        "- A list\n"
        "    - [after](after.md)\n",
        encoding="utf-8",
    )

    report = docs_link_report(tmp_path)

    assert report["passed"] is False
    assert report["unresolvable_links"] == [
        "README.md -> before.md",
        "README.md -> after.md",
    ]


def test_links_cannot_span_a_fenced_block(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text(
        "[unfinished\n```\ncode\n```\n](fake.md)\n"
        "[real\nlabel](missing.md#section)\n"
        "~~~\n[unclosed fence](example.md)\n",
        encoding="utf-8",
    )
    assert docs_link_report(tmp_path)["unresolvable_links"] == [
        "README.md -> missing.md"
    ]


def test_reference_links_find_missing_targets_and_ignore_unused_definitions(tmp_path):
    (tmp_path / "README.md").write_text(
        "[referenced][Broken Ref] and [short] and [collapsed][]\n\n"
        "[broken ref]: <missing.md#section>\n"
        "[short]: other.md\n"
        "[collapsed]: third.md\n"
        "[unused]: never-followed.md\n",
        encoding="utf-8",
    )

    assert docs_link_report(tmp_path)["unresolvable_links"] == [
        "README.md -> missing.md",
        "README.md -> other.md",
        "README.md -> third.md",
    ]


def test_link_syntax_inside_inline_code_is_literal(tmp_path):
    (tmp_path / "README.md").write_text(
        "Show `[example](no-file.md)` and `[literal]`.\n\n"
        "[literal]: unused.md\n"
        "[a `code` label](actual.md)\n",
        encoding="utf-8",
    )
    assert docs_link_report(tmp_path)["unresolvable_links"] == [
        "README.md -> actual.md"
    ]


def test_relative_paths_support_percent_encoding_and_balanced_parentheses(
    tmp_path: Path,
) -> None:
    for name in ("review notes.txt", "figures(1).svg", "appendix#two.txt"):
        (tmp_path / name).touch()
    readme = tmp_path / "README.md"
    readme.write_text(
        "[notes](review%20notes.txt#heading)\n"
        "[plate](figures(1).svg 'figure title')\n"
        "[escaped](figures\\(1\\).svg)\n"
        "[angle](<review notes.txt>)\n"
        "[appendix][anchor]\n\n"
        "[anchor]: appendix%23two.txt\n",
        encoding="utf-8",
    )
    assert docs_link_report(tmp_path)["passed"]
    (tmp_path / "figures(1).svg").unlink()
    assert any(
        "figures(1).svg" in error for error in docs_link_report(tmp_path)["errors"]
    )
