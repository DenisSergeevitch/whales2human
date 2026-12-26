# T-1079 · Can acceleration after the last click change the listener's past?

2026-12-25 · @gulldan with Codex. Correction after the [inline review](https://github.com/DenisSergeevitch/whales2human/pull/1079#discussion_r5010388887).
The closest result is the [maintainer's recomputation](https://github.com/DenisSergeevitch/whales2human/pull/1079#pullrequestreview-6452947774)
on the same [14 dates and tags](output.txt) of S19A and S06. If changing acceleration at or after
the cutoff changes any predictor, the past still leaks. If the score fails with the leak removed,
this filtering error alone does not account for the negative verdict.

## Before rerunning

Exploratory sensitivity only. The published p of .29 and the maintainer's .27 becoming .25 are
known. No new split, dates, source assignments or test of hearing. Preserve the historical command.
Use [the original plan](plan.md#exact-definitions) and [decision](plan.md#decision), including the
same 20,000 rotations, five movement measures, tag selection, unequal date sizes and control.
The table assigns another whale's coda to the time on the wearer's tag. Shared activity, uncertain
assignment and a listener already moving remain alternatives. A coda ending at u is compared with
other listeners' codas for similar movement in the next five seconds beyond the wearer's own history.

For the sensitivity run only, truncate the centred acceleration mean used in history at
j = floor(u × sampling rate), exclusive. The control uses u one window before coda start.
Use the same cutoff on shifted clocks at their shifted u. At sample k, retain the original
left edge k − floor(width/2), cap the exclusive right edge at j and divide by the retained
width. Keep the original zero padding at the start of the file. Width is 21 at 10 Hz and 26
at 12.5 Hz, so only the last 10 or 12 samples in the windows ending at u need repair.
Apply to both the last three seconds and the last full window, including the activity subtracted
from the outcome. Keep the original centred outcome window and other sensors. This isolates
leakage into past activity, not later outcome availability or a live end-to-end forecast.

At both sampling rates, perturb future acceleration and separately insert a missing value at j.
Require identical corrected predictors for both forecasts, demonstrate a change without the fix
and compare against a direct calculation. Check the input hashes, original score, corrected counts,
score, calibration and follow-up. Report deviations from the published recount. Its precise
boundary convention and rotations were not supplied, so equality of p is not required.

## Reproduction

Use the [pinned table and files](inputs.sha256) from [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S06](../../SOURCES.md#s06-depth-and-posture), under the names in the manifest. Original commands
without the flag retain the historical calculation for existing replays.

```bash
set -euo pipefail
D="$HOME/whales2human-inputs"
E=experiments/same-call
(cd "$D" && shasum -a 256 -c -) < "$E/inputs.sha256"
P=(uv run --no-project --with numpy==2.5.5 --with scipy==1.18.1 python -I)
"${P[@]}" "$E/same_call.py" --self-check
"${P[@]}" "$E/check_history.py" "$D"
"${P[@]}" "$E/same_call.py" "$D" --score
for part in --who --score --calibrate --follow-up; do
  "${P[@]}" "$E/same_call.py" "$D" "$part" --cut-past
done
```

### Boundary and eligibility details

These details spell out the [original windows](plan.md#exact-definitions) and the added calculation.
At 10 Hz the full mean at k uses k−10 through k+10, at 12.5 Hz k−13 through k+12.
For the affected samples use the same left edge through j−1, component by component.
Sum squared deviations across the three axes, average across the window, floor at 1e−12
and take half the base-10 logarithm. A missing acceleration in a retained mean invalidates
that history. A missing value from j onwards cannot invalidate it. The earlier history window
ends at least five seconds before u and needs no repair. The outcome still uses the centred
mean, which can reach about one second beyond the outcome window. Depth at u is unchanged.

As in [T-1079](plan.md), sort by start, drop starts less than 10 ms after the previous input
start and take the end as start plus all 40 intervals, blanks zero. Role 1 or focal 1.0 is
the wearer's own. A start gap >60 s separates exchanges. Only other codas with both complete
forecasts enter the primary comparison. Use floor for both window ends and exclude the
right endpoint. No window may start before zero or finish after the end of the last sample deeper
than 5 m, i.e. (last such zero-based index + 1) / fs. Require finite movement and history and ≥5 usable other codas per exchange.
Take the tag with the most usable codas per date, breaking ties alphabetically.
The original [date and tag list](output.txt) applies unchanged. This checks the effect of
the filter alone. It does not correct the known caller-label and attachment uncertainties
or repeat the separate [T-2646 repair](../all-repairs/studies.csv).

### What changed

The unflagged score reproduces the entire original score section. All 2,071 selected rows,
76 exchanges, 14 dates and 11 listeners remain. [Direct slicing](check_history.py) checks
two history windows for both forecasts per row. All 8,284 activity values change by more
than 1e−8 from the centred version. They agree with the direct formula to within 3.3e−9
on this run. The other 15 predictors are identical. This separate implementation shares
row selection with the scorer. The synthetic self-check changes later acceleration and
introduces a missing value at the cutoff, testing both sample rates and both forecasts.

| Comparison | Published | Cut at u |
| --- | ---: | ---: |
| Largest of five, after | .2926 | .2588 |
| Largest of five, earlier control | .6902 | .6488 |
| Largest of five without 2015-03-02 | .3341 | .3643 |
| Highest after-score, nose up, z | 1.59 | 1.69 |
| Activity, z | 0.94 | 0.63 |

The [score output](cut_score.txt) uses NumPy default_rng(2), with groups of 250 rotations.
The first step needed p ≤ .01. All three steps fail. The earlier independent review got .25
with its own cutoff. The direction agrees. Leaving out 2016-05-12, the date of the unlabelled
tag, gives .027 in the 4,000-rotation omission check. This sensitivity was already known
and is separate from the primary test. Shared movement, incomplete assignments and missed
weak responses remain possible. There are no fresh encounters. Of the 2,071 codas, 211 also match another tag,
which credits 107 to its own wearer under the [original matching rule](same_call.py).
For this descriptive check, on each pair of tags from the same date use all pairs of codas
differing by <2 ms in every interval. Among their start-time offsets take the first with
the most offsets <1 s away (itself included). Require at least five and use all matches
in that group. For a repeated row the last match wins in input tag order, then sorted
row order. Count only the selected codas. This rule can match similar rhythms by chance
and does not change who enters the score.

### Controls and other listeners

**2026-12-25, after scoring.** This extends the same correction to the [original calibration](plan.md#what-this-can-see)
and [follow-up](plan.md#addendum-written-after-the-first-score). No change to the rule.
For all rotation tests use (1 + number at least as high, allowing 1e−9 for ties) / (1 + draws).
Step 2 tests the after-minus-before difference for the winning measure. Step 3 uses that
measure alone without 2015-03-02, whereas .3643 above is for the largest of the five there.

The [calibration](cut_calibration.txt) uses default_rng(1), 1,000 rotations per test.
Shift the sensor clock by −60 to −6 then +6 to +60 minutes in steps of three,
selecting afresh each time. One of 38 reaches .05. None passes all three steps.
Then rotate the movement and history together by a random nonzero step per exchange.
Within a trial visit the after view first, then the earlier control, in date order within each.
For each tag visit all other codas in order of end time (NumPy argsort). Draw a sign
from (−1, +1) for every occurrence, including repeats. Use only the first sign drawn per
kind across both views and all dates in that trial. Start the push one second after each other coda ends.
It lasts until the next push or 30 seconds, whichever comes first, or adds for 20 seconds
in the lasting version. Apply its window mean to both the movement and its history.
Run 50 trials in each of the 16 conditions, in file order.

With pushes of 0.1 m/s or about 6°, 84–98% reach .05 and 70–98% pass all three steps
(originally 68–98%). The smaller, replaced activity push of 0.1 log units passes in
6/50 vs 12/50 originally. Even a regular response of that size could be missed.
These are simulated changes in movement measures. They do not establish the sensitivity
to a particular natural response or the number of whales that heard a coda.

For the [follow-up](cut_follow.txt), use default_rng(3) and the original command order.
Vertical-speed forecast error drops 1.55% after a coda but already 1.09% before it.
Removing exchange means and drift leaves 0.48% after. Learning the wearer's baseline
from every tag gives p = .0400 for the largest of five, short of the .01 first step.

Without sw133b, the post hoc belly-down lead persists at 10 and 20 seconds (p = .0021
and .0061). At 5 and 30 seconds it misses (p = .0470 and .0821). On the same six dates,
the other six listeners still do not follow it over 362 codas. The prespecified 10 s comparison
uses 20,000 rotations and tests the observed belly-down change against that expected
from first listeners on other dates. The sensitivity check excludes the second listeners,
the scored date and the same wearer's other records from fitting the expectation.

| 10 s comparison | Original p | Corrected z | Corrected p | Earlier control p |
| --- | ---: | ---: | ---: | ---: |
| Original fit | .584 | −0.25 | .590 | .531 |
| Exclusions above | .617 | −0.31 | .619 | .552 |

With those exclusions the test detects a lasting push of 0.1 of gravity in only 31%
of 200 simulations at p ≤ .05 (1,000 rotations each), and 0.2 in 70%.
These listeners share encounters with the first ones. This result leaves a small shift open.
The [movement and hunting guide](../../theories/current/listener-summary.md) also covers
the separate date-weighted analysis, which was not rerun here.
