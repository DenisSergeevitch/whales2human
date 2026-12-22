# T01 · Does slowing within an incoming coda forecast slower roll?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory
· [Dive intentions](../../theories/current/dive-intention.md)

At a fixed landmark two seconds after an annotated incoming coda starts,
test whether the last two of its first four gaps being longer than the
first two forecasts lower axial angular speed in the tag wearer. The
alternative is continuation of the wearer's own motion and shared activity.
Pressure, posture, recent calling, current angular movement and total
opening span may already supply the forecast.

[#1353](../../theories/failed/turn-allocation.md) predicted allocation of
turning between heading and pitch from second-click placement.
[#1307](../../theories/failed/turn-excess.md) used the same placement to
predict path excess. [#666](../../theories/failed/righting.md) forecast
movement toward upright, and [#96](../../theories/failed/pitch-cycles.md)
forecast pitch regularity. Here the opening comparison is signed and
within one sequence, and the endpoint is the RMS speed of roll, which
can stay high even when net roll is zero. The contrasts in open #32
(between codas), #1406 (side), #1371 (first gap and pitch), #1404
(ending) and #1426 (oscillation) have different cue or endpoint rules.
Earlier reports and the known tag/date inventory informed this plan.
I have not measured this cue against this outcome.

## Input and observation unit

Reuse the [#688 files and pinned readers](../incoming/score.py).
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment),
revision aab40e2 with SHA-256 checked by that reader, supplies REC,
onsets (TsTo), gaps, focal flags, local roles and wearer IDs.
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) v2 supplies
p, head, pitch, roll and fs with [pinned sensor digests](../translator/sensors.sha256)
and W02 release buffers inherited from #688. Use one primary view per date.
Alternate views from the same date may only audit credit and time.

| Dates | Primary wearer tags |
| --- | --- |
| 2014-04-16, 2014-04-24, 2014-04-29 | 106a, 114b, 119b |
| 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31 | 061b, 078a, 085a, 090b |
| 2015-04-07, 2015-04-10, 2016-04-12, 2016-04-24, 2016-05-13 | 097a, 100b, 103a, 115b, 134a |

These dates are the used #688/#1307/#1353 dates. Overlapping REC
excerpts, other tags and S01 reannotations stay with their date. No
reserve dates. Exclude the test date and every matching known wearer
from each training fold (5151 on 078a, 085a, 090b; 5759 on 119b and 097a).
An unknown wearer stays unknown, which limits any generalization.
S19A's separate data terms are unclear. Publish code, derived aggregate
scores and source links, keeping original rows and measurements local.

## Issue and score

One issue per scheduled candidate coda on the wearer's tag. Let t be
the first annotated click arrival and q = t + 2 s. Require S19A Focal 0
and local Whale > 1, all four prefix gaps at least 15 ms, and their sum
at most 1.9 s. A marked fifth click is available by q under that clock.
Do not use final count or eventual end to decide, and do not require
the signal to end by q. Abstain if any different row has any stored
click mark from t − 0.1 s through q (sum positive gap slots), or if
sensor coverage and attachment checks fail before issue. Use only
finite samples from t − 18 s through q, floor each time times fs,
and require absolute pitch at q no greater than 60°. Sort by t, then
CSV line, and schedule the earliest passing row with at least 5 s
since the previous issue on that tag. Count missing follow-up after
scheduling. Do not screen by later starts. Audit duplicated source
credit with the available #688 two-tag checks. The source flag itself
is assigned retrospectively, and competing marks only screen known
collisions. Onset and motion share deployment seconds, with unknown
direct path and filter lag, so the comparison concerns prediction
from annotated arrivals and tag motion.

Measure RMS roll speed over eight half-second steps from q + 0.5 to
q + 4.5 s. For each step use the shortest wrapped roll difference in
degrees divided by 0.5 s. The target is log(1 + RMS in degrees/s).
Check finite samples continuously through the target, keeping a separate
follow-up count by sign of the cue. Report whether large roll rates
were already present at issue using the same statistic on the previous
four seconds.

The history model uses p, pitch, sin and cos of roll at q, p and pitch
changes over 2 s and 8 s, four log RMS values over successive two-second
periods in the previous 8 s (wrapped roll rate and forward-axis speed,
separately), counts and ages of wearer/other starts in the ten seconds
preceding t, and log of the four-gap span. For clarity, the four periods
per motion variable contribute eight history columns. Fit ridge after
training-only population standardization (omit constants, unpenalized
intercept, penalty 10 on summed squared error). Compare that model with
the same model plus log((g3+g4)/(g1+g2)) and with repeating the last
four-second RMS statistic. The predicted slope is negative. Score
mean squared error within each date, then average dates equally across
all scored folds, with each fold omitting the matching wearer as above.

## Failure and uncertainty

Require six dates with at least eight scored rows and both cue signs,
or call the test inconclusive. For a candidate association require
at least 1% MSE reduction against history, a negative coefficient in
the fit pooled across dates, and lower loss than repetition. Require
positive gain after removing the busiest date from both fits and
scores, a gain above the pre-cue control, and a rotation tail of at
most 0.05. The pre-cue comparison shifts all sensor and recent-start
features and the target 8 s earlier, retaining the cue and issue
schedule and ending the placebo target before t. Compare on the paired
subset. Rotate the cue in retained order within tag and REC, uniform
offsets including zero, 999 draws in sorted group order using NumPy
default_rng(1353), refitting each time. Report add-one upper tail with
ties against the hypothesis, delete-date estimates with refits and
jackknife standard error. Failure of a criterion on a supported panel
retires the forecast on these known dates.

Report timing sensitivity shifting sensor reads ±0.1 s on the paired
subset. To check Euler mixing, use the x component of each relative
body rotation vector (before.inv() * after with the #688 ZYX convention)
instead of wrapped roll, for both histories and target. Also report
the result restricted to windows staying within ±60° pitch including
follow-up, noting the restriction happens after issue. Report a sensitivity
omitting #1353's orientation-flagged 114b, 119b and 134a. A primary pass
with inconsistent sign under the body-axis check leaves the physical
interpretation inconclusive. Inspect source assignment with unique
offset matches and decoys as in [#688](../incoming/audit.py) on the
available paired dates. Acoustically unresolved examples can support
only a forecast about annotated timing and tag motion. Recount the
opportunities and independently reproduce the decisive losses without
changing the rule. Retain every prediction and error in the local replay.

## Planned replay

With Python 3.11, NumPy 1.26.4 and SciPy 1.16.2, set the numerical
libraries to one thread. Use an external directory D containing the
13 checked files and a writable external output R. From the repo root:

```sh
python3 -IB experiments/coda-roll/score.py "$D" --rows "$R"
```

The replay will report issued, lost and scored counts, date-level losses,
guard results and the input pins. The local row trace will contain input
locators, baseline and cue forecasts, outcomes, and losses for all
scored cases. No new recording is reserved.
