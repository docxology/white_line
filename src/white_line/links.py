"""Check repository-relative Markdown links with a generated-figure allowlist.

The manuscript embeds plates as ``../../output/figures/<name>.png``. The
``output/`` directory is generated and git-ignored, so a clean checkout has no
plates until ``scripts/build_figures.py`` runs. This module keeps those targets
distinct from unexplained dead links: a target declared in
``data/generated_figures.json`` that is merely absent is reported with the build
command, while an undeclared or otherwise missing target remains an error.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
from typing import Any, cast
from urllib.parse import unquote

from .formalism import _markdown_lines, _mask_code

#: Manifest of the generated figure targets manuscript links may name.
GENERATED_FIGURES_MANIFEST = "data/generated_figures.json"
GENERATED_FIGURES_SCHEMA = "white-line.generated-figures/1.0"
GENERATED_FIGURES_GENERATOR = "scripts/build_figures.py"
GENERATED_FIGURES_BUILD_COMMAND = "uv run --locked python scripts/build_figures.py"
GENERATED_FIGURES_DIRECTORY = "output/figures"

#: Report schema for the link audit output.
LINKS_REPORT_SCHEMA = "1.0"

#: Generated, vendored, or cache directories that are not source of truth.
SKIP_DIRECTORIES = frozenset(
    {
        ".git",
        ".venv",
        ".pytest_cache",
        ".ruff_cache",
        ".mypy_cache",
        ".benchmarks",
        "__pycache__",
        "output",
        "htmlcov",
        "build",
        "dist",
        "node_modules",
    }
)

MARKDOWN_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_INLINE_OPEN_RE = re.compile(r"(?<!\\)\[(?:\\.|[^\\\]])*\]\(")
_ANGLE_TARGET_RE = re.compile(r"<((?:\\.|[^<>\\\n])*)>")
_LINK_END_RE = re.compile(
    r"""(?:\s+(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\)))?\s*\)"""
)
_ESCAPED_PUNCTUATION_RE = re.compile(r"\\([\x21-\x2f\x3a-\x40\x5b-\x60\x7b-\x7e])")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")

_REFERENCE_DEFINITION_RE = re.compile(
    r"^ {0,3}\[([^\[\]\n]+)\]:[ \t]*(?:<([^>\n]+)>|([^\s<>]+))[^\n]*$",
    re.MULTILINE,
)
_REFERENCE_USE_RE = re.compile(r"(?<!\\)\[([^\[\]\n]+)\](?:\[([^\[\]\n]*)\])?")


_MANIFEST_FIELDS = (
    "schema_version",
    "generator",
    "build_command",
    "output_directory",
    "figures",
)


@dataclass(frozen=True)
class GeneratedFigureManifest:
    """Validated declaration of figures produced by ``scripts/build_figures.py``."""

    schema_version: str
    generator: str
    build_command: str
    output_directory: str
    figures: tuple[str, ...]

    def allows(self, relative_target: str) -> bool:
        """Whether a root-relative POSIX path names a declared generated figure."""

        prefix = f"{self.output_directory}/"
        if not relative_target.startswith(prefix):
            return False
        return relative_target[len(prefix) :] in self.figures

    def prerequisite_message(
        self, relative_target: str, source: str, project_root: Path
    ) -> str:
        """Name the missing generated target, its source, and the build remedy."""

        target_path = project_root / relative_target
        return (
            f"{relative_target} (referenced by {source}) is a generated figure "
            f"that is not built yet; run `{self.build_command}` "
            f"(from {project_root}) to build it before linking or rendering; "
            f"missing file: {target_path}"
        )


def validate_generated_figure_manifest(document: object) -> GeneratedFigureManifest:
    """Validate the generated-figure manifest and return its typed contents."""

    errors: list[str] = []
    if not isinstance(document, dict):
        raise ValueError(f"{GENERATED_FIGURES_MANIFEST} must contain a JSON object")
    missing = [field for field in _MANIFEST_FIELDS if field not in document]
    unknown = sorted(set(document) - set(_MANIFEST_FIELDS))
    if missing:
        errors.append(f"missing required fields: {missing}")
    if unknown:
        errors.append(f"unknown fields: {unknown}")

    schema_version = document.get("schema_version")
    if schema_version != GENERATED_FIGURES_SCHEMA:
        errors.append(
            f"schema_version must be {GENERATED_FIGURES_SCHEMA!r}, "
            f"got {schema_version!r}"
        )

    generator = document.get("generator")
    if generator != GENERATED_FIGURES_GENERATOR:
        errors.append(
            f"generator must be {GENERATED_FIGURES_GENERATOR!r}, got {generator!r}"
        )

    build_command = document.get("build_command")
    if (
        not isinstance(build_command, str)
        or GENERATED_FIGURES_GENERATOR not in build_command
    ):
        errors.append(
            f"build_command must name {GENERATED_FIGURES_GENERATOR!r}, "
            f"got {build_command!r}"
        )

    output_directory = document.get("output_directory")
    if output_directory != GENERATED_FIGURES_DIRECTORY:
        errors.append(
            f"output_directory must be {GENERATED_FIGURES_DIRECTORY!r}, "
            f"got {output_directory!r}"
        )

    figures_value = document.get("figures")
    figures: list[str] = []
    if not isinstance(figures_value, list) or not figures_value:
        errors.append("figures must be a non-empty JSON array")
    else:
        seen: set[str] = set()
        for index, value in enumerate(figures_value):
            where = f"figures[{index}]"
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{where} must be a non-empty string")
                continue
            if Path(value).name != value or not value.endswith(".png"):
                errors.append(f"{where} must be a plain .png filename, got {value!r}")
                continue
            if value in seen:
                errors.append(f"{where} duplicates figure {value!r}")
                continue
            seen.add(value)
            figures.append(value)

    if errors:
        raise ValueError(
            f"{GENERATED_FIGURES_MANIFEST} failed validation: " + "; ".join(errors)
        )
    return GeneratedFigureManifest(
        schema_version=cast(str, schema_version),
        generator=cast(str, generator),
        build_command=cast(str, build_command),
        output_directory=cast(str, output_directory),
        figures=tuple(figures),
    )


def load_generated_figure_manifest(
    project_root: Path,
) -> tuple[GeneratedFigureManifest | None, str | None]:
    """Read the manifest if present; return ``(manifest, error)``."""

    path = project_root / GENERATED_FIGURES_MANIFEST
    if not path.is_file():
        return None, None
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"{GENERATED_FIGURES_MANIFEST} is unreadable JSON: {exc}"
    try:
        return validate_generated_figure_manifest(document), None
    except ValueError as exc:
        return None, str(exc)


def _default_generated_figure_manifest() -> GeneratedFigureManifest:
    """Return the allowlist derived from the registered plate definitions."""

    from .figures import FIGURE_PLATES

    return GeneratedFigureManifest(
        schema_version=GENERATED_FIGURES_SCHEMA,
        generator=GENERATED_FIGURES_GENERATOR,
        build_command=GENERATED_FIGURES_BUILD_COMMAND,
        output_directory=GENERATED_FIGURES_DIRECTORY,
        figures=tuple(f"{plate.name}.png" for plate in FIGURE_PLATES),
    )


def source_markdown_files(root: Path) -> list[Path]:
    """Every Markdown source under *root*, excluding generated trees."""

    found: list[Path] = []
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_DIRECTORIES for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            found.append(path)
    return found


def _reference_key(label: str) -> str:
    return " ".join(label.split()).casefold()


def _inline_links(block: str) -> list[tuple[int, int, str]]:
    links: list[tuple[int, int, str]] = []
    for opening in _INLINE_OPEN_RE.finditer(block):
        if links and opening.start() < links[-1][1]:
            continue
        start = opening.end()
        while start < len(block) and block[start] in " \t":
            start += 1
        if angle := _ANGLE_TARGET_RE.match(block, start):
            target, end = angle[1], angle.end()
        else:
            end = start
            depth = 0
            while end < len(block):
                char = block[end]
                if char.isspace() or char in "<>" or (char == ")" and depth == 0):
                    break
                if char == "\\" and _ESCAPED_PUNCTUATION_RE.match(block, end):
                    end += 2
                    continue
                if char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
                end += 1
            if depth:
                continue
            target = block[start:end]
        if closing := _LINK_END_RE.match(block, end):
            links.append((opening.start(), closing.end(), target))
    return links


def relative_link_targets(path: Path) -> list[str]:
    """Return active inline and reference-style relative link targets."""

    lines = _markdown_lines(path.read_text(encoding="utf-8"))
    # Mask inline code without masking a link on an indented list continuation.
    # Keep prose blocks separate so link syntax cannot cross a fenced example.
    blocks = [
        _mask_code("".join(line for line, _ in block), strip_indented=False)
        for fenced, block in groupby(lines, key=lambda pair: pair[1])
        if not fenced
    ]
    definitions: dict[str, str] = {}
    prose_blocks = []
    for block in blocks:
        for match in _REFERENCE_DEFINITION_RE.finditer(block):
            label, angle, bare = match.groups()
            definitions.setdefault(_reference_key(label), angle or bare)
        prose_blocks.append(_REFERENCE_DEFINITION_RE.sub("", block))

    targets = []
    for block in prose_blocks:
        inline = _inline_links(block)
        links = [(start, target) for start, _, target in inline]
        reference_text = list(block)
        for start, end, _ in inline:
            reference_text[start:end] = " " * (end - start)
        for match in _REFERENCE_USE_RE.finditer("".join(reference_text)):
            key = _reference_key(match[2] or match[1])
            if key in definitions:
                links.append((match.start(), definitions[key]))
        for _, target in sorted(links):
            target = _ESCAPED_PUNCTUATION_RE.sub(r"\1", target)
            if target.startswith("#") or SCHEME_RE.match(target):
                continue
            if bare := target.split("#", 1)[0]:
                targets.append(unquote(bare))
    return targets


def docs_link_report(project_root: Path) -> dict[str, Any]:
    """Audit relative Markdown links and generated-figure prerequisites.

    ``passed`` requires a directory and no escaping or unexplained unresolved links.
    Missing generated figures declared in the manifest are reported in
    ``missing_generated`` and ``warnings`` with the build command, not as dead
    links. A present generated figure renders as an ordinary passing link.
    """

    root = project_root.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    escaping: list[str] = []
    unresolvable: list[str] = []
    missing_generated: list[dict[str, str]] = []
    present_generated: set[str] = set()
    missing_targets: set[str] = set()

    manifest_present = (root / GENERATED_FIGURES_MANIFEST).is_file()
    manifest, manifest_error = load_generated_figure_manifest(root)
    if manifest_error is not None:
        errors.append(manifest_error)
    if manifest is None and manifest_error is None:
        manifest = _default_generated_figure_manifest()

    if root.is_dir():
        markdown_files = source_markdown_files(root)
    else:
        markdown_files = []
        errors.append(f"project root is not a directory: {root}")

    for path in markdown_files:
        source = path.relative_to(root).as_posix()
        for target in relative_link_targets(path):
            resolved = (path.parent / target).resolve()
            try:
                relative = resolved.relative_to(root).as_posix()
            except ValueError:
                escaping.append(f"{source} -> {target}")
                continue
            if manifest is not None and manifest.allows(relative):
                if resolved.is_file():
                    present_generated.add(relative)
                    continue
                if relative not in missing_targets:
                    missing_targets.add(relative)
                    warnings.append(
                        manifest.prerequisite_message(relative, source, root)
                    )
                missing_generated.append(
                    {
                        "source": source,
                        "target": target,
                        "relative_target": relative,
                        "message": manifest.prerequisite_message(
                            relative, source, root
                        ),
                    }
                )
                continue
            if not resolved.exists():
                dead = f"{source} -> {target}"
                unresolvable.append(dead)
                errors.append(
                    f"relative Markdown link points at nothing: {dead}; "
                    f"if this is a generated figure, declare it in "
                    f"{GENERATED_FIGURES_MANIFEST} and build with "
                    f"{GENERATED_FIGURES_GENERATOR}"
                )

    errors.extend(
        f"relative Markdown link escapes the repository: {item}" for item in escaping
    )
    return {
        "schema_version": LINKS_REPORT_SCHEMA,
        "passed": not errors,
        "errors": errors,
        "warnings": warnings,
        "escaping_links": escaping,
        "unresolvable_links": unresolvable,
        "missing_generated": missing_generated,
        "generated_figures": {
            "manifest": GENERATED_FIGURES_MANIFEST if manifest_present else None,
            "build_command": (
                manifest.build_command
                if manifest is not None
                else GENERATED_FIGURES_BUILD_COMMAND
            ),
            "present": sorted(present_generated),
            "missing": sorted(missing_targets),
        },
        "scanned_files": len(markdown_files),
    }


__all__ = [
    "GENERATED_FIGURES_BUILD_COMMAND",
    "GENERATED_FIGURES_DIRECTORY",
    "GENERATED_FIGURES_GENERATOR",
    "GENERATED_FIGURES_MANIFEST",
    "GENERATED_FIGURES_SCHEMA",
    "GeneratedFigureManifest",
    "LINKS_REPORT_SCHEMA",
    "MARKDOWN_LINK_RE",
    "SCHEME_RE",
    "SKIP_DIRECTORIES",
    "docs_link_report",
    "load_generated_figure_manifest",
    "relative_link_targets",
    "source_markdown_files",
    "validate_generated_figure_manifest",
]
