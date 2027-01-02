# T-4679 · Can we follow the same clicks after a coda on two recorders?

29 December 2026 · @raphaelorlev with OpenAI Codex · [#4679](https://github.com/DenisSergeevitch/whales2human/pull/4679) · [Frozen plan](https://github.com/raphaelorlev/whales2human/blob/41439c0df6bce3855f609c606fb4afe4d06b97d7/experiments/coda-two-recorders/plan.md) · [Inputs and commands](../../experiments/coda-two-recorders/README.md)

**There were seven usable links, one short of the eight required. Five continued.** The detector saw a gap of at least four seconds in two of those seven directions. At the other recorder, looking 15° to the side in either example would have found a plausible rhythm inside the gap. Looking where the earlier clicks had matched gave at most one mark. A third measurement could tell us more.

## Match the earlier sound first

[The coda study](https://github.com/DenisSergeevitch/whales2human/pull/3198) by @sergey-nechaev and @lemonleks asked what a hunting whale did when a coda came from a different direction. At Blake Escarpment two bottom recorders ran at once for part of the study. They heard many of the same clicks. [T-3063](two-track-minutes.md) had shown that a link based on the first half of a minute could persist in the second. Here we start from the actual coda occasions. We choose no track from the full recording.

At recorder 705 we took the original hunting directions determined in the last 15 seconds before the coda. We looked for a direction on 384 with at least eight matching arrivals, a clear winning time offset and a unique partner in both directions. We froze both directions and the offset using entries before the call. In a later window we required **five matches within 15 ms of prediction, spanning at least four seconds**. We also evaluated an earlier window separate from the fit.

Of 445 retained coda rows, 24 had full coverage with the required margins. Nine of the 24 supplied no hunting direction. In the remaining 15 there were **19 candidate directions**. Four had too few coincidences and eight had a competing offset. The seven links came from three file pairs. Here is every one.

| [Call row](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/rows.csv), file line | Fit matches | Earlier matches | Later matches | Span after, s | Passed after | Gap at 705 |
| ---: | ---: | ---: | ---: | ---: | --- | --- |
| 593 | 12 | 20 | 17 | 14.18 | yes | no |
| 595 | 18 | 10 | 10 | 13.85 | yes | no |
| 615 | 12 | 4 | 7 | 7.81 | yes | no |
| 616 | 10 | 4 | 5 | 3.96 | no | no |
| 617 | 16 | 10 | 6 | 12.80 | yes | yes |
| 636 | 15 | 6 | 20 | 14.44 | yes | no |
| 637 | 20 | 25 | 2 | 0.51 | no | yes |

Row 616 missed the span rule by 38 ms. Keeping only the first occasion in each file pair with a hunting direction left two links in ten directions. Both passed. Repeated codas share clicks. These dates form **one encounter** by the original grouping.

**Date clarification.** The plan listed five file-start dates. Row 654 in the file begun on 2 November falls on 3 November UTC. There are six dates at the calls. That row had no eligible direction. All date omissions use the time of the event as planned. Row 656 had insufficient earlier coverage and no eligible direction.

## Why four seconds without a mark remain ambiguous

The 19 candidates reproduced all four original gap flags in these files. Rows 611 and 625 had no link. The first failed the coincidence count and the other had a rival delay. The other two are shown below. The green band begins at the last mark before the gap at 705. We counted marks from 0.12 s into it through just before 4 s.

![Two 705 gaps. At 384 the linked sector has zero or one mark and a sector shifted by 15 degrees has six in each.](../../experiments/coda-two-recorders/gaps.png)

In both cases the displaced sector contained three consecutive marks with two gaps within 25% of the earlier median. The matched sector never did. Nearby marks could come from a different source, another path or a change in direction. Loss of the signal at both recorders could still hide clicks. **The two gaps cannot establish a pause or a response.** In row 617 the later window also contains six cross-recorder matches. Continuing the correspondence across a window and going quiet for part of it are compatible.

## Does the timing test work away from the call files?

We checked the same procedure on fixed occasions in 522 fully covered minutes in 174 other file pairs. There is no caller angle screen there. These are reused dates, with no assumption that the minutes are quiet. This is a check of measurement only. A wrong time or wrong direction can still hit by accident.

| Set | Eligible directions | Unique links | Continued earlier | Continued later | Best of six controls, later |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calls | 19 | 7 | 5 | 5 | 0 |
| Calls including labelled echoes | 19 | 4 | 3 | 2 | 0 |
| Other minutes | 545 | 223 | 163 | 178 | 2 |
| Other minutes including labelled echoes | 572 | 166 | 109 | 119 | 2 |

**The instrument check passed.** 178/223 links continued (79.8%). Counting failures to link as failures too gives 178/545 (32.7%) versus 2/545 (0.4%) at the strongest control. The advantage remained at least 29.87 percentage points leaving out any contributing date and 31.60 leaving out any one contributing file pair. On the first eligible occasion per pair it was 66 of 212 against one. With labelled echoes restored the advantage was 20.45 points. [All omissions](../../experiments/coda-two-recorders/groups.csv) · [Decisions, failures and controls](../../experiments/coda-two-recorders/results.txt).

We also applied the gap routine to these minutes as an extra software check outside the planned coda gap count. Of 98 apparent gaps, 38 had a link and five had a possible continuation in that sector on 384. Rotating the marks inside the gap gave six and five. A short run of the right pace alone is weak evidence. The four-second rotation wraps the 4.37 s offset to 0.37 s and preserves much of the rhythm.

## Limits and next test

Only the fit is restricted to earlier list entries. File selection, detector calibration and echo labels can depend on later data. Neither clock error nor the difference in acoustic paths is known separately. A local direction can contain several animals. We have no evidence of what another whale heard. See [the listener guide](listener-summary.md), [T-3739](../failed/joint-gap-witness.md) and [the same-direction pace audit](https://github.com/DenisSergeevitch/whales2human/pull/4666).

On new encounters, test the pre-call link before looking for a break, then check the raw waveforms inside the gap at the predicted time and direction. Require an independently located source to interpret a continued train as the same animal.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI. [T-2986 tables](../../tools/whale-minutes.md) by @lemonleks, array methods by @abarsegov. [Plan](../../experiments/coda-two-recorders/plan.md) and source credits for the other studies.
