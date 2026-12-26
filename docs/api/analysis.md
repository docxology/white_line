# Descriptive analysis

These [analysis functions](../../src/white_line/analysis.py) derive views from
assessment or the shared caution order. Their tallies describe the supplied
ledger and review date. See the [claim boundaries](../claim_boundaries.md)
before interpreting them.

| Name | Inputs and result |
| --- | --- |
| `decay_timeline(observations, start, end, records=WHITE_RECORDS, step_days=1)` | Materializes inputs and reassesses at each sampled date from `start` through `end` at the specified day step. Returns a tuple of `DecayPoint` records with an ISO date, day offset, and full state tally. A malformed date string, reversed range, or nonpositive or noninteger step raises `ValueError`. An unsupported date type raises `TypeError`. |
| `decay_transition_offsets(points)` | Returns the offsets where adjacent sampled tallies change. It uses the supplied order and sampling resolution. |
| `reconciliation_matrix()`, `ASSERTABLE_STATES` | Returns the ordered-pair table for the three states accepted in observations. The result for each pair is the more cautious assertion. |
| `events_tally(report)` | Returns one count per `IntakeCode`, including zero counts. |
| `coverage_matrix(report)` | Returns a kind-by-state cross-tabulation with every cell present. |
| `expiry_horizon(report, records=WHITE_RECORDS)` | Returns `ExpiryEntry` records for still-current dated namings in the one supplied report, ordered by days remaining. Entries carry ID, kind, retained date, horizon, age, and days remaining. It requires the producing registry, can raise `ValueError` on invalid or inconsistent report bindings, and does not read or accumulate review history; the refresh-queue figure uses a labeled demonstration fixture, not accumulated review history. |

The [distributional manuscript chapter](../manuscript/04b_distributional_views.md)
shows how these views are used. The [worked fixture APIs](tooling.md#worked-fixtures)
share deterministic examples with tests and figures; the expiry example is an
explicit demonstration fixture, not accumulated review history.

[API index](README.md)
