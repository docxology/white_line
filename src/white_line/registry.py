"""The versioned White Line absence registry.

Eleven records across the three kinds of absence. The editable source of truth
is the versioned JSON document shipped as package data at
``white_line/data/registry.json``; this module validates it on load and exposes
the same ordered tuple and lookup helpers the package has always provided. The
registry is finite and deliberate: each record names one bounded category of
gap, restraint, or negative space, together with the reviewer's question
(``prompt``) and how long a dated naming stays fresh
(``review_horizon_days``).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any, cast

from .model import AbsenceKind, AbsenceRecord
from .serialization import registry_digest
from .version import LEDGER_VERSION

#: Schema identifier for the editable registry data document.
REGISTRY_DATA_SCHEMA = "white-line.registry-data/1.0"

#: Package-relative location of the editable registry data document.
REGISTRY_DATA_RESOURCE = "data/registry.json"

_DOCUMENT_FIELDS = (
    "schema_version",
    "ledger_version",
    "provenance",
    "records_digest",
    "records",
)
_PROVENANCE_FIELDS = ("source", "contract")
_RECORD_FIELDS = (
    "id",
    "title",
    "kind",
    "description",
    "prompt",
    "review_horizon_days",
)
_TEXT_FIELDS = ("id", "title", "description", "prompt")


class RegistryValidationError(ValueError):
    """Raised when registry data violates its schema or digest binding."""


@dataclass(frozen=True)
class RegistryData:
    """The validated contents and provenance of the registry data document."""

    schema_version: str
    ledger_version: str
    provenance: dict[str, str]
    records_digest: str
    records: tuple[AbsenceRecord, ...]


def _exact_object(
    value: object, expected: tuple[str, ...], where: str, errors: list[str]
) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{where} must be a JSON object")
        return None
    missing = [field for field in expected if field not in value]
    unknown = sorted(set(value) - set(expected))
    if missing:
        errors.append(f"{where} is missing required fields: {missing}")
    if unknown:
        errors.append(f"{where} has unknown fields: {unknown}")
    return value


def _nonblank_scalar(value: object, where: str, errors: list[str]) -> str | None:
    if not isinstance(value, str):
        errors.append(f"{where} must be a string, got {type(value).__name__}")
        return None
    if any(0xD800 <= ord(character) <= 0xDFFF for character in value):
        errors.append(f"{where} must contain only Unicode scalar values")
        return None
    if not value.strip():
        errors.append(f"{where} must not be blank")
        return None
    return value


def validate_registry_document(document: object) -> RegistryData:
    """Validate a parsed registry data document and return its typed contents.

    Validation is fail-closed and collects every schema, field, kind, horizon,
    text, duplicate-id, and digest problem it can name before raising
    :class:`RegistryValidationError`.
    """

    errors: list[str] = []
    if not isinstance(document, dict):
        raise RegistryValidationError("registry data must be a JSON object")
    _exact_object(document, _DOCUMENT_FIELDS, "registry data", errors)

    schema_version = document.get("schema_version")
    if schema_version != REGISTRY_DATA_SCHEMA:
        errors.append(
            f"registry schema_version must be {REGISTRY_DATA_SCHEMA!r}, "
            f"got {schema_version!r}"
        )

    ledger_version = document.get("ledger_version")
    if ledger_version != LEDGER_VERSION:
        errors.append(
            f"registry ledger_version must match package LEDGER_VERSION "
            f"{LEDGER_VERSION!r}, got {ledger_version!r}"
        )

    provenance: dict[str, str] = {}
    raw_provenance = _exact_object(
        document.get("provenance"), _PROVENANCE_FIELDS, "registry provenance", errors
    )
    if raw_provenance is not None:
        for field in _PROVENANCE_FIELDS:
            if field in raw_provenance:
                text = _nonblank_scalar(
                    raw_provenance[field],
                    f"registry provenance.{field}",
                    errors,
                )
                if text is not None:
                    provenance[field] = text

    records: list[AbsenceRecord] = []
    seen_ids: set[str] = set()
    raw_records = document.get("records")
    if not isinstance(raw_records, list):
        errors.append("registry records must be a JSON array")
        raw_records = []
    elif not raw_records:
        errors.append("registry records must not be empty")

    for index, raw_record in enumerate(raw_records):
        where = f"registry records[{index}]"
        item = _exact_object(raw_record, _RECORD_FIELDS, where, errors)
        if item is None:
            continue
        texts: dict[str, str | None] = {}
        for field in _TEXT_FIELDS:
            if field in item:
                texts[field] = _nonblank_scalar(item[field], f"{where}.{field}", errors)
            else:
                texts[field] = None

        kind: AbsenceKind | None = None
        raw_kind = item.get("kind")
        if "kind" in item:
            if not isinstance(raw_kind, str):
                errors.append(
                    f"{where}.kind must be a string naming an AbsenceKind, "
                    f"got {type(raw_kind).__name__}"
                )
            else:
                try:
                    kind = AbsenceKind(raw_kind)
                except ValueError:
                    allowed = ", ".join(member.value for member in AbsenceKind)
                    errors.append(f"{where}.kind {raw_kind!r} is not one of: {allowed}")

        horizon: int | None = None
        if "review_horizon_days" in item:
            raw_horizon = item["review_horizon_days"]
            if isinstance(raw_horizon, bool) or not isinstance(raw_horizon, int):
                errors.append(
                    f"{where}.review_horizon_days must be a positive integer, "
                    f"got {type(raw_horizon).__name__}"
                )
            elif raw_horizon <= 0:
                errors.append(
                    f"{where}.review_horizon_days must be positive, got {raw_horizon}"
                )
            else:
                horizon = raw_horizon

        record_id = texts["id"]
        if record_id is not None:
            if record_id in seen_ids:
                errors.append(f"{where}.id duplicates record id {record_id!r}")
            else:
                seen_ids.add(record_id)

        if (
            all(texts[field] is not None for field in _TEXT_FIELDS)
            and kind is not None
            and horizon is not None
        ):
            records.append(
                AbsenceRecord(
                    texts["id"] or "",
                    texts["title"] or "",
                    kind,
                    texts["description"] or "",
                    texts["prompt"] or "",
                    horizon,
                )
            )

    declared_digest = document.get("records_digest")
    if not isinstance(declared_digest, str) or not declared_digest.strip():
        errors.append("registry records_digest must be a non-empty string")
    elif not errors:
        computed = registry_digest(tuple(records))
        if declared_digest != computed:
            errors.append(
                f"registry records_digest {declared_digest!r} does not match "
                f"canonical digest {computed!r}"
            )

    if errors:
        raise RegistryValidationError(
            "registry data failed validation: " + "; ".join(errors)
        )

    return RegistryData(
        schema_version=REGISTRY_DATA_SCHEMA,
        ledger_version=LEDGER_VERSION,
        provenance=provenance,
        records_digest=cast(str, declared_digest),
        records=tuple(records),
    )


def load_registry_data(path: Path | str | None = None) -> RegistryData:
    """Load and validate the registry data document.

    Without *path*, the document is read from package data at
    ``white_line/data/registry.json`` through :mod:`importlib.resources`, so an
    installed wheel and an editable checkout resolve the same deterministic
    location.
    """

    if path is None:
        try:
            text = (
                resources.files("white_line")
                .joinpath("data", "registry.json")
                .read_text(encoding="utf-8")
            )
        except OSError as exc:
            raise RegistryValidationError(
                f"registry data package resource {REGISTRY_DATA_RESOURCE!r} "
                f"could not be read: {exc}"
            ) from exc
    else:
        source = Path(path)
        try:
            text = source.read_text(encoding="utf-8")
        except OSError as exc:
            raise RegistryValidationError(
                f"registry data file {source} could not be read: {exc}"
            ) from exc

    try:
        document = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RegistryValidationError(
            f"registry data is not valid JSON: {exc}"
        ) from exc
    return validate_registry_document(document)


WHITE_RECORDS: tuple[AbsenceRecord, ...] = load_registry_data().records


def record_ids() -> tuple[str, ...]:
    """Return registry record ids in registry order."""

    return tuple(record.id for record in WHITE_RECORDS)


def records_by_kind() -> dict[AbsenceKind, tuple[AbsenceRecord, ...]]:
    """Partition the registry by absence kind; every kind is a key."""

    grouped: dict[AbsenceKind, tuple[AbsenceRecord, ...]] = {
        kind: () for kind in AbsenceKind
    }
    for record in WHITE_RECORDS:
        grouped[record.kind] = grouped[record.kind] + (record,)
    return grouped


__all__ = [
    "REGISTRY_DATA_RESOURCE",
    "REGISTRY_DATA_SCHEMA",
    "RegistryData",
    "RegistryValidationError",
    "WHITE_RECORDS",
    "load_registry_data",
    "record_ids",
    "records_by_kind",
    "validate_registry_document",
]
