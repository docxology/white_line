"""Version agreement, canonical citation URLs, licensing, and disclosure boundaries."""

from __future__ import annotations

import json
import re
from pathlib import Path

from white_line import __version__
from white_line.figures.legibility import manuscript_dir

ROOT = Path(__file__).resolve().parents[1]
CITATION = ROOT / "CITATION.cff"
ZENODO = ROOT / ".zenodo.json"
CONFIG = manuscript_dir(ROOT) / "config.yaml"
LICENSE = ROOT / "LICENSE"
PUBLICATION = ROOT / "docs" / "publication.md"

SELF = "white_line"
SIBLINGS = ("red_line", "black_line", "golden_line", "line_set", "witness_register")
PUBLIC_SIBLINGS = (
    "silver_line",
    "violet_line",
    "blue_line",
    "green_line",
    "copper_line",
    "iron_line",
)
ACTIVE_SIBLING_SURFACES = (
    ROOT / "README.md",
    ZENODO,
    ROOT / "docs" / "README.md",
    PUBLICATION,
    ROOT / "docs" / "standalone.md",
    CONFIG.parent / "01b_line_set_relationship.md",
)


def _config_field(section: str, name: str) -> str:
    text = CONFIG.read_text(encoding="utf-8")
    in_section = False
    for line in text.splitlines():
        if line.strip() and not line.startswith((" ", "#")):
            in_section = line.strip() == f"{section}:"
            continue
        if in_section:
            match = re.match(rf'\s+{re.escape(name)}:\s*"([^"]+)"\s*$', line)
            if match:
                return match.group(1)
    raise AssertionError(f"{section}.{name} not found in docs/manuscript/config.yaml")


def _config_paper_version() -> str:
    return _config_field("paper", "version")


def _cff_identifiers(kind: str) -> list[str]:
    pattern = re.compile(
        rf"^[ \t]*- type: {re.escape(kind)}[ \t]*\n"
        rf'[ \t]*value: "([^"]+)"[ \t]*$',
        re.MULTILINE,
    )
    return pattern.findall(CITATION.read_text(encoding="utf-8"))


def _cff_reference_has(version: str, doi: str) -> bool:
    for entry in CITATION.read_text(encoding="utf-8").split("\n  - type:")[1:]:
        if f'version: "{version}"' in entry and f'doi: "{doi}"' in entry:
            return True
    return False


def _cff_field(name: str) -> str:
    for line in CITATION.read_text(encoding="utf-8").splitlines():
        match = re.match(rf'{name}:\s*"([^"]+)"\s*$', line)
        if match:
            return match.group(1)
    raise AssertionError(f"{name} not found in CITATION.cff")


def test_the_four_version_statements_agree() -> None:
    """Package, manuscript, CITATION.cff, and .zenodo.json state one version."""

    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    assert _cff_field("version") == __version__
    assert zenodo["version"] == __version__
    assert _config_paper_version() == __version__


def test_archived_and_previous_archive_identifiers_agree() -> None:
    """Current and prior archive DOIs agree across metadata and publication."""

    archived_version = _config_field("publication", "archived_version")
    archived_doi = _config_field("publication", "archived_version_doi")
    previous_doi = _config_field("publication", "previous_version_doi")
    legacy_doi = "10.5281/zenodo.24069434"
    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    publication = PUBLICATION.read_text(encoding="utf-8")

    assert archived_version == "0.9.2"
    assert archived_version != __version__
    assert _config_field("publication", "release_status") == "unreleased"
    assert archived_doi == "10.5281/zenodo.24124429"
    assert archived_doi not in _cff_identifiers("doi")
    assert _cff_reference_has(archived_version, archived_doi)
    current, historical = CITATION.read_text(encoding="utf-8").split("references:", 1)
    assert "date-released:" not in current
    assert 'date-released: "2026-11-09"' in historical.split("  - type: software")[1]
    assert _cff_reference_has("0.9.1", legacy_doi)
    assert _cff_reference_has("0.7.0", previous_doi)
    related = {
        item["identifier"]
        for item in zenodo["related_identifiers"]
        if item["scheme"] == "doi"
    }
    assert {archived_doi, legacy_doi, previous_doi} <= related
    for doi in (archived_doi, legacy_doi, previous_doi):
        assert doi in zenodo["notes"]
        assert doi in publication
    assert "0.9.2" in zenodo["notes"]
    assert "0.9.1" in zenodo["notes"]
    assert "0.7.0" in zenodo["notes"]


