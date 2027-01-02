# When would click pace force a change of partner?

T-3787 · [#3787](https://github.com/DenisSergeevitch/whales2human/pull/3787)
· Performed by: @weals-theater with OpenAI Codex · 27 December 2026
· exploratory audit · [Plan](../../experiments/pace-crossover/plan.md)
· [Replay and credit](../../experiments/pace-crossover/README.md)
· [Movement guide](listener-summary.md)

**On 709 of 743 local trios a fixed choice could reproduce every
depth forecast made by choosing the faster click train.** On the
remaining 34, even perfect targets would leave at most **0.285 m**
of gain when averaged over the whole panel. Allow the rival one
change of rule per trio and the ceiling falls to **0.040 m**.

## What this comparison asks

[T-3368](pace-depth-choice.md) by @ormeilu asked if faster search
clicks pick the more useful of two hunting depths. Its 1,193 forecasts
on reused Blake Escarpment recordings give the same absolute errors
here. Faster saved 0.375 m against averaging the forecasts and lost
0.953 m against choosing the deeper track. The original 1 m target
was for improvement over averaging. **We apply that scale to a
different question.** Can the timing of changes in choice buy that
much over every stable preference on the same trios?

At the end of each complete minute project focal B's last depth
change once more. Move that estimate at most 10 m toward each of two
well-separated companion tracks X and Y. Forecast B's depth 60–120 s
later using the adjustment toward the shorter median click interval.
Group by recording and the same B, X and Y. A rival may always choose
X, Y, the deeper track or the shallower one throughout that block.
Depth order can change. Take the best rival **in hindsight** for each
block. This deliberately generous benchmark measures distinguishability.
A live observer cannot know the best rule in advance.

## A bound that needs no targets

Write F for the pace choices and R for any allowed sequence of rival
predictions. For any possible target y,

```text
|R − y| − |F − y| ≤ |R − F|.
```

Sum within each block, then take the minimum over allowed rivals
on both sides. Equality holds simultaneously for all rivals if each
target is F. Thus the smallest total distance from F to a rival is
the **sharp upper limit** on the gain. Even without outcomes, a rival
minimizing that distance reproduces F whenever the limit is zero.
It can use the entire sequence of choices to do so. This is a bound
conditional on fixed forecasts, with target cells free to vary.
Changing an actual trajectory could also change a later forecast.

Divide by all scored decisions per file. Average files within each
run of consecutive recording dates, then runs. Repeated windows and
overlapping recordings have no claim to independent votes.

| Best rival per block | Maximum possible gain | Observed gain |
| --- | ---: | ---: |
| Fixed track only | 0.292 m | — |
| Fixed depth rank only | 0.286 m | — |
| Any of the four fixed rules | 0.285 m | −1.993 m |
| At most one rule change | 0.040 m | −2.294 m |

The minus signs reflect the advantage of hindsight, especially in the
470 single-decision blocks. They do not measure a biological preference.

## Where the contrast survives

Of 36,156 focal minute rows, 2,374 yielded forecasts. Files ended
early for 702 and 479 lacked a later depth, leaving 175 files on
31 dates in 20 runs. Of 455 scored decisions where the two predictions
differed, only 90 belonged to the 34 blocks with positive fixed-rule
ceilings, in 11 runs. Four blocks in three runs still allowed an
advantage over the one-change rival.

Post-score inspection found nine wins, two ties and 23 losses against
the best fixed rule within those 34 blocks. For example on BLE2018-508
at 13:29:34 UTC on 10 September 2018, B1's forecast in minutes 2 and 3
switched from track 2 to 0. Pace gave 844 and 816 m against targets
844 and 806 m. The best fixed rule cost 16 m more in total.
On BLE2019-705 at 00:59:56 UTC on 4 July 2020 the four choices for B0
lost 40 m in total against a fixed rule despite 40 m of possible gain.
All four blocks distinguishing a second change lost to the one-change
rival. [Run scores, exclusions and examples](../../experiments/pace-crossover/result.txt)

* Omitting any one run gives 0.222–0.300 m for the primary ceiling.
  It is 0.508 m with equal row weights, 0.307 m at 40° separation
  and 0.351 m on days marked sperm. Splitting blocks by the sign of
  B's current depth change gives 0.202 m and leaves zero for one
  switch within each part.
* Across all 2,374 issued forecasts, keep observed targets. Set missing
  ones to F, then the opposite forecast. These jointly maximize and
  minimize every rival's excess loss because each chooses one of the
  same two projections. The resulting sharp interval is −4.527 to
  −0.374 m, conditional on the issued rows. It is no estimate of the
  missing depths.
* On the other 28 deployments no forecast qualified. A post-score
  inventory found only five file-minutes with three depths before
  screening. Three were on days marked other. The remaining two
  had 12.9° and 12.4° minimum separation, below 20°.

## Next test

Use this [bound](../../experiments/pace-crossover/score.py) before
opening outcomes on new, longer recordings. Seek repeated switches
of pace rank while depth order holds and the two projected depths
still differ. Verify direct arrivals, continuous depth on B, movement
before each change and independent source identity. Then compare
against a preference learned from earlier encounters only.

The [T-2986 tables](../../tools/whale-minutes.md) use later information
for tracking and selection. Corrected orientations cannot exclude
echoes, mixed tracks, gaps in coverage or other species.
Depth and pace share detection errors. Neither a shared prey layer
nor an already changing dive is ruled out. These reused
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) tables cannot
establish reception, response or its absence. No discovery changes.
