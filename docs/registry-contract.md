# Registry data contract

The White Line absence registry is an editable, versioned JSON document shipped
as package data at
[`src/white_line/data/registry.json`](../src/white_line/data/registry.json).
`white_line.registry` loads and validates it at import time through
`importlib.resources` (package resource `data/registry.json`), so an editable
checkout and an installed wheel resolve the same deterministic file location.
`WHITE_RECORDS`, `record_ids()`, and `records_by_kind()` retain their prior
public forms and values; the eleven records were migrated verbatim from the
former source-configured Python tuple.

## Document schema

The data file declares `schema_version` `white-line.registry-data/1.0` and the
following exact top-level fields:

| Field | Meaning |
| --- | --- |
| `schema_version` | Must equal `REGISTRY_DATA_SCHEMA` (`white-line.registry-data/1.0`). |
| `ledger_version` | Must match the package `LEDGER_VERSION` marker in `src/white_line/version.py`. |
| `provenance` | Object with nonblank `source` and `contract` strings recording where this registry came from and the governing contract. |
| `records_digest` | SHA-256 canonical registry digest declared by the document; the loader recomputes it and rejects a mismatch. |
| `records` | Ordered array of absence-record objects. |

Each record object has exactly `id`, `title`, `kind`, `description`, `prompt`,
and `review_horizon_days`. Text fields must be nonblank strings; `kind` must
name an `AbsenceKind` member (`EPISTEMIC`, `ETHICAL`, `CONTEMPLATIVE`); and
`review_horizon_days` must be a positive integer (booleans and non-integers are
rejected). Record identifiers must be unique. Missing fields, unknown fields,
empty or non-scalar text, duplicate IDs, bad kinds or horizons, schema or
ledger-version mismatches, and digest mismatches raise
`RegistryValidationError` with the offending path rather than loading silently.

The `provenance` block states only the actual repository contract: the records
were migrated verbatim from the former Python tuple in
`src/white_line/registry.py` into this data file, with `docs/registry-contract.md`
as the governing document. No independent observation provenance, authorship,
or verification is claimed.

## Canonical digest and version binding

`registry_digest(records)` is the existing order-independent SHA-256 digest over
`canonical_registry(records)`: records sorted by `id`, each reduced to its
canonical object with sorted keys and compact JSON separators. The data file's
`records_digest` must equal that digest. The migrated records retain the pinned
digest `11047a641a8e80c985f2bbd8a45b67a0e67048b235020aa52aa46da1cc02682a`,
matching `LEDGER_VERSION_DIGEST` in `src/white_line/version.py` and
`scripts/check_registry.py`.

The binding is deliberately layered:

1. `records_digest` binds the editable document to its canonical record content.
2. `ledger_version` in the document binds the file to the package's
   `LEDGER_VERSION`.
3. `LEDGER_VERSION_DIGEST` in `src/white_line/version.py` binds the shipped
   ledger content to the audit gate and report traceability.

This digest is a change-review and drift-detection instrument for the registry's
own content; it has no security or safety semantics.

## Edit and validation workflow

1. Edit the record objects or provenance in
   [`src/white_line/data/registry.json`](../src/white_line/data/registry.json).
2. Recompute the canonical digest and write it to `records_digest`. Because the
   loader fails closed on a stale digest, compute it directly from the JSON
   document with the standard library before importing the package:

   ```bash
   uv run --locked python - <<'PY'
   import hashlib
   import json
   from pathlib import Path

   data = json.loads(Path("src/white_line/data/registry.json").read_text(encoding="utf-8"))
   records = sorted(data["records"], key=lambda record: record["id"])
   canonical = json.dumps(
       records, ensure_ascii=False, sort_keys=True, separators=(",", ":")
   )
   print(hashlib.sha256(canonical.encode("utf-8")).hexdigest())
   PY
   ```

   Write that digest to `records_digest` before relying on `WHITE_RECORDS`; an
   invalid document raises `RegistryValidationError` at import rather than
   loading a stale binding.
3. For a content change, bump `LEDGER_VERSION` and re-pin
   `LEDGER_VERSION_DIGEST` in `src/white_line/version.py`; update the manuscript,
   figure metadata, tests, and any digest-bearing fixture together.
4. Run the focused registry and contract checks:

   ```bash
   uv run --locked python scripts/check_registry.py
   uv run --locked pytest tests/test_registry.py -q
   ```

5. Rebuild figures (`uv run --locked python scripts/build_figures.py`), then run
   the source audit (`uv run --locked python scripts/audit_project.py --report`)
   and re-render through the external `docxology/template` engine before a
   release manifest rewrite.

The loader validation is also callable directly:
`load_registry_data(path=None) -> RegistryData` reads the package resource (or
an explicit path for review/testing) and returns the validated schema, version,
provenance, declared digest, and records;
`validate_registry_document(document) -> RegistryData` validates an already
parsed JSON object. `registry_digest(WHITE_RECORDS)` remains the public digest
accessor and `registry_manifest(WHITE_RECORDS)` remains the review manifest.

## Installed package behavior

`pyproject.toml` includes `data/*.json` as `white_line` package data. At
import, `load_registry_data()` reads the package resource through
`importlib.resources.files("white_line") / "data/registry.json"`; it does not
depend on a source checkout, a current working directory, or a sibling
repository. An invalid bundled document fails import with
`RegistryValidationError` rather than falling back to an empty or partial
registry.
