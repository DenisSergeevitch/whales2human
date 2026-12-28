# T-3505 · Can clicks predict whether B leaves its recent depth range?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-boundary-plan.md) · [All 2,000 forecasts](../../experiments/paired-boundary-results.csv) · [Replay](../../experiments/README.md#paired-boundary)

**Simply extending the listener's recent vertical speed beat every
timing forecast.** The most promising apparent improvement came from
reducing false alarms. The model assigned zero probability to the
only actual crossing in that test.

[#3501](https://github.com/DenisSergeevitch/whales2human/pull/3501)
asked about unsigned deviations from a line. [T-2941](paired-calibration.md)
asked about reversal. Here B could continue descending at the same
speed and pass the deepest point of its previous five seconds. Can
timing distinguish continued travel from a change of course?

## One family of probability forecasts

One second after B's annotated call end, rounded down to tenths,
take its last five one-second median depths. At each of the next
five seconds ask whether B is deeper than the maximum, shallower than
the minimum, outside either bound, or on the opposite side of the
old midpoint from where it started. A crossing followed by a return
before that second need not count.

Project recent speed (J). Blend that event prediction with the previous
window's outcome and training frequency in proportions 2:1:1. Add a
fitted correction for timing × prior activity and clip to [0,1].
Ten timing features × ten movement measures × four events × five
seconds yield 2,000 forecasts on the **same** 81 calls. See the plan
for exact formulas. Rank by relative reduction in date-balanced Brier
score against the blend. Lower scores are better.

| Event | Positives at seconds 1 to 5, each out of 81 | Best cycle | Second | Blend | With timing | Speed alone |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Deeper | 55, 55, 55, 55, 55 | 63 | 3 | .04843 | .03991 | .00667 |
| Shallower | 23, 23, 21, 21, 23 | 586 | 1 | .05596 | .04735 | .00667 |
| Outside | 78, 78, 76, 76, 78 | 713 | 3 | .03406 | .03064 | .02667 |
| Opposite side | 1, 2, 2, 1, 1 | 520 | 5 | .01980 | .01345 | .00667 |

930 improved on the blend, 223 by at least 5%, and 355 improved on
each date. **Retire all 2,000.** Even the smallest loss relative to
J was positive (0.00000212). This rules out choosing any of these
corrections over the projection on this panel. The blend itself
handicaps them when travel is steady. A direct correction to J would
be a separate experiment.

## The 32.04% improvement that missed the event

Cycle 520 used log(third gap / second gap) times the absolute change
in B's speed between prior windows. It beat the blend on 37 calls and
tied on 44. Its biggest saving was .04661 on 090a line 2195 → 090b
line 2482. All savings came on negatives. On March 31, lines
090a:2040 → 090b:2325, B was across the midpoint at second five.
Neither training date had any such event. Both the blend and the
corrected forecast assigned zero, incurring the maximum loss of one.
J always predicted no crossing here, scoring 1/(3 × 50) = .00667.

* Gains over the blend by date were .014719, .004305 and .000006.
  Equal calls gave .003386. Omitting each test date without refitting
  gave .002155, .007362 and .009512.
* The training rate alone scored .006733. Motion alone correcting the
  blend scored .014853, timing alone .017282, constant correction
  .018394 and the one-call timing shift .013777. Predicting the earlier
  window containing the call saved .028217 versus .006343 afterward.
* All ten reruns saved .004295 to .007489 over the blend. Only ten-second
  spacing changed membership (33 lost, 12 added, 60 retained).
  In 428 of 999 rotations within tag, at least one forecast reached
  the observed 32.04% gain. Median rotated maximum 31.34%, adjusted
  fraction .429. Rotation can disrupt dive phase.

## Evidence limits and next test

The [release screen](../../experiments/paired-boundary-archive.md)
found no new qualifying pair. I reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Previous results known. Hold out March 19, March 31 and April 1, 2015
in turn (4, 50, 27 calls). All simultaneous views including S01 belong
to their date. Individuals may recur. Even three independent favorable
date signs give only 1/8 one-sided.

Of 245 unique matches, 107 failed roles, four were disputed, 11 had
other click counts, one failed timing agreement and 41 were too close
together. No further coverage loss. A has wearer credit and B a
compatible nonfocal mark. Whole-record annotation matching is retrospective.
Direct arrival, echo, clock drift, attachment and caller identity remain
unresolved. Abstain on causal order for every pair. 65 windows include
later B annotation starts. Ongoing exchanges could influence movement.

All 2,000 synthetic checks recovered the planned 80% correction before
clipping. Changing held outcomes left forecasts fixed. Independent
calculation from source files matched event counts, J scores, 162,000
case gains, date averages, component corrections and rotation fractions
within 1e-10. This cannot establish sensitivity to rare responses.

Keep the [listener conclusion](../current/listener-summary.md) unchanged.
Test against J on unused paired dives with continuous synchronized sound
and depth, independently verified callers and direct arrivals. Seek
actual crossings across independent dates before interpreting a gain.
