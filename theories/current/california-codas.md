# T-1507 · Are there sperm whale codas on NOAA's drifting buoys off California?

**Not shown: no encounter reached the four accepted codas that the plan asked for.** In 33 hours of recording from 39 encounters, nine clips passed the finder and the eye, at most two in one encounter. They are leads, listed below. This does not mean the whales were silent: the finder and the reviewer together keep about 31% of codas planted in the same files.

**The answer depends on who looks.** A second blind reader accepted 19 clips, and by those marks two encounters would qualify. The plan fixed the first reader's marks as the decision, so the reading stays "not shown". It is a weak one.

2026-12-22 · open · @yesetsissenov · [#1507](https://github.com/DenisSergeevitch/whales2human/pull/1507) · [Plan](../../experiments/california-codas-plan.md) public before any held-out recording was opened, with a [later note](../../experiments/california-codas-plan-note.md) · [Score](../../experiments/california-codas-held-out.txt) · [Checks](../../experiments/california-codas-held-out-leads.txt) · [Replay](../../experiments/README.md#codas-off-california)

## What was searched

PASCAL 2016 ([S285P](../../SOURCES.md#s285p-pascal-recordings)) and CCES 2018 ([S279A](../../SOURCES.md#s279a-california-current-audio)) recorded with drifting buoys, each with two hydrophones one above the other. We took files where NOAA's published detections ([S285A](../../SOURCES.md#s285a-adrift-markers)) have sperm whale clicks. Detections less than 24 h and 200 km apart are one encounter. 27 encounters served for development and 39 were held out (997 two-minute files).

**Corrected on 2026-12-22 after review: 39 held-out encounters, not 40.** Those numbered 62 and 63 are one by this rule. Our program had compared the mean positions of whole series and missed it. No development encounter is joined to a held-out one, and 62 had no proposed runs, so the result is the same. The numbers in the files stay as they were. [Details](../../experiments/california-codas-plan-note.md#39-held-out-encounters-not-40).

A program proposed runs of 4 to 12 similar clicks at one elevation whose rhythm fits published Pacific codas ([S02](../../SOURCES.md#s02-pacific-codas)). It proposed 245 in 13 encounters. They were shuffled with 70 planted codas and 70 runs whose rhythm did not fit, and marked before the key was opened.

| Marked coda | First reader (decides) | Second reader | Both |
| --- | ---: | ---: | ---: |
| Planted codas | 60 of 70 | 64 of 70 | 59 of 70 |
| Runs with a wrong rhythm | 0 of 70 | 3 of 70 | 0 of 70 |
| Proposed codas | 9 of 245 | 19 of 245 | 7 of 245 |
| Most in one encounter (4 needed) | 2 | 7 | 2 |
| Encounters that qualify | none | 40 and 63 | none |

Both readings pass the plan's test of a usable review: at least 80% of planted codas and at most 5% of the wrong rhythms.

## The two readers

- The second reader is another run of the same AI model, not a person. It was added after the plan and saw only the sheets and the marking rule.
- Over all 385 clips the readers gave the same mark to 79% (kappa .58), but over the 245 proposed codas kappa is only .30. Planted codas are easy to agree on. Real candidates are not.
- The second reader is more generous. Its rate on wrong rhythms, 3 of 70, would by itself give about 1 mistake in encounter 40 and 3 in encounter 63, against 4 and 7 accepted.
- Of the clips that only the second reader accepted, 202 (encounter 40) and 46 (encounter 63) sit in longer trains, seen in the check below. Without them encounter 40 has three and no longer qualifies, and encounter 63 has six and still does. We looked at this after the score.

**Blinding was not perfect.**

- Before the marks were committed, the first reader enlarged ten doubtful clips and changed three marks: 113 from coda to no, 296 from coda to unsure, 385 from unsure to coda. With the old marks 11 clips are accepted, at most three in one encounter, and still none qualifies.
- The second reader noticed that clips 14 and 86 share a background, with one row added in 86, and that 113 and 358 look like one recording shifted. So 86 could be recognised as planted. The first reader changed 113 after noticing the likeness to 358; neither of those two is planted.
- Without these four clips the first reader accepts 60 of 69 planted, 0 of 70 wrong rhythms and 9 of 242 proposed: none qualifies. The second accepts 63 of 69, 3 of 70 and 19 of 242: 40 and 63 qualify.
- The key shows seven planted clips that share background with another clip. Leaving out all 14 clips changes neither result.

## The nine leads

Gaps are in ms. "Quiet" is the silence at the same elevation (within 0.15 ms) before and after the run, in units of the run's median gap. The elevation is a delay between the hydrophones, not a direction. Encounters 20 and 38 are from PASCAL, the others from CCES.

| Clip | Encounter | File, start | Gaps | Delay, ms | Quiet before, after |
| --- | --- | --- | --- | ---: | --- |
| 99 | 20 | `1677758505.160911121434`, 70.40 s | 142 160 200 182 | 4.29 | 9, 12 |
| 379 | 38 | `1544081436.160925134740`, 44.41 s | 74 78 76 76 73 72 | −0.45 | 12, 3 |
| 223 | 38 | `1544081436.160927080142`, 54.47 s | 172 63 59 62 64 63 | 5.43 | 13, 15 |
| 181 | 39 | `SM3-3_0_1_20180801_005200`, 88.54 s | 250 243 245 241 232 212 | −4.70 | 20, 7 |
| 328 | 40 | `SM3-3_0_1_20180809_223200`, 97.30 s | 179 176 165 | 3.31 | 21, 3 |
| 132 | 40 | `SM3-3_0_1_20180811_200000`, 63.42 s | 220 224 223 226 234 236 225 235 232 | −3.70 | 7, none in 10 s |
| 249 | 63 | `SM3-3_0_1_20181109_110800`, 41.96 s | 138 143 133 136 | −3.83 | 5, 11 |
| 68 | 63 | `SM3-3_0_1_20181112_183200`, 108.68 s | 216 197 225 | −1.20 | 19, 14 |
| 232 | 65 | `SM3-3_0_1_20181120_012000`, 70.06 s | 230 201 218 | −2.25 | 7, 11 |

The second reader also accepted all of them except 379 (unsure) and 223 (no).

**Ten seconds before and after.** None of the nine is plainly a piece of a longer train. Four are doubtful. In 328 the clicks at this elevation go on only three gaps after the run. In 379 short rows with a similar spacing pass at almost the same elevation in the seconds before. In 223 the steady 60 ms steps look like a dolphin burst. In 249 similar short rows come before and after, which could be a whale repeating a coda or broken trains. Clips 132 and 68 stand most clearly alone.

**Pulse structure.** This check settles nothing. The clicks peak between 1.6 and 9.4 kHz, which does not point to small dolphins. A second pulse 2 to 9 ms after the first has 0.23 to 0.82 of its height. We have no reference for how other species or surface sound would score here, so it neither confirms nor rejects a sperm whale.

**Callers.** No two accepted runs overlap, so nothing is said about their number. Most gaps are nearly even. That is partly the finder's taste, and fast regular clicking can look the same. No clan is named: a [check on published codas](../../experiments/california-codas-plan.md#question) showed that this method names a wrong one too often.

## How much could be missed

The finder kept 36% of 3,146 planted codas, from 24% of faint ones (9–12 dB over the noise) to 42% of loud ones. The first reader then kept 86%. To reach four accepted codas in 80% of cases, an encounter needs this many whole, audible ones in the chosen files:

| Encounter | Files | Finder keeps | Codas needed |
| --- | ---: | ---: | ---: |
| 38 | 160 | 43% | 14 |
| 39 | 140 | 34% | 18 |
| 40 | 160 | 33% | 19 |
| 62 and 63 (one) | 181 | 21% | 29 |

**In seven encounters the miss rate is unknown.** Numbers 1, 2, 23, 33, 45, 59 and 66, with 20 files together, had no planted codas. Finding nothing there says even less. Neither reader accepted a clip in them.

Planted codas repeat one waveform exactly, so real ones are probably harder to find. Files were chosen for clicks, so whales that socialise without them may be missed. Rhythms unlike the published Pacific ones, three-click codas and gaps over 0.45 s were not searched.

## What would settle it

A person who knows codas should listen to the nine leads, and to encounter 63 (CCES drift 17, 7–16 November 2018) first. A new test there needs other files of the same drift and a rule for even runs, fixed in advance. No meaning, identity or reply is claimed.
