# T02 — The latest observed gap trend missed the next-opening forecast

**Retire the fixed-landmark prediction on these annotations.** The latest
observed slowing in A gave positive coefficients on every held-date fold,
but saved just 0.001209 log units over history, not the planned 0.02.
Simply repeating B's own last opening ratio beat both fits. This is
conditional on another marked call, not a prediction of physical movement,
hearing, or a demonstrated listener response.

Owner @loyderhy2 (Alexey Bulygin); OpenAI ChatGPT/Codex designed, implemented
and checked the analysis. [PR #1283](https://github.com/DenisSergeevitch/whales2human/pull/1283)
· [Shared rhythm](../current/shared-rhythm.md)
· [frozen plan](../../experiments/observed-tail-opening-plan.md).
Local plan commit 5bc13728244cbc3e02714e3764310786a7554490 preceded scoring;
the identical plan was published afterwards in f4d2cb67480af927b35005fffb6587342eb85ab2.
Related #1089 examines an early cue and reversal, and #512 examines the
ending of a repeat and return identity; here we measure the latest observed
gap at a fixed clock rather than using retrospective call-end position.

## Prediction and sample

At one second after the first marked arrival of A, compute log(last observed
gap / preceding observed gap) with at least four clicks observed. Compare
a train-only ridge using B's preceding opening ratio, A's first opening ratio,
elapsed time between starts, count of previous starts and observed A click
count, with the same predictor plus the cue. Outcome: log ratio of B's
second to first gap on its immediate next annotated start 0.25–8 s after
the landmark. The strongest rival is local persistence and shared activity,
including movement already underway. No movement measurements were used.

Sharma et al., [S01](../../SOURCES.md#s01-dominica-dialogues), pinned
dialogue CSV with verified SHA-256, seven used development dates; one
primary tag per date (see plan), other same-day views for disputed-wearer
screening only. S19A reannotations, S06 aligned sensors and later dates
are not independent alternatives to the same encounters and are not read.
All date folds use the others only; the same animals may recur. No new
independent recordings, no field intervention, no source table redistributed.

The source annotators used photo identification, sound direction and pulse
information. Our local roles are not independently verified. We exclude
possible disputed wearer credits by cross-tag shape, overlapping opposite-role
copies (same shape within 2 ms, onset within the earlier call or 250 ms),
competing marks within 2 ms, and ties. A full-row attribution screen is
retrospective, not a real-time classifier; physical reception, direct paths,
clipping, clock drift and attachment are not established. Only marks at or
before the landmark define the acoustic feature. Earlier complete calls,
including the last B, had finished before A. A's future gaps may enter
the retrospective copy screen but not the cue. The fixed clock and
immediate-next-mark restriction avoid a retrospectively chosen coda end.
The 140 provisionally eligible A starts are counted *before* checking that
the next annotation is outside the landmark/lead window; they are not
all live forecasts. The scored 42 have no intervening marked starts.
No unannotated interval is interpreted as silence.

## Results

Primary tag rows: 2,491, of which 1,525 had A roles. Excluded before the
provisional gate: 968 no adjacent B history, 264 B history short/overlap/old,
122 insufficient observed A marks, 31 ambiguous source/clock (140 remained).
Among 140: 71 first following marks outside the timing window, 24 next not
a measurable B, 3 no following mark, 42 scored. No duplicated target row,
no eligible score on April 24. Counts are of marked codas, not independent whales.

| Date | Turns | Own repeat MAE | History MAE | Plus cue MAE | Gain |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 2 | .137197 | .164655 | .141607 | +.023049 |
| 2014-04-29 | 2 | .063013 | .012185 | .028913 | -.016728 |
| 2015-03-02 | 28 | .091791 | .104398 | .110075 | -.005677 |
| 2015-03-19 | 1 | .015237 | .020892 | .063515 | -.042623 |
| 2015-03-26 | 7 | .052420 | .190189 | .128029 | +.062160 |
| 2015-03-31 | 2 | .046313 | .068766 | .081692 | -.012926 |
| Equal date | 42 | **.067662** | .093514 | .092305 | +.001209 |

The cue gains only 1.29% against history and loses to persistence by 36.42%
(relative MAE). 17 individual errors improve, 25 worsen. At six dates the
exact descriptive date-sign-flip tail is 29/64; date deletion with fixed
predictions changes gain from -.010981 to +.009976. Largest date supplies
28/42; it does not provide the gain. Dates and overlapping training folds
are not independent and sign flips are only a descriptive sensitivity.
Within REC/role cyclic rotations (499 draws, 33 movable cases) mean gain
-.004233; 5/500 including observed are at least as favorable. This limited
rotation does not rescue failure of the practically important improvement
and persistence criteria, and preserves only local annotation structure.
The 500 ms lead challenge gives 40 cases; repeat .068516, history .097853,
augmented .097217, gain +.000636; date sign flips 31/64, rotation 11/500,
deletion range -.012094 to +.010552. No threshold tuning.

Example S01 CSV lines (header 1) 2229/2230/2231, sw090a004_29065:
target log ratio -.013507, history -.043082, with cue -.093325.
The cue pushes the answer further away. Lines 1579/1580/1581 have near-zero
target +.003880, baseline -.060635, augmented -.107218. Full row locators
and features can be emitted locally with --details. Independent
decimal-clock reconstruction checks each selected row's direction, landmark
and target lead; an alternative augmented least-squares ridge solver verifies
the two mean losses to 1e-8. It is a separate implementation on selected
rows, not independent selection or independent biological replication.

## Replay and next decisive test

[Commands](../../experiments/README.md#observed-tail-opening), script
[analysis](../../experiments/observed_tail_opening.py) and
[check](../../experiments/observed_tail_opening_check.py). No raw inputs
or local output are committed; use Python 3.11+ and NumPy 2.3.5.

The small local association is compatible with shared state or annotation
effects, and the weaker fit cannot establish a listener forecast. Seek new
paired tags with direct arrivals independently assigned and synchronized
pressure/motion available before the cue. Use the same clock and lead with
continuous coverage, prior B behavior, A prior movement and local phase
matched controls. Test on independent encounters and report uncertain
assignments. Do not change the discovery table or progress bar.

## Post-score reviewer-requested checks

The [review](https://github.com/DenisSergeevitch/whales2human/pull/1283#pullrequestreview-6459467145)
arrived after the initial scoring. The [dated amendment](../../experiments/observed-tail-opening-review.md)
adds a five-turn per-date support screen and a latest-gap baseline, without
changing the original selection. Only 35 turns on two dates pass the new
support screen, below four dates. Across all 42 returns, the richer history
scores .092715 and adding the cue .091188, a gain of .001528, not .02 and
worse than repeating B. Separating the retrospective end status gives:

| Subset | n | Dates | Repeat | Base | Base+cue | Base+latest | Base+latest+cue |
|---|---:|---:|---:|---:|---:|---:|---:|
| A ended at landmark | 30 | 5 | .093107 | .098046 | .082696 | .095060 | .080008 |
| A ongoing at landmark | 12 | 5 | .041109 | .116793 | .117982 | .111349 | .113741 |
| Dates with at least five turns | 35 | 2 | .072105 | .147294 | .119052 | .137519 | .112186 |

The retrospective ended group performs better than the ongoing group; its
improvement over repeat is still below .02, many date cells are tiny, and
ending status is not available with certainty from live audio at the
landmark. The stricter date subset has a gain against the weak fitted
baseline but loses to repetition and fails the support floor. No restart
or retuning on the same observations. This supplies no reason to advance
the listener check. The [per-turn results](../../experiments/observed-tail-opening-results.csv)
include every 250 ms scored target and the prediction errors (original
and richer models); this is our derived compact output with source row
locators, not the source annotation table. The 500 ms checks and all
exclusion counts remain reproducible with the original script.
