# Assessment and review

## Input and report types

The [model package](../../src/white_line/model/) supplies the same public
types through `white_line.model`, the compatibility alias
[`white_line.models`](../../src/white_line/models.py), and the root import.

| Name | Contract |
| --- | --- |
| `AbsenceKind`, `AbsenceRecord` | A record has an ID, title, kind, description, prompt, and positive review horizon in days. Every kind is represented in a structurally valid registry. |
| `AbsenceState`, `caution_rank(state)` | The order from least to most cautious is `NOT_RECORDED`, `NAMED`, `UNRESOLVED`, `WITHHELD`. `NOT_RECORDED` is reserved for records without a supplied observation. Use typed enum members in observations. |
| `AbsenceObservation` | Input record ID, typed state, optional note, and optional observed date. Only a usable ISO `YYYY-MM-DD` string participates in dating and decay. |
| `IntakeCode`, `IntakeEvent`, `SET_ASIDE_CODES` | Events record input disposition with a message and, where applicable, input position, record ID, incoming state, and displaced state. The set identifies the codes that represent set-asides. |
| `AbsenceFinding` | One result in registry order, with record ID, kind, final state, display reasons, retained date, and typed assertion. A stale naming can have `state=UNRESOLVED` and `asserted_state=NAMED`. |
| `WhiteReport` | Findings, intake notes, review date, producing registry digest, and typed intake events. `tally()` returns all state counts. `finding_for(record_id)` returns the matching finding or `None`. It retains the assessment and selected provenance. See [retention](../witness_contracts.md#retention-and-producer-boundary) for what inputs are lost. |

## Assessment and dates

[`assess_absence(observations, records=WHITE_RECORDS, as_of=None)`](../../src/white_line/assessor.py)
materializes and validates the registry, processes observations, and returns
a `WhiteReport`. An invalid registry or malformed date string raises
`ValueError`. An unsupported review-date type raises `TypeError`.
Intake sets aside a non-iterable input with `NON_ITERABLE_INPUT`.
Unicode surrogate code points in a typed observation's string
`record_id`, `note`, or `observed_on` raise `ValueError`. Use finite
producers. Exceptions while consuming an iterator propagate without a
partial report.

Intake records set-asides, duplicates, disagreements, and unsupported date
objects. Conflicting assertions retain the more cautious state. Same-state
duplicates retain the later-listed observation. A usable dated `NAMED`
result becomes `UNRESOLVED` once its age exceeds the record's horizon. An
unusable date cannot trigger decay. See the [staged assessor](../architecture.md)
for the event branches.

The assessor's `REASON_NAMED`, `REASON_NOT_RECORDED`,
`REASON_UNBOUNDED_WITHHOLDING`, `REASON_UNRESOLVED`, and
`REASON_WITHHELD` supply standard display reasons. `SCORING_REASONS` names the
scoring vocabulary. Use typed fields for decisions about a finding.

[`coerce_date(value, argument)`, `coerce_review_date(value)`, and
`usable_observation_date(raw, review_date)`](../../src/white_line/dates.py)
distinguish review-date coercion from assessment of an input date. A date
object is valid as `as_of`. For `observed_on` it is retained as an undated
observation without coercion and can produce the `UNDATED_OBJECT_NOTE`
diagnostic. `as_of=None` uses today's date. The observation-date helper returns a usable date or
`None` and an explanatory string.

## Follow-up

[`ReviewAction` and `ReviewDirective`](../../src/white_line/protocol.py)
define the action, affected record, state, instruction, and follow-up flag.
`review_action_for_state(state)` maps a state to its action and
`requires_follow_up(state)` gives the flag. `directive_for_finding(finding)`
returns one directive. `review_directives(report)` returns them in finding
order. Follow the [human review procedure](../review_protocol.md) to evaluate
whether a return actually addresses an obligation.

[API index](README.md)
