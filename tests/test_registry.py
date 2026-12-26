"""Registry shape: counts, ordering, kind coverage, and versioning."""

import json
from dataclasses import replace
from importlib.metadata import version as installed_version
from pathlib import Path
import re

import pytest
from white_line.figures.legibility import manuscript_dir
from white_line import (
    LEDGER_VERSION,
    LEDGER_VERSION_DIGEST,
    WHITE_RECORDS,
    AbsenceKind,
    AbsenceState,
    RegistryValidationError,
    __version__,
    all_ledger_checks,
    assess_absence,
    load_registry_data,
    record_ids,
    records_by_kind,
    registry_digest,
    validate_registry_document,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_DATA = PROJECT_ROOT / "src" / "white_line" / "data" / "registry.json"
EXPECTED_RECORD_IDS = (
    "unobserved-dependency",
    "unmeasured-uncertainty",
    "missing-null-results",
    "unasked-question",
    "withheld-material",
    "silenced-perspective",
    "uncredited-labor",
    "unacknowledged-limit",
    "negative-space",
    "fallow-ground",
    "ineffable-remainder",
)
EXPECTED_PINNED_DIGEST = (
    "11047a641a8e80c985f2bbd8a45b67a0e67048b235020aa52aa46da1cc02682a"
)


def test_registry_has_eleven_records_covering_every_kind() -> None:
    assert len(WHITE_RECORDS) == 11
    assert {record.kind for record in WHITE_RECORDS} == set(AbsenceKind)


def test_record_ids_are_unique_and_in_registry_order() -> None:
    ids = record_ids()
    assert len(ids) == len(set(ids))
    assert ids == tuple(record.id for record in WHITE_RECORDS)


def test_records_by_kind_partitions_the_registry() -> None:
    grouped = records_by_kind()
    assert set(grouped) == set(AbsenceKind)
    regrouped = [record for kind in AbsenceKind for record in grouped[kind]]
    assert sorted(record.id for record in regrouped) == sorted(record_ids())
    assert len(grouped[AbsenceKind.EPISTEMIC]) == 4
    assert len(grouped[AbsenceKind.ETHICAL]) == 4
    assert len(grouped[AbsenceKind.CONTEMPLATIVE]) == 3


def test_every_record_carries_a_prompt_and_positive_horizon() -> None:
    for record in WHITE_RECORDS:
        assert record.prompt.strip()
        assert record.review_horizon_days > 0


def test_version_markers_are_exposed() -> None:
    assert LEDGER_VERSION
    config = (manuscript_dir(PROJECT_ROOT) / "config.yaml").read_text(encoding="utf-8")
    paper_version = re.search(r'^  version: "([^"]+)"$', config, re.MULTILINE)
    assert paper_version is not None
    assert paper_version.group(1) == __version__
    assert installed_version("white_line") == __version__


def _registry_document() -> dict:
    return json.loads(REGISTRY_DATA.read_text(encoding="utf-8"))


def _rejected(mutate) -> str:
    document = _registry_document()
    mutate(document)
    with pytest.raises(RegistryValidationError) as error:
        validate_registry_document(document)
    return str(error.value)


def test_migrated_registry_data_reproduces_the_original_records_exactly() -> None:
    data = load_registry_data()
    assert data.schema_version == "white-line.registry-data/1.0"
    assert data.ledger_version == LEDGER_VERSION
    assert data.records == WHITE_RECORDS == load_registry_data(REGISTRY_DATA).records
    assert len(data.records) == 11
    assert record_ids() == EXPECTED_RECORD_IDS
    assert data.records_digest == registry_digest(WHITE_RECORDS)
    assert data.records_digest == LEDGER_VERSION_DIGEST == EXPECTED_PINNED_DIGEST
    assert data.provenance["contract"] == "docs/registry-contract.md"
    assert "WHITE_RECORDS" in data.provenance["source"]
    assert all(check.passed for check in all_ledger_checks(WHITE_RECORDS))


def test_existing_reports_keep_the_pinned_registry_digest() -> None:
    report = assess_absence((), as_of="2026-07-18")
    assert report.registry_digest == EXPECTED_PINNED_DIGEST
    assert report.tally()[AbsenceState.NOT_RECORDED] == 11
    assert all(
        finding.state is AbsenceState.NOT_RECORDED for finding in report.findings
    )


def test_registry_validation_rejects_missing_and_unknown_fields() -> None:
    message = _rejected(lambda document: document["records"][0].pop("prompt"))
    assert "missing required fields" in message and "prompt" in message
    message = _rejected(
        lambda document: document["records"][0].__setitem__("extra", "value")
    )
    assert "unknown fields" in message and "extra" in message
    message = _rejected(lambda document: document.__setitem__("extra", "value"))
    assert "unknown fields" in message and "extra" in message
    message = _rejected(lambda document: document["records"][0].pop("prompt"))
    assert "registry records[0]" in message


def test_registry_validation_rejects_duplicate_ids() -> None:
    message = _rejected(
        lambda document: document["records"][1].__setitem__(
            "id", document["records"][0]["id"]
        )
    )
    assert "duplicates record id" in message
    assert "unobserved-dependency" in message


def test_registry_validation_rejects_bad_kinds() -> None:
    message = _rejected(
        lambda document: document["records"][0].__setitem__("kind", "MYSTERY")
    )
    assert "is not one of" in message and "MYSTERY" in message
    message = _rejected(lambda document: document["records"][0].__setitem__("kind", 7))
    assert "must be a string" in message


@pytest.mark.parametrize(
    ("bad_horizon", "fragment"),
    (
        (0, "must be positive"),
        (-5, "must be positive"),
        (True, "positive integer"),
        ("90", "positive integer"),
        (90.5, "positive integer"),
    ),
)
def test_registry_validation_rejects_bad_horizons(
    bad_horizon: object, fragment: str
) -> None:
    message = _rejected(
        lambda document: document["records"][0].__setitem__(
            "review_horizon_days", bad_horizon
        )
    )
    assert fragment in message


@pytest.mark.parametrize(
    "bad_text",
    ("", "   ", ["a"], {"a": 1}, 7, None),
)
def test_registry_validation_rejects_empty_or_nonscalar_text(bad_text: object) -> None:
    message = _rejected(
        lambda document: document["records"][0].__setitem__("description", bad_text)
    )
    assert "must be a string" in message or "must not be blank" in message


def test_registry_validation_rejects_schema_and_version_mismatches() -> None:
    message = _rejected(
        lambda document: document.__setitem__(
            "schema_version", "white-line.registry-data/9.0"
        )
    )
    assert "schema_version" in message
    message = _rejected(
        lambda document: document.__setitem__("ledger_version", "1999.01")
    )
    assert "ledger_version" in message and LEDGER_VERSION in message
    message = _rejected(lambda document: document["provenance"].pop("source"))
    assert "provenance" in message and "source" in message


def test_registry_validation_rejects_digest_mismatch() -> None:
    message = _rejected(
        lambda document: document.__setitem__("records_digest", "0" * 64)
    )
    assert "does not match canonical digest" in message
    assert EXPECTED_PINNED_DIGEST in message


def test_loader_rejects_invalid_json_missing_files_and_non_objects(
    tmp_path: Path,
) -> None:
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{", encoding="utf-8")
    with pytest.raises(RegistryValidationError, match="not valid JSON"):
        load_registry_data(invalid)
    with pytest.raises(RegistryValidationError, match="could not be read"):
        load_registry_data(tmp_path / "missing.json")
    with pytest.raises(RegistryValidationError, match="JSON object"):
        validate_registry_document([])


def test_registry_validation_rejects_surrogate_description_with_field_path() -> None:
    message = _rejected(
        lambda document: document["records"][0].__setitem__(
            "description", "bad \ud800 text"
        )
    )
    assert "registry records[0].description" in message
    assert "Unicode scalar" in message


def test_registry_validation_accepts_valid_unicode_text() -> None:
    data = load_registry_data()
    records = list(data.records)
    records[0] = replace(records[0], description="caf\u00e9 \U0001f680 text")
    document = _registry_document()
    document["records"][0]["description"] = "caf\u00e9 \U0001f680 text"
    document["records_digest"] = registry_digest(tuple(records))
    validated = validate_registry_document(document)
    assert validated.records[0].description == "caf\u00e9 \U0001f680 text"
