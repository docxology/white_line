import hashlib
import json
from dataclasses import replace

import pytest

import white_line as wl


def report(note="open"):
    return wl.assess_absence(
        (wl.AbsenceObservation("unasked-question", wl.AbsenceState.UNRESOLVED, note),),
        as_of="2026-07-18",
    )


def test_exact_return_reference_distinguishes_notes_and_events():
    first = report()
    others = (
        report("different"),
        replace(
            first,
            intake_events=(
                wl.IntakeEvent(wl.IntakeCode.NON_OBSERVATION, "another event", 0),
            ),
        ),
    )
    contract = wl.return_contracts(first)[0]
    assert contract.originating_report_ref == wl.report_digest(first)
    assert contract == wl.return_contracts(report())[0]
    for other in others:
        assert (
            contract.originating_report_ref
            != wl.return_contracts(other)[0].originating_report_ref
        )


def test_recorded_return_checks_the_contract_and_report_pair():
    prior = report()
    contract = wl.return_contracts(prior)[0]
    assert wl.return_matches_contract(
        contract, prior, contract.originating_report_ref, contract.record_id
    )
    assert not wl.return_matches_contract(
        contract, report("other"), contract.originating_report_ref, contract.record_id
    )
    assert not wl.return_matches_contract(contract, prior, "0" * 64, contract.record_id)
    assert not wl.return_matches_contract(
        contract, prior, contract.originating_report_ref, "other"
    )
    assert not wl.return_matches_contract(
        replace(contract, trigger="edited"),
        prior,
        contract.originating_report_ref,
        contract.record_id,
    )


@pytest.mark.parametrize("outer", ["snapshot-1", b"snapshot-1"])
def test_snapshot_collection_is_not_a_scalar(outer):
    with pytest.raises(TypeError):
        wl.report_envelope(report(), source_snapshot_refs=outer)


@pytest.mark.parametrize("unsupported", ["\ud800", "\udfff", "\ud83d\ude80"])
@pytest.mark.parametrize("field", ["subject_id", "source_snapshot_refs"])
def test_envelope_factory_and_validator_refuse_surrogate_provenance(field, unsupported):
    value = unsupported if field == "subject_id" else (unsupported,)
    native = report()
    with pytest.raises(ValueError):
        wl.report_envelope(native, **{field: value})
    envelope = wl.report_envelope(native)
    with pytest.raises(ValueError):
        wl.validate_envelope_contract(replace(envelope, **{field: value}))


@pytest.mark.parametrize(
    "subject", ["", "café e\u0301 \U0001f680", "\u0000\ud7ff\ue000\U0010ffff"]
)
def test_scalar_envelope_provenance_round_trips_without_normalization(subject):
    refs = ["snapshot:é", "snapshot:e\u0301", "snapshot:\U0001f680"]
    envelope = wl.report_envelope(
        report(), subject_id=subject, source_snapshot_refs=refs
    )
    refs.reverse()
    refs.append("later")
    encoded = wl.canonical_envelope(envelope).encode("utf-8")
    payload = json.loads(encoded)
    assert payload["subject_id"] == subject
    assert payload["source_snapshot_refs"] == [
        "snapshot:é",
        "snapshot:e\u0301",
        "snapshot:\U0001f680",
    ]
    assert envelope.source_snapshot_refs == tuple(payload["source_snapshot_refs"])
    assert wl.envelope_digest(envelope) == hashlib.sha256(encoded).hexdigest()
    wl.validate_envelope_contract(envelope)


def test_custom_registry_is_not_labeled_as_shipped():
    records = (
        replace(wl.WHITE_RECORDS[0], prompt="custom prompt"),
    ) + wl.WHITE_RECORDS[1:]
    native = wl.assess_absence((), records, as_of="2026-07-18")
    envelope = wl.report_envelope(native)
    assert envelope.registry_version == "custom/unknown"
    wl.validate_envelope_contract(envelope)


@pytest.mark.parametrize(
    "field,value,matches,valid",
    [
        ("schema_version", "other/1", True, False),
        ("line_id", "another-line", True, False),
        ("subject_id", "another-subject", True, True),
        ("review_date", "2026-07-19", False, True),
        ("registry_version", "invented", True, False),
        ("registry_digest", "0" * 64, False, False),
        ("native_status", (("unasked-question", "NAMED"),), False, True),
        ("report_ref", "0" * 64, False, True),
        ("source_snapshot_refs", ("another-snapshot",), True, True),
        ("scope_and_nonclaims", (), True, False),
    ],
)
def test_envelope_fields_have_separate_validation_boundaries(
    field, value, matches, valid
):
    native = report()
    envelope = wl.report_envelope(native, source_snapshot_refs=("snapshot-1",))
    changed = replace(envelope, **{field: value})
    assert wl.envelope_matches_report(changed, native) is matches
    if valid:
        wl.validate_envelope_contract(changed)
    else:
        with pytest.raises(ValueError):
            wl.validate_envelope_contract(changed)
    assert wl.envelope_digest(changed) != wl.envelope_digest(envelope)


def test_partial_fresh_assessment_does_not_inherit_or_replace_prior_findings():
    prior = wl.assess_absence(
        (
            wl.AbsenceObservation(
                "withheld-material", wl.AbsenceState.WITHHELD, "Duty boundary."
            ),
            wl.AbsenceObservation(
                "unasked-question", wl.AbsenceState.UNRESOLVED, "Open."
            ),
        ),
        as_of="2026-07-18",
    )
    prior_ref = wl.report_digest(prior)
    contracts = wl.return_contracts(prior)
    fresh = wl.assess_absence(
        (
            wl.AbsenceObservation(
                "unasked-question",
                wl.AbsenceState.UNRESOLVED,
                "Still open within scope.",
                "2026-07-19",
            ),
        ),
        as_of="2026-07-19",
    )
    assert fresh.finding_for("unasked-question").state is wl.AbsenceState.UNRESOLVED
    assert fresh.finding_for("withheld-material").state is wl.AbsenceState.NOT_RECORDED
    assert prior.finding_for("withheld-material").state is wl.AbsenceState.WITHHELD
    assert wl.report_digest(prior) == prior_ref
    assert wl.return_contracts(prior) == contracts
    assert not any(
        wl.return_matches_contract(c, fresh, c.originating_report_ref, c.record_id)
        for c in contracts
    )


def test_matching_does_not_consume_obligations_or_change_protected_states():
    prior = wl.assess_absence(
        (
            wl.AbsenceObservation(
                "withheld-material", wl.AbsenceState.WITHHELD, "Duty boundary."
            ),
        ),
        as_of="2026-07-18",
    )
    before = wl.return_contracts(prior)
    for contract in before:
        assert wl.return_matches_contract(
            contract, prior, contract.originating_report_ref, contract.record_id
        )
    assert wl.return_contracts(prior) == before
    assert prior.finding_for("withheld-material").state is wl.AbsenceState.WITHHELD


@pytest.mark.parametrize("unsupported", ["\ud800", "\udfff", "\ud83d\ude80"])
def test_envelope_validator_refuses_surrogate_scope_and_nonclaims(unsupported):
    envelope = wl.report_envelope(report())
    changed = replace(
        envelope,
        scope_and_nonclaims=envelope.scope_and_nonclaims + (unsupported,),
    )
    with pytest.raises(ValueError):
        wl.validate_envelope_contract(changed)
    valid = replace(
        envelope,
        scope_and_nonclaims=envelope.scope_and_nonclaims + ("caf\u00e9 \U0001f680",),
    )
    wl.validate_envelope_contract(valid)
