# T02 · One marked return can settle several ten-second forecasts

**Keep the transfer in [#255](https://github.com/DenisSergeevitch/whales2human/pull/255)
inconclusive.** The forecast improved the mean Brier score by .002558.
If we retain as many disjoint windows as possible, the improvement ranges
from **−.005472 to +.012586**, depending on which windows we keep. In
143 of 281 windows, another scored call itself supplies a return.

@aumkara · 2026-12-21 · Exploratory check of @yesetsissenov's
[transfer](https://github.com/yesetsissenov/whales2human/blob/556e9b0f5aa1f102dee80e6f6352396a5431a6a9/theories/current/floor-holding.md).
OpenAI GPT-6.3 Astra wrote the [plan](floor-windows-plan.md) after seeing
the published scores, then implemented the [replay](floor_windows.py)
and a separate calculation. These are familiar recordings. The question
of [shared rhythm](../theories/current/shared-rhythm.md) remains open.

**2026-12-22 · Scope check.** The two plans, forecast code, transfer
check and report match the corresponding files at `bf5bcc97` in #255.
[@lemonleks's #343](../theories/failed/identified-floor.md#audit-after-scoring)
tests a different problem. When no other role has called yet, #255
assigns an age of 60 seconds. A caller's count can then reveal elapsed
recording time. Accounting for that changed the S01 development gain
from +.00097 to −.00041 in their post hoc check. Here we retain that
60-second convention and ask whether the simulated labels can coexist
with the scored starts on the three transfer dates. Neither check
establishes that a recipient heard the cue.

## What the forecast knew

At the last click of a marked call, predict whether **no other role
starts a marked call in the next ten seconds**. The baseline uses the
other roles' recent activity, the cue's duration and its click-count
class. The added feature counts the cue role's starts in the preceding
30 seconds **before cue onset**. Fit once on seven [S01](../SOURCES.md#s01-dominica-dialogues)
development dates. Of 2,491 calls, 7 had too few clicks or invalid gaps,
701 failed the other-voice screen and 287 lacked a late enough mark.
There were 412 positive outcomes in 1,496 training cases. The coefficient
on the added count was +.106417 in log odds per start.

Apply both fits unchanged to [S19A](../SOURCES.md#s19a-retagged-deployment)
`sw103a` and two [S04](../SOURCES.md#s04-may-recordings) dates.
Keep the original screen, including its treatment of calls underway at
cue onset. Omit the four alternate `sw140a` sheets, the two disputed
sheets and eight without binary labels. May pools all nonfocal calls
into one role. Of 445 calls, 99 failed the other-voice screen and 65
lacked a late enough mark. A late mark cannot establish continuous
coverage. Eligibility therefore depends on later marks even though
the predictions use only features through cue end. All claims below
concern the supplied annotations.

| Date | Cases | No other start | Brier baseline | With count | Gain | Forced returns | Files with forced / scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016-04-12 | 66 | 25 | .191292 | .182950 | +.008342 | 26 | 5/10 |
| 2018-05-20 | 112 | 20 | .102664 | .103621 | −.000957 | 69 | 4/5 |
| 2018-05-23 | 103 | 50 | .152837 | .152550 | +.000287 | 48 | 4/8 |

The count helped on 136 cases and hurt on 145. In `sw140b_Coda_25`
row 78 there was no other marked start; raising the forecast from
.17641 to .26423 saved .13695 squared error. On S19A line 3188
there was a return; raising .66588 to .75115 cost .12083.
Weighting each date equally gives +.002558. Omitting one scored file
at a time gives +.001343 to +.005821 (omit `sw140b_Coda_12` and
`sw140b_Coda_25`, respectively). The latter supplied 54 cases, the
most of any file. Omitting April leaves −.000335, as in #255.

## Why the two tail counts need care

In `sw103a001_3479` the role-2 calls on lines 3094 and 3095 ended
at 3497.3818245 and 3501.3010481 seconds. Role 1 started at 3507.3642
on line 3096, inside **both** windows. Line 3096 is also a scored cue.
Keep these cue starts fixed and neither earlier window can have outcome
one. This is a retrospective constraint: at the time of either forecast
we did not know that the later call would happen.

- **Frozen simulation.** The [original rule](https://github.com/yesetsissenov/whales2human/blob/41e4fc176a5dfb3f22a57d24789607fd2909cee4/experiments/floor-holding-transfer-plan.md)
  draws independent binary labels with baseline probabilities. We get
  27/1,000 gains at least as large as observed, hence **28/1,001 = .02797**
  versus .0125. The planned power runs reproduce 0/100 support under
  baseline and 32/100 under the augmented fit. In every null draw, 14–47
  of the 143 forced windows contradict the fixed starts (29,666 in total).
  Even ignoring every other constraint, the probability of avoiding all
  these contradictions is the product of `1 − baseline` on those windows,
  **1.35 × 10⁻¹⁷**.
- **Post hoc residual permutation.** Let `b` and `a` be the two predicted
  probabilities. Replacing `y − b` by another row's residual `r` within
  date gives gain `2(a − b)r − (a − b)²`. We get 2/1,000 exceedances,
  **3/1,001 = .00300**. Interpreted as outcomes, `b + r` was nonbinary
  for 278,014 of 281,000 entries and outside [0, 1] for 99,253. Every
  draw had both problems. The statistic still exists algebraically.
  Exchangeability of these residuals needs a separate justification:
  binary residual variance depends on the baseline probability, and
  windows can share the very same return.

These are checks on what the simulations represent. They do not measure
the false positive rate of either procedure or supply a replacement p-value.
In particular, forcing observed future starts into a forecast would give
it information unavailable at issue time.

## How much can the choice of windows matter?

Within each recording, across roles, select the largest possible number
of disjoint `(end, end + 10]` windows. For equal lengths the earliest
finish leaves the most room for later windows. To bound all choices,
sort by finish and compare skipping each window with taking it after
the last compatible prefix. Prefer the larger count. On a tie keep the
smaller or larger total gain, respectively, and sum the two numbers of
ways to reach that count. Each recording must reach its own maximum;
date denominators are therefore fixed. Extrema can be attained together.

| Date | Disjoint windows | Choices | Minimum | Earliest finish | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2016-04-12 | 31 | 18,144 | −.001182 | +.010102 | +.016885 |
| 2018-05-20 | 34 | 127,346,688 | −.008505 | +.001540 | +.010316 |
| 2018-05-23 | 39 | 14,784,768 | −.006728 | −.000920 | +.010557 |
| Equal dates | 104 | | **−.005472** | **+.003574** | **+.012586** |

Earliest finish improves two dates. Other maximum-size choices can
improve none or all three. The extrema use the outcomes and describe
sensitivity only. The original score still describes all 281 decisions.
Even disjoint windows share histories, and a recording identifier does
not identify an independent encounter.

**Next test.** On new, fully marked recordings with localized voices,
choose forecast times prospectively and keep entire encounters together.
Measure recording time and distinguish missing history from a long gap.
To simulate a timeline, generate starts and rebuild the histories and
eligible decisions they imply. Check calibration on independent encounters
before interpreting a small tail as evidence about a listener.

## Replay

Use Python 3.14.11, NumPy 2.4.4 and xlrd 2.0.2. Keep the data outside Git.
Use Sharma et al. (2024), Project CETI and DSWP [S01](../SOURCES.md#s01-dominica-dialogues)
at `7228c8e` in `$D/S01/sperm-whale-dialogues.csv`, Assayag et al. (2026)
[S19A](../SOURCES.md#s19a-retagged-deployment) at `aab40e2` in
`$D/S88A/dswp-2014-2016-retagged-maor-2025.csv` (the directory used by
#255), and all 27 Gubnitsky et al. (2025) [S04](../SOURCES.md#s04-may-recordings)
[worksheets](README.md#other-recordings) in `$D/S04/`. The script checks
SHA-256, including the [worksheet inventory](inputs.sha256). To reuse
the same S19A file elsewhere, pass `--retag path/to/file.csv`.

```sh
python3 -I experiments/floor_windows.py "$D" --details
```

`input` lists the baseline columns in plan order (age first), own count
and outcome. `case` gives recording, row, role, start, end, outcome,
baseline, augmented forecast, gain and the first other scored start's
row (0 if absent). `draw` gives index, frozen gain, contradictions,
permuted gain, nonbinary and out-of-range counts. `schedule` lists
rows for minimum (0), earliest finish (1) and maximum (2); `omit`
gives file, excluded count and remaining equal-date gain.

An independent local calculation used nanosecond times, SQL selection
and logistic score equations in the original predictor units. It matched
2,936 screens, 281 forecast pairs, both sets of 1,000 draws and 200 power
draws. Enumerating all 6,248 maximum selections **within** the 23 files
verified all 69 selected sets, date bounds and 23 omissions. Multiplying
the file counts gives 34,161,364,215,892,279,296 joint choices. We added
the count output after scoring; no forecast or selection changed.
