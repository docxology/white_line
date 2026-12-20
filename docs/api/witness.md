# Witness and archive formats

Keep the original `WhiteReport` and producing registry available when using
derived witness records. [Witness contracts](../witness_contracts.md) owns
registry compatibility, archive retention, and caller-provenance rules.
[Review protocol](../review_protocol.md#exact-returns-and-a-partial-remainder)
shows how a human reviewer can handle partial returns.

## Facets

[`WitnessFacets`](../../src/white_line/facets.py) contains
`EpistemicSettlement`, `DisclosureStance`, and `TemporalStatus`.
`finding_facets(finding, record, review_date)` validates one finding against
its record and date. `report_facets(report, records=WHITE_RECORDS)` validates
the complete report and returns facets in finding order. The package's
[`binding.validate_report_registry`](../../src/white_line/binding.py)
is the shared internal check for exact registry digest, review date,
finding identity, and assertion consistency. It raises `ValueError`
on invalid bindings. `project_facets(facets)` recovers the ledger state
from valid typed facets.

## Follow-up records

[`ReturnContract`](../../src/white_line/returns.py) carries the state and
action, trigger, due date, expected return and acceptance condition, together
with the record ID and review, registry, and report references.
`RETURN_CONTRACT_SCHEMA` identifies `white-line.return-contract/1.1`.
`return_contracts(report, records=WHITE_RECORDS)` returns one record
per finding after registry binding. It raises `ValueError` for invalid
bindings or an unrepresentable computed date. The due date is empty for
branches that request no calendar deadline.

| Finding | Trigger | Expected return | Acceptance wording |
| --- | --- | --- | --- |
| Dated `NAMED` | `TRIGGER_HORIZON` | `RETURN_FRESH_NAMING` | `ACCEPT_USABLE_DATE` |
| Undated `NAMED` | `TRIGGER_UNDATED_NAMING` | `RETURN_DATED_NAMING` | `ACCEPT_USABLE_DATE` |
| `UNRESOLVED` | `TRIGGER_OPEN_QUESTION` | `RETURN_BOUND_OR_REASON` | `ACCEPT_OPEN_IS_HONEST` |
| `WITHHELD` | `TRIGGER_BOUNDARY_CYCLE` | `RETURN_BOUNDARY_CONFIRMATION` | `ACCEPT_BOUNDARY_RESTATED` |
| `NOT_RECORDED` | `TRIGGER_NO_OBSERVATION` | `RETURN_OBSERVATION_OR_SCOPE` | `ACCEPT_SCOPE_IS_EXPLICIT` |

`return_matches_contract(contract, report, originating_report_ref, record_id,
records=WHITE_RECORDS)` tests the exact report reference, record ID, and
regenerated contract terms. A rejected report binding can raise `ValueError`
when the terms are regenerated. Reviewers decide acceptance separately
and retain the obligations they have not accepted.

## Canonical forms and transport

| Name | Output |
| --- | --- |
| [`canonical_report(report)` and `REPORT_SCHEMA`](../../src/white_line/serialization.py) | Stable JSON for a complete retained report under `white-line.report/1.1`. Finding and event order are retained. |
| `report_digest(report)` | Digest of the canonical report's UTF-8 bytes, used as an exact reference. |
| `canonical_registry(records)`, `registry_digest(records)` | Compact JSON with records sorted by ID and keys sorted, and its digest. Reordering the same records preserves the digest. |
| `registry_manifest(records)` | Package and ledger versions, registry counts and digest for change review. |
| [`ReportEnvelope`, `ENVELOPE_SCHEMA`, `WHITE_LINE_ID`, `SCOPE_AND_NONCLAIMS`](../../src/white_line/envelope.py) | The `line.report-envelope/1.0` transport record and its fixed identity and scope vocabulary. It includes caller references, review date, registry version and digest, ordered record/state pairs, and the exact report reference. |
| `report_envelope(report, subject_id="", source_snapshot_refs=())` | Constructs and validates a transport record. Reference collections contain nonblank Unicode scalar strings. Caller references carry no independent source verification. The built-in ledger digest selects its pinned version. Other registry digests use `custom/unknown`. |
| `validate_envelope_contract(envelope)` | Checks the White Line transport shape, date, version/digest policy, native status pairs, and required scope. Invalid records raise `ValueError`. |
| `envelope_matches_report(envelope, report)` | Tests the report reference, date, registry digest, and ordered statuses against the supplied report. |
| `canonical_envelope(envelope)`, `envelope_digest(envelope)` | Returns stable JSON and its UTF-8 digest. For archival comparison, keep the expected digest in a separately trusted manifest. |

The cross-instrument transport carries the report reference and typed states
by value. Consult the [line-set relationship](../manuscript/01b_line_set_relationship.md)
for the roles of White Line and the independent Witness Register.

[API index](README.md)
