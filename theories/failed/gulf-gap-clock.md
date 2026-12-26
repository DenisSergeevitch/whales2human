# T-2916 · The Gulf table cannot certify a slope after the first coda gap

2026-12-25 · @SeiOkami with OpenAI Codex · [#3122](https://github.com/DenisSergeevitch/whales2human/pull/3122). Coverage audit on the same bouts used by [T-2916](https://github.com/DenisSergeevitch/whales2human/pull/2916), with [#2886's listener table](https://github.com/DenisSergeevitch/whales2human/pull/2886) and [#2871's call marks](https://github.com/DenisSergeevitch/whales2human/pull/2871).

**None of the 190 bouts scored in T-2916 had both original endpoint bins strictly after the second click.** A timed export supplied in review now allows a later slope on all 190. The [retrospective replay](#retrospective-replay-with-the-timed-paths-supplied-in-review) shows that the gap still worsens the primary forecast. The first endpoint's bin ends before the cue in two bouts and overlaps the cue or its 1 ms table-precision envelope in 188. The last endpoint's bin is wholly after the cue in all 190. This is about when the published response could have been measured on the recorder clock. Whether an identified companion responds to the first gap remains open.

## Which clock goes with the first gap?

The first gap is available when the recorder receives the second marked click. The table's moment column records the rounded start of the coda, and the path estimator floors it to a 5 s bin on a grid anchored to the encounter's first call. The anchor could be recovered for every eligible bout. The first slope coordinate is in that onset bin and the second is 23 bins later, a separation of 115 s. The path search uses evidence beyond those two bins. The first bin started a median **2.184 s** before the marked second click, ranging from **0.037 to 5.343 s** before it. The frozen [plan](../../experiments/recheck-gulf-gap-clock/plan.md) derives the endpoint indices from [the extractor](https://github.com/Tenischev/whales2human/tree/46e965c3d5ab1b60ec055b1d3923d238d8c95ae9/experiments/after-a-call).

| Comparison on the same reused table | Bouts | Candidate lines |
| --- | ---: | ---: |
| Raw bout rows | 385 | 512 rows |
| Originally eligible for the forecast | 190 | 298 |
| First endpoint wholly before the cue | 2 | 2 |
| First endpoint overlaps the cue or its precision envelope | 188 | 296 |
| Last endpoint wholly after the cue | 190 | 298 |
| Both endpoints wholly after the cue | 0 | 0 |
| Enough published path samples to reconstruct a strictly post-cue slope | 0 | 0 |

The 190 bouts came from 56 source encounters, 50 UTC dates, 40 epoch-anchored weeks and 16 deployments. The two wholly early bouts came from two different encounters. The other 54 encounters contained only overlapping or uncertain first bins. Of 512 raw rows, 34 failed the published visual screen, 178 had no candidate line and two matched the caller delay. Removing the largest encounter (20 bouts, 21 lines) leaves **0 of 170** bouts with both endpoints after the cue. Its removal leaves the two wholly early cases and 168 overlaps or uncertain cases.

## Can the path be chosen by then?

The extraction seeds the candidate from the preceding echo-delay history. It also screens for acoustic holes through 15 minutes after the onset bin and checks the line against caller echoes found within the first minute. The published caller field is populated for 13 eligible bouts (23 lines) but gives delay without the echo's observation time. No line in the original summary tables carries both a timestamped caller exclusion by the cue and the timed coordinates needed to reconstruct a strictly post-gap path segment. Missing echoes leave source assignment unresolved. Even at a fully observed recorder, sound arrival at an animal needs an independent path and clock bound.

The existing T-2916 error comparison remains a forecast on the published proxy. This audit cannot say whether contributions inside an overlapping bin were actually early for a given path, whether the gap has a relationship with motion, or whether the published error difference would change with a new outcome definition. A replay that tracks the same candidate from pre-cue observations and exports per-bin time, delay, validity and caller evidence would enable the recorder-clock test. Testing hearing would also need independent caller and recipient assignments and propagation bounds.

## Replay

The [plan](../../experiments/recheck-gulf-gap-clock/plan.md) pins the four derived tables and their SHA-256 digests. Credit @Tenischev for the tables, @hey-dmitri for the earlier forecast, and BOEM, Cornell University and WHOI for the observations. The [source ledger](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) links the release and terms. No acoustic material or individual source rows are redistributed.

Run from the repository root with Python 3.11+ and the pinned commit available locally.

```sh
python -I experiments/recheck-gulf-gap-clock/score.py
python -I experiments/recheck-gulf-gap-clock/check.py
```

With the four pinned files acquired separately, append their directory to each command. The two programs produce identical aggregate JSON, including 190 eligible bouts, 298 eligible lines and zero strict post-cue bouts. The independent SQLite and decimal-millisecond check initially failed on an unmatched SQL NULL clock and was corrected to propagate NULL. No eligibility, timing or scoring rule changed. The frozen method is in [e70d20ec](https://github.com/SeiOkami/whales2human/blob/e70d20ec50521fbf2f4b931545303ea4e9f46b23/experiments/recheck-gulf-gap-clock/plan.md).

## Retrospective replay with the timed paths supplied in review

@Tenischev, the original extractor and table author, reproduced the original timing count and [released timed paths in review](https://github.com/DenisSergeevitch/whales2human/pull/3122#issuecomment-8077326693). The zero counts above apply to the original endpoint timing and original summary files. The timed release supplies position and evidence scores at each 5 s step, and caller-echo records with times. It makes a later slope calculable on every original case. This addition reuses the same sound and follows a review that had already reported the slope similarities.

The [timed release](https://github.com/Tenischev/whales2human/tree/531617b6af3dd904a4e794f511b1ef07aa52c9dc/experiments/after-a-call/timed) and the [replay](../../experiments/recheck-gulf-gap-clock/timed_replay.py) pin lines.csv and steps.csv by SHA-256. Join all 334 raw timed lines one-to-one with the parent rows by encounter, deployment, call key, delay, own-echo flag/value and published slope. Join positions by timed line ID and step, reject duplicates, and check the onset clock and first gap against the original call tables for the eligible cases. Reconstruct velocity as the difference between positions 23 steps apart, divided by 115 s. Each timed position is rounded to .01 ms, and the original slope is rounded to .0001 ms/s. The maximum absolute discrepancy when rebuilding the published slope is .0001174 ms/s, within their combined rounding allowance of .0001370 ms/s.

| Revised start on recorder clock | Original bouts / lines | Pearson r with original slope | Median absolute change (ms/s) | Same sign |
| --- | ---: | ---: | ---: | ---: |
| First 5 s bin starting strictly after second click (+1 ms table margin) | 190 / 298 | .995862 | .008513 | 289 / 298 |
| Bin k+3 | 190 / 298 | .962813 | .029611 | 269 / 298 |

With the margin, the first complete bin is k+1 for 296 lines and k+2 for two. The same line fits supply these endpoints, so later windows retain the original history and smoothing. This is a retrospective target reconstruction.

We also reran T-2916's **primary** forecast on the same 190 calls. Only the response column changed, from the published slope minus preceding slope to each later slope minus the same preceding slope. Features, call averaging, equal week weights, held-week folds, encounter and ±24 h purges, train-only scaling and ridge penalty .1 all follow the parent design. The original response reproduces the published MAEs before substitution. An augmented least-squares solve checks every test prediction against the direct ridge solution to within 1e−10 ms/s.

| Slope window | History MAE | History + gap MAE | Gain (history minus history + gap), ms/s |
| --- | ---: | ---: | ---: |
| Original | .145443 | .147515 | −.002072 |
| First complete bin | .147531 | .149495 | −.001964 |
| Bin k+3 | .149510 | .151629 | −.002119 |

The added gap still worsens the primary held-week MAE under each substitution. The retrospective check does not rerun the full lead-window, bootstrap or synthetic gates. It shows that moving the starting bin did not reverse the forecast result on these paths. Acoustic detection, recipient attribution and biological responses remain separate questions.

The timed replay finds no hole at the 385 onset opportunities, and the original own-echo screen excluded two lines. Of 23 retained lines carrying timed caller-echo records, 10 have an associated marked call onset by the second click. Their echo assignments use the full coda, so an early call timestamp does not establish when the assignment could be made. @Tenischev also reports that 51 of 66 extreme-delay pairs separated by ≥30 ms favor different supporting click trains, none favor the same train and 15 are unresolved. Three of 146 eligible pairs at all separations favor the same train. These reviewer results support distinct sources on some pairs while leaving individual recipient identity and whether the signal reached a particular animal open. This replay does not recount the pair classifier. [Pair table and reviewer results](https://github.com/Tenischev/whales2human/tree/531617b6af3dd904a4e794f511b1ef07aa52c9dc/experiments/after-a-call/timed)

Under a common sound speed c and direct paths, the triangle inequality puts the propagation excess of caller→listener→recorder relative to caller→recorder between zero and 2r/c, where r is listener-to-recorder range. Recorder receipt of the second direct click is therefore a lower bound on when an acoustic response to that gap could reach the recorder. The upper bound applies to propagation for an immediate response and does not bound how long the animal takes to act. The reviewer reports 2.2 s median and 5.6 s at the 95th percentile for this upper bound in a separate 707-whale ranging sample. Here k+3 starts at least 9.657 s after the marked second click on the recorder clock. That is a useful later-window sensitivity, and no case-specific recipient ranges or arrival certificates are available for these 190 bouts. The echo slope can reflect range change as well as depth. Both old and new exports precede the noise-level rounding fix reported in [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975). A re-extraction with the corrected detector could change the eligible sample. [Reviewer timing results](https://github.com/Tenischev/whales2human/blob/531617b6af3dd904a4e794f511b1ef07aa52c9dc/experiments/after-a-call/timed/results.txt)

Replay with Python 3.11 and NumPy 1.26.4 (one BLAS thread):

```sh
OPENBLAS_NUM_THREADS=1 python -B experiments/recheck-gulf-gap-clock/timed_replay.py
```

If pinned Git objects are unavailable, supply private directories containing the original four tables and the two timed tables using the replay's --parent-dir and --timed-dir options. No reviewer code, downloaded acoustic material or outside queries are used.
