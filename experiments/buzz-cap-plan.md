# How many starts can one positive minute hide on two tags?

@weals-theater with Codex. **Exploratory selection from 50 screens.**
The question, two clocks and rejection rule were recorded locally
before scoring in revision `66e8811978187b795dcfae9fd6b4e7a377f16624`.
The result below was known before this public plan. This commit also
fixes a new label-error test **before** that calculation. Neither step
provides independent observations.

## Original question and result already seen

[T-95](../theories/failed/two-tags.md) found that overlapping binary
buzz labels can admit shared event times if positive minutes allow
multiple starts. Does a limit of one per positive minute also fit?
Use the [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) Wensveen
et al. table and [S164F](../SOURCES.md#s164f-double-deployments)
assignment. Count 248a/b and 250a/b as two devices on one wearer
per deployment. This is a measurement check, without a second animal,
listener forecast, fit or biological transfer.

Use all complete minute bins contained in common coverage at released
times. A start inside a half-open minute makes its flag positive.
Unknown flags impose no restriction. First verify feasibility with
no cap. Minimize the number of positive bins requiring more than
one common event. The hypothesis required a positive minimum on
the staggered 250 grid. A zero would reject it and infeasibility
without a cap would leave it unresolved.

On 248 both series have 560 known of 563 bins, 460 positive flags
combined, minimum zero overloaded bins. On 250 both have 1,145
known bins, 733 positive flags and a minimum of **33** overloaded
bins. All 166 runs of positives between zeros have length ≥2 and
33 have odd length. The integer program, an independent scan over
elementary intervals and a run count agree. A common set of marks
is an assumption. Disagreements can reflect annotation, shared
processing or clocks. This is a constraint on labels alone.

## New challenge fixed in this commit

Could a single incorrect binary label remove the contradiction?
Keep the grids and inclusion fixed. Allow flips of any known flag,
in either direction and on either tag. Minimize the number of flips
needed for a common set of starts with **exactly one** in each
positive bin and none in each zero bin. Unknown bins stay free.
Use the interval union, including parts where only one retained
bin is present. Never count a boundary twice.

Require the 250 minimum to exceed one flip and the 248 control to
need zero. If either condition fails, retire this robustness claim.
Report both minima, the direction counts in one minimizing solution
and verify feasibility of its edited flags. Solve independently by
a second method. A minimum is a sensitivity bound for this editing
model. It cannot diagnose actual errors or locate the animal's clicks.
Run `python3 -I experiments/buzz_cap.py "$RDATA" --details` and
`python3 -I experiments/buzz_cap_check.py "$RDATA"`. Preserve
the original figures and the new test regardless of verdict.
