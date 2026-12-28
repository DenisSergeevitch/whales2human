# T-3516 · Does the value of click timing depend on prior movement?

26 December 2026 · @loglapa with Codex · [Plan](../../experiments/paired-incremental-plan.md) · [All 2,000 forecasts](../../experiments/paired-incremental-results.csv) · [Replay](../../experiments/README.md#timing-and-activity-interactions)

**Extending the listener's recent speed beat every fitted interaction.**
The earlier lead, cycle 54, saved 9.47 mm against a model with separate
effects. Its error was still 68.95 mm higher than simply continuing
at the same speed.

## What the previous comparison left open

In [#3509](https://github.com/DenisSergeevitch/whales2human/pull/3509)
multiplying log call duration by the presumed caller's recent change
in speed improved four-second travel forecasts on three dates. A raw
product can also act like one of its factors. This follow-up tests the
extra contribution of a centered product after allowing for both factors,
B's speed and B's change in speed. The new model also changes scaling,
regularization and the intercept. Only the within-study comparison
isolates adding the product. The earlier result remains exploratory.

One second after the annotated end on B, rounded down to tenths, project
B's recent vertical speed. Fit corrections to this projection by ridge
regression on two dates to predict the third. Fit scaling on training
data only. Score absolute error in metres, averaging first over calls
within each date, then equally across dates. Ten timing features × ten
activity measures × four travel measures × five horizons give 2,000
forecasts. Quantities from the same one-second steps are dependent.

| Travel | Best cycle by relative gain | Seconds | Separate effects (mm) | Add interaction (mm) | Speed alone (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Down | 1644 | 4 | 291.68 | 274.68 | 200.94 |
| Up | 669 | 4 | 76.18 | 68.19 | 64.92 |
| Total | 193 | 3 | 292.20 | 255.40 | 198.64 |
| Net | 519 | 4 | 397.97 | 371.75 | 260.48 |

641 improved on separate effects, 44 by at least 5% and 194 on every
date. Even the closest forecast to speed alone (686) lost by 2.39 mm.
Retire all 2,000 under the frozen rule.

## Two checks on apparent gains

**Cycle 54, chosen before scoring.** For four-second total travel,
error dropped from 318.93 to 309.45 mm after adding the interaction.
The corresponding errors were 331.66 mm for motion alone, 292.78 mm
for extrapolating acceleration and 240.51 mm for continuing speed.

* Gains over separate effects were 11.78, 9.93 and 6.70 mm by date.
  Equal calls gave 8.95 mm. Leaving each test date out without refitting
  gave 8.32, 9.24 and 10.86 mm. There were 45 wins and 36 losses.
* Starting B's forecast half a second earlier cost 1.40 mm. Predicting
  the previous window containing the call cost 46.66 mm. Shifting timing
  one retained call still saved 7.29 mm. Each comparison uses its own
  refitted baseline. All 999 rotations produced a best percentage gain
  at least as large as the observed 2.97%.

**Cycle 193, selected by ranking.** Log duration interacting with the
absolute difference in prior depths saved 12.595% on three-second total
travel. The depth readings are asynchronous and cannot measure distance
between whales. Gains were 57.45, 29.03 and 23.93 mm by date. Moving
the forecast half a second later cost 2.30 mm. Ten-second spacing cost
15.93 mm. This was the only sensitivity change affecting membership
(33 lost, 12 added, 60 retained). Earlier-window and one-call-shift
gains were 3.16 and 30.11 mm. Of 999 joint within-tag timing rotations,
877 yielded a maximum at least as large (adjusted fraction .878).
The median rotated maximum was 20.48%. Rotation can disrupt dive phase.

Both models made their largest saving on 090a line 2120 → 090b line
2405 (338.29 and 282.09 mm), and their largest loss on 090a line 2195
→ 090b line 2482 (259.53 and 246.29 mm). These are shared examples.

## What can be inferred?

The [Delaware search](../../experiments/paired-incremental-archive.md)
found a historical archive lead but no new verified pair. I reused
Dominica Sperm Whale Project records via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). March 19, March 31 and
April 1, 2015 contributed 4, 50 and 27 calls. All simultaneous views,
including S01, belong to their recording date. Earlier outcomes were
known and animals may recur. Even three independent favorable date
signs would give only 1/8 one-sided.

Of 245 unique matches, 107 failed roles, four were disputed, 11 had
other counts, one failed gap agreement and 41 failed spacing. No
further coverage loss. A had wearer credit and B a compatible nonfocal
annotation. Whole-record matching is retrospective. Attachment, echoes,
clock drift, identity and direct arrivals remain unresolved. Abstain on
causal order throughout. Later B marks start in 65 windows. Ongoing
movement and exchanges could explain apparent gains.

The planted interaction lowered penalized training loss in all 6,000
cycle and fold combinations. Changing held outcomes left predictions
fixed. An independent calculation from source files using a separate
regression solution matched 162,000 individual gains, main errors,
date averages, time controls and rotation fractions within 1e-10.
I corrected a timing versus activity column mix-up in the independent
motion-only check before comparing again. The scorer and plan did not
change. These checks cannot measure sensitivity to a real response.

Keep the [listener conclusion](../current/listener-summary.md) unchanged.
The next decisive test needs unused paired dives with synchronized
continuous sound and depth, verified callers and direct arrivals. Retain
speed alone as a comparator even when testing interactions.
