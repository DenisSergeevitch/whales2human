# Pauses on the same tracks were harder to detect

**The test passed 157 times in 200 trials when a fresh one-in-five
draw picked each pause. It passed 92 times when the draw applied to
every opportunity on the same track.** Requiring the test to pass
on added recordings too could only reduce those counts. No such
audio test was run here.

[T-2256](../../theories/failed/coda-hush.md) simulated cases. A case
is a short group of clicks, a coda, paired with a steady train of
clicks from another direction. The [corrected real score](../recurring-tracks/README.md)
has 448 cases on 274 tracks. One whale may produce several tracks.
What the array can detect at one case in five need not apply to one
whale in five.

*Closest earlier work, added 26 December 2026 before submission.* For copied codas on
Dominica tags, [#2875](https://github.com/DenisSergeevitch/whales2human/pull/2875) by @weals-theater showed that a 30% limit
[depends on how long a decision lasts](../../theories/failed/wearer-heard-type.md#when-the-decision-lasts).
We ask the same of planted pauses on another survey. The plans here did not cite it.
The maintainer's [check of T-2256](https://github.com/DenisSergeevitch/whales2human/pull/2256#pullrequestreview-6498016819) cut
separate pauses and passed the full rule in 10 of 12 trials "with one listener in
five silenced". It does not say whether a listener was drawn once or at every
coda. Our fresh draws passed the repeated checks in 157 of 200 trials. The two checks differ in scope.

## A paired comparison

On the same Hawaiian survey, make 200 sets of hypothetical coda times.
At each set use five versions of the same click tables. Either leave
them alone, or remove clicks for 4.5–8 seconds after selected codas.
The selection is random at 20% or 10%, either afresh at each eligible
case or once for each eligible track. Each track's first decision and
each case's intended cut times are shared across methods. Choose on the
unedited tracks, then reconstruct the tracks, opportunities, ordinary
click and burst checks and 999 reference moves on each version.
[Plan, exact rules and failure thresholds](plan.md) ·
[Complete results](results.json)

A pause must be a gap at least four seconds and three intervals long,
followed by more clicks on the track. Excess is the percentage of
eligible pairs with a pause above the rate expected from the reference
moves, in percentage points. A pass requires p ≤ .05, a positive lower
interval end, at least three encounters with 20 or more cases each
and no competing signal ten seconds earlier, after ordinary clicks or
after bursts. The [previous 24 trials](../pause-sensitivity/README.md)
used different draws and selected cases using the older history rule.
Here the pace at selection uses only intervals completed before the cue.

| How pauses were placed | Mean excess | Passes out of 200 | Pass rate, 95% range | Scores as low as observed |
| --- | ---: | ---: | ---: | ---: |
| None | +0.41 | 3 | 1.5% (0.5–4.3) | 45 |
| Fresh draw, 20% | +9.53 | 157 | 78.5% (72.3–83.6) | 0 |
| Same track, 20% | +6.10 | 92 | 46.0% (39.2–52.9) | 1 |
| Fresh draw, 10% | +5.17 | 68 | 34.0% (27.8–40.8) | 1 |
| Same track, 10% | +3.25 | 28 | 14.0% (9.9–19.5) | 5 |

At 20%, 88 paired trials passed both ways, 39 neither way, 69 only
with fresh draws and four only with a persistent response. Persistence
lowered the pass rate by **32.5 percentage points** (paired 95% range
25.4–39.6). The fall at 10% was 20.0 points (14.3–25.7). Both clear
the planned ten-point threshold. Ranges describe random draws on this
survey with fixed reference moves. They do not measure uncertainty
about new whales.

The fresh 20% estimate clears the planned 75% mark, though its range
includes smaller values. The persistent estimate falls well short.
Even before control tests, its count was 99, against 169. The check
ten seconds earlier removed six and nine successes respectively.
The burst check removed one and three. No trial failed for lack of
encounters on the full survey.

## Where the cases went

Across the 200 draws there were 90,243 eligible cases before any
changes. These are repeated uses of the recordings. Link a case after
editing only if the same coda has a track with exactly the same last
pre-coda click as before.

| For the 20% rule | Fresh draw | Same track |
| --- | ---: | ---: |
| Selected cases | 18,143 | 18,281 |
| Selected tracks, summed over trials | 15,990 | 11,563 |
| Selected cases that lost the link | 1,816 (10.0%) | 5,217 (28.5%) |
| Linked selected cases scored as newly paused | 7,631 | 5,692 |
| All cases lost, selected or otherwise | 8,380 | 6,227 |
| New links | 2,043 | 1,615 |
| Cases left after rebuilding | 83,906 | 85,631 |

Repeated cuts concentrated lost links on the **selected** cases. The
persistent rule actually left more cases overall. A missing link can
mean a different last click or a broken track. It need not mean a
missing animal. Even a selected interval can contain no marks. That
happened 1,870 times under each 20% rule. These counts illuminate
the difference without assigning it to a single mechanism.

## Detecting a signal and explaining a low score

The actual corrected excess was **−1.08 points**. It was as low or
lower in 45 of the 200 trials without cuts, and higher or equal in
155. Of the 200 persistent 20% trials, only trial 55 was as low
(−2.79 points). The same schedule was already at −5.10 before the
cuts. One in 200 has a Wilson range of 0.09–2.78%. A test can miss
a planted signal while the observed score is still unusual under
that particular model. At 10% the corresponding five in 200 have
a range of 1.07–5.72%, crossing the 5% threshold.

**What if a group shares the habit?** Give each field encounter a
20% independent chance of responding throughout. Five to ten encounters
contribute an opportunity on the shifted schedules. If none responds,
the score stays unedited. This alone accounts for a probability of
at least **5.66%** of scores as low as the real one on the fixed set
of schedules. The estimated bound's range over schedules is
4.18–7.15%. That crosses 5%. The bound multiplies each low uncut
result by 0.8 raised to that schedule's number of contributing
encounters, then averages over all 200 trials. No group responses
were actually simulated.

| Encounter omitted throughout scoring | Fresh 20% passes | Same track 20% passes | Same track scores as low as observed | Group lower bound |
| --- | ---: | ---: | ---: | ---: |
| 15–16 July | 95 | 54 | 2 | 13.65% |
| 18–19 September | 116 | 58 | 1 | 12.19% |
| 28 October | 110 | 52 | 0 | 2.36% |

Each row uses 200 trials and the real score after the same omission.
The direction of the sensitivity difference held. The group bound
varied enough that we cannot claim precision around 5%. A low lower
bound alone cannot rule out a group habit.

## What to do with the result

Drop the claim of very likely detection for a recurring listener.
Keep the low observed excess beside the tests on this one survey.
The cut model assumes complete removal of clicks from a chosen path
within each interval. We know neither the arrival time nor acoustic
exposure at a particular whale. A change in direction, missed detections
or a group change of activity might also interrupt an apparent track.
This tests how to interpret a detector. It supplies no new example
of one whale's sound forecasting another's action.

For a new survey, separate the first opportunity on each independently
identified listener from later ones. Record both tags on a common
clock, verify arrival and continuous coverage and compare to that
listener's own pace and movement before each cue. Calibrate the
intended unit of response before using a detection probability.

## Reproduce

Use the verified S08 tables and [source credits](../recurring-tracks/plan.md)
from the NOAA PIFSC Hawaiian Islands Cetacean and Ecosystem Assessment
Survey 2017 and the [DCLDE archive](https://doi.org/10.25921/e12p-gj65).
Derived data by the T-1171, T-1415 and T-2256 teams. Follow the
[preceding replay](../pause-sensitivity/README.md#reproduce) first,
including its checks, and keep the same private WORK directory.
Use Python 3.12, NumPy 1.26.4 and GCC 13 on a little-endian machine.
Run serially. Times and track keys stay in WORK.

```sh
E=experiments/track-persistence
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
g++ -O2 -ffp-contract=off -std=c++17 "$E/paired.cpp" -o "$WORK/paired"
"$WORK/paired" test
python3 -IB "$E/evaluate.py"
for start in $(seq 0 8 192)
do
    python3 -IB "$E/paired.py" . "$WORK/paired" "$WORK/data" "$WORK/panels" "$start" "$((start + 8))" || exit 1
done
python3 -IB "$E/evaluate.py" "$WORK/data" "$WORK/panels" "$WORK/report"
python3 -IB "$E/recount.py" "$WORK/report/per-trial.tsv"
```

Each schedule is seeded separately. Batches include the start and
exclude the end. Earlier runs used shorter or longer batches to fit the
host. Expect the five counts 3, 157, 92, 68 and 28 on the full set.
The recount separately checks the interval arithmetic by inverting the
score test. It also runs on the included [table of all 4,000 rows](per-trial.tsv),
without the replay. The 200 seeds were used once each. No trials were replaced.

**Independent checks.** Claude Code challenged the design. Another
reader rebuilt schedule zero from the click tables. All 529 eligible
cases, selected windows, 85 edit and linkage totals and 4,480 counts
at the scored time and the last reference move agreed. Grok independently
scored the supplied counts using a separate Student quantile method.
All 4,000 decisions across the five versions, 200 schedules and four
encounter choices matched, as did all vetoes on 1,087 candidates.
Only one schedule was checked from the original click tables in this
step. Both implementations use the same survey.
