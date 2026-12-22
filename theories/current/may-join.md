# T-493 · Joining at the onset on the May 2018 tags

**Status: inconclusive (exploratory transfer check).** @Takexito · [#493](https://github.com/DenisSergeevitch/whales2human/pull/493) · [frozen plan](../../experiments/may-join-plan.md) · [scorer](../../experiments/may_join.py) · [independent check](../../experiments/may_join_check.py)

## The question in plain words

A tagged sperm whale (the *wearer*) starts a coda, a short pattern of clicks.
Does another whale start its own coda in the next second more often
than chance? On the 2014–2016 Dominica tags this happens more often than
expected. [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
reported a 1.77× overlap excess there.
[#548](https://github.com/DenisSergeevitch/whales2human/pull/548) (S19A),
which controlled for the other voices' own calling cycle, found 1.78× in
the first second after a wearer onset. Once codas with the wearer's pulse
interval are removed, its hazard ratio is 1.38 (0.82–2.30), not
distinguishable from no effect (value as reported for #548 at review of
#493; #548's code is not in this tree, so it was not recomputed here).
Those estimates come from the 2014–2016 deployments, and one tag dominates
them. (Earlier version: "Our own unsubmitted S19A run … found 1.78×", and
"Every one of those estimates comes from the same 2014–2016 deployments".)

That last statement was wrong, and the frozen plan (its question and
"Prior work checked") missed the counter-example:
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
([reply gap, 2018 replication](../current/reply-gap.md#replication-on-2018-tags-new-encounters))
already scored these same May S04 sheets and found overlaps by another
whale at **1.05×** expected (wearer-reply overlaps 1.54×). That measure is
close to our secondary "inside the wearer coda" count, **39 vs 33.06
(1.18×, p 0.18)**. Both say the overlap side of the pattern is weak on
these sheets. They are not the same estimand: #124 classifies adjacent
wearer/other pairs within 10 s, applies a voice check and permutes
intervals within bout and speaker, while ours counts every non-wearer onset
inside a wearer coda against a within-clip rotation. The primary here, the
1 s after a wearer onset, was not scored by #124. (Post hoc comparison,
added after review; the plan stays as frozen.)

Here the **same rule, unchanged**, is applied to different dates and
encounters, annotated by a different team. These are the May 2018
worksheets of Gubnitsky et al. ([S04](../../SOURCES.md#s04-may-recordings)):
sw140a and sw140b on 20 May 2018, and sw143a on 23 May 2018. The
worksheets give a wearer role per tag (`Focal`) but no whale identities,
so the animals' identities are unknown, and so is any overlap with the
whales recorded in 2014–2016. (Earlier version of this paragraph, and the
frozen plan's question, said "different whales"; that is not shown by
these data. Corrected after review of #493.)

## What was counted

- **Cue (case):** the first click of a wearer coda (`Focal` = 1) at time *s*.
- **Outcome (event):** the first click of a non-wearer coda (`Focal` = 0)
  in (*s*, *s* + 1 s]. The worksheets do not separate non-wearer voices.
- **Comparison:** within each worksheet (clip), all non-wearer onsets are
  rotated together around the clip's annotated span while the wearer
  stays fixed. This keeps the non-wearer stream's own rhythm and the clip's
  coverage. The expectation and the p value are exact (no random draws).
- **Local placebo:** the same count with every wearer onset shifted by
  ±2, ±3, ±4 or ±5 s. This compares the cue with nearby moments of similar
  activity.
- **Screens:** cross-view duplicate wearer codas (same day, other tag,
  equal click count, every gap within 2 ms) block their window. The
  omitted same-day views sw140b 19, 21 and 26 are read for this screen
  only (correction after review, below); they are never scored. Non-wearer
  rows that share clicks with a wearer coda or copy it as a possible echo
  are removed. Sheets without role labels are excluded.

## Result

Values after the four review corrections of #493. The first published
values and each change are listed under "Corrections after review" below.

| | Onsets in window (O) | Expected (E) | O / E | Exact p (O or more) |
| --- | ---: | ---: | ---: | ---: |
| **Pooled, 15 informative clips** | **45** | **32.13** | **1.40** | **0.021** |
| 20 May 2018 (sw140a + sw140b) | 38 | 22.97 | 1.65 | 0.003 |
| 23 May 2018 (sw143a) | 7 | 9.16 | **0.76** | 0.80 |
| sw140a | 13 | 3.95 | 3.29 | 0.001 |
| sw140b (most non-wearer rows, 137 of 241) | 25 | 19.02 | 1.31 | 0.106 |
| Without sw140b | 20 | 13.11 | 1.53 | 0.057 |
| Local placebo mean (8 shifts) | 31.75 | | 1.42 (O / placebo) | |
| Inside the wearer coda (secondary, #104 style) | 39 | 33.06 | 1.18 | 0.179 |
| Possible wearer rows removed by IPI (secondary) | 28 | 18.47 | 1.52 | 0.022 |

Power to reach p ≤ 0.05 if the true ratio were the S19A value of 1.78×
was **0.99** (0.987). The frozen gates needed O/E ≥ 1.25, p ≤ 0.05, O/E > 1 on
**each** date, O/E > 1 without the dominant tag and O/E above the
local placebo. The pooled size and p passed. 23 May went the other way
(0.76), so the gate failed. A deficit that small is not significant
(p for 7 or fewer = 0.31), so the failure rule was not met either. **Verdict:
inconclusive.**

### Post hoc diagnostics (added after the verdict; not gates)

- Two of the eight placebo shifts reached the real 45: +3 s gave **51** and
  −5 s gave **46**. The others gave 17–42. A window 3 s after a wearer onset often
  lands near the wearer's next onset, so this placebo is contaminated by
  real windows. Even so, the observed count is not clearly above nearby
  moments. That pattern is **consistent with** shared calling activity
  explaining part of the excess. It does not identify a cause.
- If the true ratio were 1.78×, only **3.4%** of planted draws gave 45 or
  fewer (2.9% before the wearer-credit correction). The May excess is therefore smaller than the S19A estimate.
- 23 May alone had power 0.65 at 1.78× (20 May alone 0.95; earlier
  version 0.58 and 0.96, before the power correction below). That date is too small to show
  a reversal on its own.

### Corrections after review (#493)

Earlier published numbers stay here. Each correction is a separate commit.

1. **Disputed wearer credits from the omitted views (implementation
   correction).** The launch manifest leaves out sw140b 19, 21 and 26, so the
   first scorer never compared sw140a wearer codas with them. [T-202](../failed/sensor-shape.md)
   had already found nine codas in a15/b19 and a16/b21 credited to **both**
   wearers. The repository duplicate rule ([experiments/README](../../experiments/README.md#which-recordings-count))
   requires a wearer-credit study to exclude disputed credits, and the plan's
   screen covers all clips of the date. The three views are now read for the
   screen only, under their existing [sensor-shape.sha256](../../experiments/sensor-shape.sha256)
   checksums. **9 sw140a wearer rows** (3 in clip 15, 6 in clip 16) are now
   blocked. None of their windows held a non-wearer onset, so O stays 45 and
   |W| shrinks. Earlier version → now: pooled E 32.74 → 32.13, R 1.374 →
   1.400, p 0.0270 → 0.0209; 20 May 1.611 → 1.654; sw140a 2.852 → 3.294;
   without sw140b 1.458 (p 0.078) → 1.526 (p 0.057); inside-coda 1.164 →
   1.180; IPI 1.482 → 1.516; power 0.991 → 0.987. Placebo counts and 23 May
   unchanged. The verdict stays inconclusive.
2. **Sheets with known disputed assignments (post hoc sensitivity, not a
   change of the primary).** Earlier S04 tracks omit sw140b_Coda_27 and
   sw143a_Coda_8 for uncertain assignments ([third-click transfer plan](../../experiments/third-click-transfer-plan.md),
   [approach-three](../failed/approach-three.md), [paired starts](../../discoveries/paired-starts.md)
   on interleaved callers under one role in May). This plan's frozen sheet
   rule excludes only sheets without complete binary roles, so both sheets
   (116 rows: 46 wearer, 70 non-wearer) stay in the primary score, which
   therefore carries this assignment caveat. Without them (they still feed
   the wearer-credit screen): 219 cases, 171 non-wearer onsets, **37 vs
   26.69 (1.39×, p 0.033)**; 20 May 1.62×, 23 May **0.73×**; without sw140b
   1.66× (p 0.040); placebo counts [41, 27, 14, 19, 16, 48, 29, 19], R_local
   1.39. The frozen gates would also give **inconclusive** here: the
   23 May reversal remains.
3. **Placebo exposure (post hoc sensitivity, not a change of the primary).**
   The plan truncates shifted placebo windows to the span and averages the
   counts, so a shift that pushes a window outside the annotated span counts
   unavailable coverage as zero and lowers E_local. That favours R_local > 1
   without any onset locking. The frozen R_local (1.417) is kept as the gate
   value, as the plan specifies. A matched version uses only the **220**
   unblocked cues whose windows at every shift lie inside the span, for the
   real count and for every shift, so each shifted window set has exactly
   the real one's exposure (asserted in both scripts). Real count 40
   (rotation E 28.84, 1.39×); placebo counts [42, 31, 17, 20, 17, 49, 36,
   22], E_local 29.25, **R_local 1.368**. It stays above 1, and as before
   the −5 s and +3 s shifts reach or pass the real count, so the local
   comparison still does not separate onset locking from shared activity.
4. **Power under the planted ratio (implementation correction).** The plan
   defines power as the chance that the test reaches p ≤ 0.05 on planted
   data. The first scorer and the checker took p from the observed stream's
   rotation null, although planting moves onsets and changes that null
   (a 10 s toy clip with ten evenly spaced onsets and one window gives
   0.56 that way, 0.08 with the actual test). Both scripts now rebuild each
   draw's planted onset positions and recompute its rotation null (floating
   point, checked against the exact sweep). On the May data the pooled
   power is unchanged at **0.987** (1,973 of 2,000 draws either way), so the
   failure gate is unaffected: power ≥ 0.80, but p 0.021 ≤ 0.05. Post hoc
   per-date power: 20 May 0.956 → 0.954, 23 May 0.579 → 0.650.
   Disputed-sheet sensitivity power 0.985 (unchanged).

### Correction during the check

The first scored run gave placebo counts [44, 31, 18, 21, 17, 51, 42, 26],
E_local 31.25 and R_local 1.440. The independent checker counted four more.
The scorer had clipped shifted placebo windows at the clip's first click
with a half-open edge, which dropped an onset lying exactly there. After
the fix (separate commit, with a self-test that fails on the old code), the
counts are [46, 31, 19, 22, 17, 51, 42, 26], E_local 31.75 and R_local 1.417.
No gate or verdict changed.

## Accounting

27 worksheets: 8 have blank role labels (all sw140b: 7, 8, 28, 30, 31, 33,
36, 38) and are excluded. That leaves 19 sheets with 515 rows (243 rows
fell in the excluded sheets; 758 total). No row had a click-count
mismatch. These 19 sheets include sw140b_Coda_27 and sw143a_Coda_8, which
other S04 tracks treat as disputed assignments (sensitivity above). 274 wearer onsets (cases): 265 used, **9 blocked by the
cross-view duplicate rule**, all sw140a rows matching a wearer row in the
screening-only views sw140b 19 and 21 (55 wearer rows read in the three
views). Among the scored sheets alone no sw140a wearer coda matched an sw140b
wearer coda; the closest equal-count pair there differs by at most 2.167 ms
per gap (printed by `--posthoc`), just over the 2 ms limit. (Earlier version: 274 used,
0 blocked, because the omitted views were not read.) sw143a has no partner tag that day. 241 non-wearer rows: 0 removed
as shared clicks and 0 as echo copies, so 241 were kept. Four clips have no non-wearer rows
and contribute nothing (sw140b 14, sw143a 1, 6, 9). Totals reconcile in
the scorer output. Of the 45 cue-window onsets, **38 come from 20 May**
and 25 from the single tag sw140b. Cases are not animals. sw140a and sw140b
were on the same day and may record some of the same non-wearer codas.

## Independent check

A separate agent wrote [may_join_check.py](../../experiments/may_join_check.py)
from the frozen plan alone, without reading the scorer. It has its own
worksheet reader and its own screens. For the exact rotation distribution it
uses brute-force midpoint evaluation between all breakpoints instead of the
scorer's event sweep, with the same estimand and the same exact Fractions.
It reproduces every accounting count and every per-clip N, |W|, L, O and E.
It also reproduces the per-tag, per-date and pooled O, E, R and exact p
(identical rational values, printed to six decimals), the dominant-tag drop,
the power (0.991 first, 0.987 after the corrections; same seed and draw order), both secondaries and the
verdict. After review both scripts were corrected and extended in the same
way, each in its own code; they agree on every corrected and post hoc number. The only disagreement was the placebo edge bug above, now fixed in
the scorer. The checker does not repeat the S19A date-convention check or
the planted join and avoidance self-tests, which only the scorer runs. This
checks the calculation on the same data, not the biology.

## What this can and cannot say

- The worksheets are annotated excerpts. An empty window means *no
  annotated onset*, not silence. The rotation holds each clip's coverage
  fixed, but it cannot correct for coverage that changes within a clip.
- Non-wearer voices are not separated. The S19A own-cycle control
  therefore cannot be repeated here. The rotation keeps the pooled
  non-wearer rhythm instead.
- `Focal` is the annotators' wearer assignment. The IPI secondary removes
  non-wearer rows close in pulse interval to the wearer and leaves 1.52×
  (28 vs 18.47; earlier version 1.48×, before the wearer-credit
  correction).
  IPI scatter within a whale is large, so this does not prove separate
  callers.
- No model is fitted, so dropping the dominant tag means recomputing O, E
  and the exact null without it.
- Two dates are one more than none, but they are not enough to separate a
  general pattern from date-to-date variation.

## Next decisive test

Score the unchanged 1 s rule on a third independent set of encounters with
voice-separated annotation. On each date, compare it with the
non-wearer voices' own calling cycle and with a placebo that avoids other
wearer onsets. Freeze the rule before opening the data.

## Reproduce

See [experiments/README.md](../../experiments/README.md#may-onset-join).

## Sources

[S04](../../SOURCES.md#s04-may-recordings) worksheets (Gubnitsky, Mevorach,
Gero, Gruber and Diamant 2025) and [S19A](../../SOURCES.md#s19a-retagged-deployment)
`Tag` and `Date` columns (Assayag et al.), used only to check the date
convention. No rows are redistributed.
