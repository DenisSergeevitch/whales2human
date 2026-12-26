# Adding delay movement changed 0 of 144 updated track assignments

[T-2877](https://github.com/DenisSergeevitch/whales2human/pull/2877) · @mussolene with OpenAI Codex · 25 December 2026 · exploratory, retired prediction

Two trains of underwater clicks seem to cross when viewed along one hydrophone baseline. Does a model that knows how the delays were changing do better at joining the pieces? **It changed zero decisions.** Of 1,209 axis comparisons, only 144 received a late update. Even among those, the two networks chose the same track every time. This does not contradict [T-2686](https://github.com/DenisSergeevitch/whales2human/pull/2686), which asks whether pulse spacing helps distinguish concurrent sources.

## Where the prediction failed

Each number counts disagreements with the ordering on the other delay axis. Rows overlap.

| Selection | Comparisons | Short memory | Static late curve | Learned late curve | Learned with movement |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 1,209 | 30 | 29 | 28 | 28 |
| Updated | 144 | 23 | 22 | 21 | 21 |
| Fitted crossings | 12 | 3 | 3 | 2 | 2 |
| Also reversed median order | 7 | 2 | 3 | 2 | 2 |

Nine of the 12 fitted comparisons and only four of the seven observed reversals received an update. The 1,065 comparisons without an update could not change. The 144 updated axes represent 141 distinct train pairs across 46 files. Of the full 1,209 comparisons, 566 come from 7 December. None of the seven observed reversals had two accepted continuations in one late window. On 14 December the static update overturned a correct short assignment. Both networks kept it. Both still disagreed on 26 November. On 16 December no later match could help. Omitting any of the 26 assignment dates still leaves zero switches. These are selected, overlapping windows, with no confirmed 3D crossings. Seven cases give little power to detect a benefit.

In a separate check on 1,249 candidate pair-bins across 29 dates, mean cosine similarity was 0.24435 for keeping the old curve, 0.38832 for the training target mean, 0.40760 without motion and 0.40687 with it. Motion won on 14 of 29 dates. Most of the gain over persistence was available from a common profile. Matching the average can hide differences between animals.

## What the rows mean

[Plan](../../experiments/motion-memory/plan.md), written after seeing these data. Rychen and colleagues, ETH Zurich, [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), 2023/24 bottom recordings, CC BY 4.0. This is a recount of our own estimates, with possible overlap with all Norwegian studies. Snapshot of 119 processed bottom files, excluding 32 buoy chunks without equivalent geometry. Of 2,297 candidate trains, 2,287 had unique delay matches. Among 2,085 within-minute pairs, axis and stability screens left 724 pairs. Array B before 12 December was excluded. Detection and selection used both axes. Guard-axis agreement is an internal check, never a verified identity.

Candidates had at least 14 s overlap, four clicks spanning 3 s on each side per train and a guard separation of 1.5 ms. A fitted crossing had to fall more than 6 s from both overlap edges, with fitted separation at least 0.4 ms on each side and reversed fitted order. Otherwise noncrossing controls used the overlap midpoint. The observed subset additionally reversed raw median order. Short memory combines robust linear delay extrapolation with cosine contrasts of the full internal lag curve across receivers. From four clicks per side, a risk model trained on other dates deferred high-risk links (upper training quintile), up to 24 s. We score forced decisions even for 174 unresolved cases. Only these cases were eligible for late revision.

For each of three late windows, match each post-gap branch to the highest cross-receiver cosine among segments with at least four clicks within 3 ms plus 0.10 ms per elapsed second of its median delay. Require positive similarity and preference over the competing branch. Sum each accepted branch's signed half-difference of cosines with the two earlier templates. Average over supported windows and add to the short margin. One branch alone can vote. Keep links fixed across models. A full two-branch requirement removed every observed reversal from late evaluation.

The earlier template is a normalized 109-bin log-power lag curve. The learned residual uses a 32-unit SiLU layer, receiver, array, axis, horizon and optionally median delay, slope, residual spread and span. Normalize after adding the residual. AdamW, step 0.006, 45 full-batch passes, seed 218, cosine loss, leave one recording date out. This tests that entire feature block, including span. It cannot isolate head movement. Multipath, clock error, single-source splits and repeated individuals remain possible.

## Recount

[Refit from numeric curves](../../experiments/motion-memory/README.md#refit-without-downloading-whalesonic) with 4,636 training views and 401 late links for 144 updated axes. This check keeps the short decisions and segment choices fixed.

See [reproduction instructions and row keys](../../experiments/motion-memory/README.md). Run `python3 -I experiments/motion-memory/check.py` from the repository root. The [file list](../../experiments/motion-memory/files.csv), [signed margins](../../experiments/motion-memory/margins.csv), [curve links](../../experiments/motion-memory/curves.csv), [crossing clicks](../../experiments/motion-memory/crossings.csv) and [late windows](../../experiments/motion-memory/windows.csv) connect the counts to the recordings. A new run from the saved acoustic features reproduced every published score at the reported precision. We repeated extraction on nine raw files, none containing a fitted crossing. The next test needs tracks built on disjoint receivers and verified through the gap on new encounters.
