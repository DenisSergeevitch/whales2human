# Finding a click when its position is hidden

[T02 report](../theories/failed/hidden-pulse.md) · [Initial plan](hidden-pulse-plan.md) · [Attenuation](hidden-pulse-attenuation.md) · [Thresholds](hidden-pulse-thresholds.md) · [Mask widths](hidden-pulse-near.md) · [Asymmetry](hidden-pulse-side.md) · [Replay](README.md#hidden-interior-pulses)

## Coverage and selection

All evidence reuses 2 March 2015 on sw061b. The three focal fours from [S82R](../SOURCES.md#s82r-recording-identifiers) that match this tag and date agree with [S01](../SOURCES.md#s01-dominica-dialogues) on catalogue keys and match [S19A](../SOURCES.md#s19a-retagged-deployment) on lines 600, 738 and 739. The REC labels agree. None has a direct mapped clip. Do not apply a recovery result to them.

For the other comparisons we use [S07](../SOURCES.md#s07-wham-clips) clips 1204–1422. The audio in 1390 already occurs in 1366. The other 218 map to S19A lines 2–219. For the 71 predicted intersections, exact shared samples agree at the predicted position (48) or one frame either side (11 earlier, 12 later). Linking the clips by these shared samples gives 81 singletons, 64 pairs and three triples. The resulting 148 groups can share an encounter and a source. Each marked row counts once even if two clips share sound.

Of 103 fives, line 106 fails the 10 ms gap floor. Of the 102 left, 57 focal and 23 nonfocal have shape H. Fourteen focal and eight nonfocal do not. All 46 fours pass and are nonfocal. In an additional check of recorder context, 45 of the 46 fours fall outside both REC excerpts supplying the 23 nonfocal H. Only one four shares an excerpt with nine of these H. No four shares a sample group with one of these H. Comparing roles or excerpts can mix recording quality with call type. Focal means the annotation, with no independent attachment or emitter check here.

## Fixed detector

Each omitted position gives one view. Mark times are hidden from selection. At reduced gain the waveform itself can still carry information about the location of the edit. The shortest retained original gap among the eligible fives is 4,935 frames, so the 1,200-frame guard excludes no part of a ±240-frame success window. All competitor checks use the other rows on this tag, including unmapped ones. An early reader allowed 40 gaps in place of 39. Both gave the same 7,164 times. The replay uses 39.

| Audio and competitor exclusion | Ready all three | Located all three with delay | Located all three without delay |
| --- | ---: | ---: | ---: |
| Filtered, 3 ms | 91 | 89 | 87 |
| Filtered, 10 ms | 85 | 84 | 83 |
| Raw, 3 ms | 26 | 26 | 26 |
| Filtered, 3 ms, omit first largest shared group | 89/100 | 87/100 | 85/100 |

Of 306 primary views, 30 failed on anchors. Of the other 276, two returned nothing, 269 located the hidden mark and five chose a different peak. The three positions had 90, 89 and 90 successes. Dropping only the requirement to match the median anchor delay gives 263. Per-peak stereo quality checks still apply. A geometric guess halfway through the longest gap gets zero calls right at all three positions. Ninety calls have at least one successful view with delay. There are 199 views with multiple candidates and 202 with at least one decoy farther than 2 ms. Of 75 views with just one candidate, 72 are right. Only 19 calls get all three right with no alternatives. Removing any one shared group leaves a delay improvement of 1.00–2.02 percentage points. A synthetic delayed copy can pass the same checks. In a separate synthetic test with an otherwise silent background, even weak filter sidelobes could pass a relative level threshold. The revised test for anchor failure put one mark in the excluded edge region. No field criterion changed.

## Reduce the amplitude, then detect peaks again

The following counts use the original 3 to 5 ms envelope. A view with a wrong lead has a selected peak farther than 2 ms. “Wrong yielding H” describes the resulting rhythm even if the original lacked H.

| Gain | Located all three /102 | Without delay | Change score only | Correct views /306 | Wrong leads | Wrong yielding H | Of these, different slot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 89 | 87 | 89 | 269 | 5 | 2 | 0 |
| ½ | 84 | 80 | 59 | 262 | 10 | 6 | 2 |
| ¼ | 1 | 1 | 1 | 87 | 78 | 45 | 2 |
| ⅛ | 0 | 0 | 0 | 1 | 81 | 47 | 2 |
| 0 | 0 | 0 | 0 | 0 | 81 | 47 | 2 |

Every all-three success at reduced gain belongs to the original 89. At quarter gain, 111 views had ready anchors and no peak passing selection. Of the 45 wrong H, six started from non-H. Only 132 views and two whole calls could meet the relative level floor even admitting any nearby detected maximum with ready anchors. With delay fixed at 4 µs, dropping the floor raises all-three success from 1 to 58, any success from 64 to 67 and correct views from 87 to 185. Thus the collapse depends strongly on the cutoff. The score-only comparison freezes everything except the levels of initially eligible peaks near truth. Weakening the actual audio changes the competition too.

## Give the detector hindsight

A delay tick is 1/32 sample at 120 kHz. We check all 613 half-tick differences through 306 ticks. The original 4 µs gate admits through 30 half-ticks. At each allowance the strongest eligible peak wins, ties to earlier time. Increasing the final level floor can only reject that winner. For H, use the minimum qualifying winner ratio over the three views as the target score, the maximum over eligible substitutions as the control score and −1 for failure. For a cap allowing k exposed controls require the score **strictly greater** than the (k+1)th largest control score. A boundary of −1 disables the floor. The higher boundary enforces both caps. Use full precision. Eight decimal places in an early printout could admit an extra control. Independently sweeping all distinct positive target ratios with ties included reproduces the optima and prints the complete tradeoff.

| Gain | Best location /102 | Nonfocal H /23, fixed | Best with fours only | Best with both caps | Pooled H /80, masked cap only |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 89 | 20 | 20 | 20 | 69 |
| ½ | 87 | 18 | 19 | 18 | 66 |
| ¼ | 59 | 1 | 16 | 6 | 8 |
| ⅛ | 36 | 0 | 13 | 0 | 3 |
| 0 | 0 | 0 | 0 | 0 | 0 |

Best location ignores H and controls. Even a separate delay choice per view reaches only 76/102 at quarter gain. The fixed rule exposes 1/46 observed fours. Raising its quarter floor alone never helps. Using only 42 anchor-qualified fours permits the same two exposures. With the original narrow zero controls a 16/23 score at quarter gain requires at least six exposed nonfocal zero controls if two fours are allowed. The cap allows one. Three suffice for 12/23 with no four exposed.

## Change the width

Short means full attenuation through 3 ms, returning to normal by 5 ms. Long means 10 and 15 ms. Targets have quarter gain at the center and zero controls have zero gain. All caps count calls. For nonfocal H allow at most two of 46 observed fours and one of 31 zero controls. For pooled H allow five of 102 zero controls alone.

| Target | Zero control | Best nonfocal /23 | Best pooled /80 |
| --- | --- | ---: | ---: |
| Short | Short | 6 | 8 |
| Long | Short | 6 | 8 |
| Short | Long | 16 | 50 |
| Long | Long | 18 | 66 |
| 20 to 25 ms | 20 to 25 ms | 18 | 66 |
| Short | Any of the three widths | 6 | 8 |

The crossed short and long rows were added after seeing the joint changes. The last row uses the union of exposed controls across all nine views per source call. Every row optimizes separately. The selected nonfocal delay allowance changes from 3 to 14 half-ticks when only the short zero control becomes long.

### Hold the detector fixed

We froze the settings for the third row, including level boundaries at full precision, before checking the two asymmetric masks. The [side plan](hidden-pulse-side.md) predicts greater benefit from widening after the mark than before, sufficient to pass the cap. The target audio and the detector stay fixed within each row. Entries count exposed calls, defined by any H substitution. The four-mark controls have no artificial edit.

| Detector | H recovered | Short on both sides | Long before only | Long after only | Long on both sides |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fitted nonfocal | 16/23 | 12/31 | 12/31 | 1/31 | 1/31 |
| Fitted pooled | 50/80 | 62/102 | 62/102 | 5/102 | 5/102 |
| Original nonfocal | 1/23 | 5/31 | 5/31 | 3/31 | 3/31 |
| Original pooled | 1/80 | 26/102 | 26/102 | 4/102 | 4/102 |

Both predictions held for the fitted settings. Widening only before never changes the set. Widening only after exactly matches widening both ways. In table order the numbers leaving the exposed set were 11, 58, 2 and 22, with 0, 1, 0 and 0 entering. The nonfocal rules expose 2/46 and 1/46 observed fours respectively. The original nonfocal setting still fails the zero cap. Detected anchor positions and failure status never changed across widths. This does not guarantee unchanged amplitudes, delays or noise floors.

At the original settings the short zero edit leaves 81 substitutions among all 306 views. All 47 yielding H follow the mark, three within 5 ms, 41 within 10 and 42 within 20. Of the 44 beyond 5 ms, 42 agree within two samples with the **strongest remaining peak**, also yielding H on unchanged audio after excluding the central ±5 ms from selection. Here the lead must win against all competitors before H is checked. Long and 20 ms zero edits leave 6 and 5 H substitutions. These are counts of views. The table counts calls.

All comparisons use the same material for scoring and threshold selection. These optima constrain this family on these samples. There is no estimate of the population false-positive rate.
