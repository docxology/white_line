"""Bind ``data/claim_ledger.json`` to the manuscript and the running package.

Every numeric row names a claim and the manuscript source line that states it.
The ledger is checked rather than merely declared: each value is re-derived
from the live package and each source line must still carry that value.
"""

from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path

from white_line import (
    WHITE_RECORDS,
    AbsenceObservation,
    AbsenceState,
    all_ledger_checks,
    decay_timeline,
    decay_transition_offsets,
    reconciliation_matrix,
)

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data" / "claim_ledger.json"
ANCHOR = date(2026, 1, 1)
DECAY_CLAIM_IDS = (
    "formal.first_decay_transition",
    "formal.second_decay_transition",
    "formal.third_decay_transition",
    "formal.fourth_decay_transition",
)


def _rows() -> list[dict]:
    return json.loads(LEDGER.read_text(encoding="utf-8"))["claims"]


def _derived_claims() -> dict[str, int]:
    """Recompute every remaining numeric row from the live package."""

    horizon = max(record.review_horizon_days for record in WHITE_RECORDS)
    observations = tuple(
        AbsenceObservation(
            record.id,
            AbsenceState.NAMED,
            "dated naming for the sweep",
            ANCHOR.isoformat(),
        )
        for record in WHITE_RECORDS
    )
    points = decay_timeline(
        observations,
        ANCHOR,
        ANCHOR + timedelta(days=horizon + 2),
    )
    offsets = decay_transition_offsets(points)
    assert len(offsets) == len(DECAY_CLAIM_IDS), offsets
    return {
        "formal.registry_record_count": len(WHITE_RECORDS),
        "formal.structural_check_count": len(all_ledger_checks()),
        "formal.ordered_pair_count": len(reconciliation_matrix()),
        **dict(zip(DECAY_CLAIM_IDS, offsets)),
    }


def test_every_claim_row_value_matches_the_live_package() -> None:
    rows = _rows()
    derived = _derived_claims()

    assert rows, "claim ledger is empty; this gate would be vacuous"
    assert {row["claim_id"] for row in rows} == set(derived)
    for row in rows:
        assert row["kind"] == "number", row["claim_id"]
        assert row["value"] == derived[row["claim_id"]], row["claim_id"]


def test_every_claim_source_line_carries_its_value() -> None:
    for row in _rows():
        path_text, separator, line_text = row["source"].rpartition(":")
        assert separator and line_text.isdigit(), row["source"]
        assert row["artifact_path"] == path_text, row["claim_id"]
        path = ROOT / path_text
        assert path.is_file(), path_text
        lines = path.read_text(encoding="utf-8").splitlines()
        line_number = int(line_text)
        assert 1 <= line_number <= len(lines), row["source"]
        line = lines[line_number - 1]
        value = re.escape(str(row["value"]))
        assert re.search(rf"(?<![0-9]){value}(?![0-9])", line), row["claim_id"]