def test_active_surfaces_link_public_sibling_repositories() -> None:
    """The six current peers link to their public repositories, not access gates."""

    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    related_urls = {
        item["identifier"]
        for item in zenodo["related_identifiers"]
        if item["scheme"] == "url"
    }
    for sibling in (*PUBLIC_SIBLINGS, "line_set"):
        assert f"https://github.com/docxology/{sibling}" in related_urls, sibling
    for path in ACTIVE_SIBLING_SURFACES:
        text = path.read_text(encoding="utf-8")
        assert "access-controlled" not in text.lower(), path
        assert "https://github.com/docxology/line_set" in text, path
        for sibling in PUBLIC_SIBLINGS:
            url = f"https://github.com/docxology/{sibling}"
            assert url in text, (path.name, sibling)


def test_manuscript_cover_image_resolves_from_manuscript_directory() -> None:
    text = CONFIG.read_text(encoding="utf-8")
    match = re.search(
        r'^[ \t]+cover:[ \t]*\n[ \t]+image:[ \t]*"([^"]+)"[ \t]*$',
        text,
        re.MULTILINE,
    )
    assert match
    resolved = (CONFIG.parent / match.group(1)).resolve()
    expected = (ROOT / "output" / "figures" / "white_cover_art.png").resolve()
    assert resolved == expected


def test_the_citation_names_this_repository_exactly() -> None:
    expected = f"https://github.com/docxology/{SELF}"
    assert _cff_field("repository-code") == expected
    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    supplements = [
        item["identifier"]
        for item in zenodo["related_identifiers"]
        if item["relation"] == "isSupplementTo"
    ]
    assert supplements == [expected]


def test_retained_citation_cohort_uses_canonical_urls() -> None:
    """Every retained citation reference uses its canonical public URL."""

    citation = CITATION.read_text(encoding="utf-8")
    zenodo = json.loads(ZENODO.read_text(encoding="utf-8"))
    identifiers = {item["identifier"] for item in zenodo["related_identifiers"]}
    for sibling in SIBLINGS:
        url = f"https://github.com/docxology/{sibling}"
        assert f'repository-code: "{url}"' in citation, sibling
        assert url in identifiers, sibling


def test_the_license_declares_both_halves() -> None:
    text = LICENSE.read_text(encoding="utf-8")
    assert "MIT License" in text
    assert "CC BY 4.0" in text or "CC-BY-4.0" in text
    assert "creativecommons.org/licenses/by/4.0" in text
    assert "Permission is hereby granted, free of charge" in text


def test_no_absolute_local_path_is_shipped() -> None:
    """A path from the author's machine is both noise and a small leak."""

    skip_dirs = {
        ".git",
        ".venv",
        "output",
        "htmlcov",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        "node_modules",
    }
    text_suffixes = {
        ".py",
        ".md",
        ".toml",
        ".cff",
        ".json",
        ".yaml",
        ".yml",
        ".bib",
        ".txt",
        ".sh",
        ".cfg",
    }
    offenders = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix not in text_suffixes:
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.name == "test_publication_metadata.py":
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        # Derive the machine-local prefix at runtime to avoid hardcoding
        # a path literal that would trip the lexical no-local-path guards.
        _home_parent = str(Path.home().parent) + "/"
        if _home_parent in content:
            offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, f"absolute local paths in: {offenders}"


def test_codemeta_matches_release_metadata_and_both_licenses() -> None:
    meta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
    assert meta["name"] == SELF
    assert meta["version"] == __version__
    assert meta["codeRepository"] == f"https://github.com/docxology/{SELF}"
    assert (
        meta["description"]
        == "An absence ledger for unknowns, restraint, and negative space"
    )
    assert "datePublished" not in meta and "dateCreated" not in meta
    assert meta["dateModified"] == _config_field("paper", "date")
    assert meta["dateModified"] == "-".join(__version__.split(".")[:3])
    assert set(meta["license"]) == {
        "https://spdx.org/licenses/MIT",
        "https://spdx.org/licenses/CC-BY-4.0",
    }


def test_pyproject_declares_pep639_dual_license() -> None:
    import tomllib

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert project["project"]["license"] == "MIT AND CC-BY-4.0"
    assert project["project"]["license-files"] == ["LICENSE"]
    assert "setuptools>=77" in project["build-system"]["requires"]


def test_package_version_declarations_agree() -> None:
    from white_line.version import __version__ as version_module_value

    assert version_module_value == __version__
    source = (ROOT / "src" / "white_line" / "__init__.py").read_text(encoding="utf-8")
    assert f'__version__ = "{__version__}"' in source
