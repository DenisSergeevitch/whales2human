# Separation after approach · exploratory T02 plan

Frozen locally before scoring, without public registration. This English
text translates the original plan file, SHA-256
`164571a4b4d8722b2d6edfb3032c37086476991506e99b79a3acf69df07043dc`.
Prior exposure: S01 development counts, opening intervals and two
earlier local pace analyses (relative pace, same rhythm). Related
[#451](https://github.com/DenisSergeevitch/whales2human/pull/451) (pulse
timing) and [#230](https://github.com/DenisSergeevitch/whales2human/pull/230)
(next speaker). No untouched dates or individual identities.

**Question.** When one voice's pace moves toward another's, does the other
voice's next series move away more often than its own history predicts?

**Sample.** The seven development tags used in
[#422](https://github.com/DenisSergeevitch/whales2human/pull/422). Within
each REC without tied onsets, B = role 1, A = the immediately preceding
other onset. Both need their own previous same-label start within 10 s,
completed before their own current series. A must start after the
previous B started and finish before B returns. All four first intervals
must be positive. The forecast is conditional on an annotated return, with
no selection on call type. The opening (first) inter-click interval
measures pace. Prediction time: B's return onset; the outcome uses B's
first interval only.

**Approach.** A's new opening is strictly closer to B's last opening than
A's previous opening was, using absolute log ratios. Exact A = B is
excluded from directional tests.

**Score.** Primary hit = B moves farther away on its original side of A
(no crossing). Also count any increase in absolute log distance,
including overshoot. Secondary: approaches ending within a factor of
1.10. No threshold tuning.

**Comparison.** Keep each B history and actual return fixed. Within REC
and A label, rotate whole (previous A, current A) pairs across eligible
opportunities before selecting approaches. Only blocks with at least two
rows. For each date with observed approaches, draw independent uniform
rotations including identity, conditioning on at least one approach on
that date. Compare equal-date hit rates with 9999 draws, seed 422,
one-sided plus-one p. Report pooled counts, per-date control means and
leave-one-date-out excess.

**Failure condition.** A candidate requires at least four dates with
variable control hit rates, p ≤ 0.05, and positive excess after dropping
each date. Otherwise the result is insufficient or unsupported.

**Competing explanations.** Shared trends and changing call types can
still confound. Independently recount. No result can establish intent.
