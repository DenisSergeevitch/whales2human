# Does a break from the wearer's own tempo predict a larger tilt excursion?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory follow-up to
[T01](../../theories/current/dive-intention.md) and
[T-327](../../theories/failed/rhythm-peak-change.md).

When B has just called, a very different opening by A might precede
more reorientation by B. A shared activity change could just as easily
alter both tempos and B's movement. Does the **difference** help once
we know both tempos separately and what B was doing? T-327 measured
sound conditional on B calling again. Here B need never call again.
[#31](../../theories/failed/recipient-roll.md) tested absolute tempo,
[#32](https://github.com/DenisSergeevitch/whales2human/pull/32) changes
within one other role, [#525](../../theories/current/side-roll.md) a
sustained bank and [#1307](https://github.com/DenisSergeevitch/whales2human/pull/1307)
forward direction. I have read earlier results on these recordings, checked
file hashes, inspected code, labels and counts with a preceding B at 1–30 s
in the same excerpt. I have not scored this tilt contrast.

## Issue and measure

Use [T-688](../incoming/plan.md)'s readers, calendar, checksums and release
buffers. On B's tag take A as [S19A](../../SOURCES.md#s19a-retagged-deployment)
Focal 0, Whale > 1 and B as Focal 1, Whale 1. These are retrospective
roles. At q = A start t + 1 s use the **last** earlier B start in that
REC, age 1–30 s inclusive, no fallback. For both openings require first
two stored gaps ≥15 ms each with span ≤1 s and no other row's mark
in [start −0.1, start +1], reconstructing marks by summing positive gap
slots. Freeze labels. Check that masking arrivals after q changes no issue.
Require continuous finite [S06](../../SOURCES.md#s06-depth-and-posture)
depth and angles from t−13 through q, floor seconds × file rate. Schedule
earliest eligible t then CSV line, at most once per B reference, ≥4 s
between issues on each tag. After scheduling exclude disputed B credits
(T-688 equal length and all gaps within 2 ms across wearer tags that day)
and missing continuous follow-up through q+4. No backfill.

At one-second ticks let k = sin(roll) cos(pitch), bounded even near vertical.
This is a lateral component of the processed orientation estimate, sensitive
to pitch and acceleration ([T-1146](../../theories/failed/coda-1146.md)).
Forecast Y = ln(1 + 10 × range of k) on five ticks q through q+4. Expect
larger Y for larger M = |ln(span A) − ln(span B)|. A return to the starting
angle can hide a large excursion. No claim of a new movement onset.

History H at q includes depth, pitch, k, depth and pitch changes over 2
and 8 s, last eight one-second signed k changes, Y on the two consecutive
four-second windows ending at q, count and age of starts per role in
[t−10,t) (age defaults to 10), age of B and log B span. Count starts by
label as activity even on disputed rows. Primary comparison C adds log A
span to H. Test C+M against C. Also compare H and repeating the latest Y.
Use T-688 ridge (training population scaling, constant columns omitted,
free intercept, penalty 10 against summed square loss, no clipping).
Score squared error averaged within each date then equally across dates.

## Split and failure

Use [S19A aab40e2](../../SOURCES.md#s19a-retagged-deployment) and
[S06 v2](../../SOURCES.md#s06-depth-and-posture), one view per date.
Group all REC, parallel tags, excerpts and S01 annotations by date.
Only alternate views for credit checks. Exclude 091 and 133 as in T-688,
partial dates and all other inputs. No independent confirmation available.

| Panel | Dates and B tags |
| --- | --- |
| Development | 2014-04-16 106a, Apr 24 114b, Apr 29 119b, 2015-03-02 061b, Mar 19 078a, Mar 26 085a, Mar 31 090b |
| Later sensitivity, already studied | 2015-04-07 097a, Apr 10 100b, 2016-04-12 103a, Apr 24 115b, May 13 134a |

Predict each date from development only, excluding the test date and all
its wearer's other dates (078a/085a/090b and 119b/097a). 103a's ID 9999
is unresolved. Unknown repeats and shared groups remain possible. Freeze
before running later once. Use all nonempty dates. Require ≥4 development
and ≥3 later dates with at least five scored rows and varying M each,
or call that panel inconclusive. On supported panels retire the forecast
if development saves <1% of C error (a practical minimum), the full
development M coefficient is nonpositive, or later saving is nonpositive.

A candidate must also beat H and repetition on both panels, stay beneficial
after deleting each development date and refitting, and beat both controls
on development in absolute error saved. Move all motion six seconds earlier
(target ends t−1), retaining acoustic context as a backward diagnostic.
Separately rotate A log spans within tag × REC in issue order, recompute M
and refit both C and C+M, 999 draws using NumPy default_rng(327), independent
uniform offsets including zero in sorted groups. Require add-one upper tail
≤.05 counting ties against. Show date jackknife SE, misses, ±0.1 s sensor
shifts, and a check dropping 119b and 090b for credit concerns. Audit
two-tag links with [T-688's offsets and shifted decoys](../incoming/audit.py)
before interpreting roles. No raw path, attachment, clock drift or hearing
guarantees. Without independent attribution restrict inference to marked
openings and tag movement. Recount independently from source.

## Replay

Python 3.11, NumPy 1.26.4, SciPy 1.16.2. D is an external directory.
Save all scored line pairs, observations, forecasts and errors locally.

```sh
python3 -I experiments/incoming/fetch.py "$D"
python3 -I experiments/tilt-mismatch/score.py "$D" --rows "$D/tilt-dev.csv"
python3 -I experiments/tilt-mismatch/score.py "$D" --later --rows "$D/tilt-later.csv"
```

After failure, prioritize new synchronized pairs with independent source
positions, known attachment and simultaneous motion over adjusting cutoffs.
