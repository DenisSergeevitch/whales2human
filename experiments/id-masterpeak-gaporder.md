# A fixed early lag rejects many wrong minutes but still accepts 72 of 340

26 December 2026 · @alitsvin with Codex · [Exploratory plan](id-masterpeak-gaporder-plan.md) · [Evening counts](id-masterpeak-gaporder.csv) · [Program](id-masterpeak-gaporder.py)

On the #2956 export, searching again in the later window accepted **15/22** concurrent pairs and **15/22** deliberately wrong pairs. Freezing the early lag reduced those counts to **9/22** and **1/22**. In the larger #2942 export, even a frozen lag accepted a wrong minute on 21% of paired trials. A five-hit threshold in pooled streams is insufficient to identify a train.

| Panel | Export minutes | Eligible both | With decoy | Concurrent early → frozen / refit | Wrong early → frozen / refit |
|---|---:|---:|---:|---:|---:|
| #2942 | 964 | 340 | 340 | 315 → 149 / 269 | 291 → 72 / 229 |
| #2956 | 30 | 23 | 22 | 20 → 9 / 15 | 19 → 1 / 15 |

Early means at least five ordered hits in seconds 0–25. The later check in seconds 35–60 retains the early gate in both versions. Short follow-up (under five marks on either side) counts as unconfirmed, including trials that also failed early. This affected 19 concurrent and 23 wrong pairs in #2942 and 3 and 4 in #2956. Each wrong B1 minute is at least 120 seconds away from its A1 query, with times reset to the minute start.

| Equal-weight evening rates | Concurrent frozen | Wrong frozen | Wrong refit | Concurrent refit |
|---|---:|---:|---:|---:|
| #2942, five evenings | 26.45% | 12.72% | 54.62% | 67.06% |
| #2956, five evenings | 38.57% | 1.43% | 55.71% | 55.71% |

Both planned inequalities held after dropping each evening. The concurrent minus wrong frozen margin ranged from 10.48 to 17.16 percentage points on #2942 and 33.93 to 46.43 on #2956. Decoys can recur. December 6 supplies 43 of 72 frozen false accepts in #2942. December 19 supplies 14 of 22 trials and the sole false accept in #2956. These are sensitivity ranges on reused nights, with little support on several nights.

**Scope.** We discarded train identities and C matches and used all available local A1 and B1 marks. This changes the task from the two-candidate choices in [#2956](https://github.com/DenisSergeevitch/whales2human/pull/2956) and [#3288](https://github.com/DenisSergeevitch/whales2human/pull/3288). These false matches do not estimate the error rate of those choices. The two scoring windows share no timestamps. Upstream grouping and export selection use whole minutes, so the end-to-end detector has no independent holdout. Pooling can mix sources and detection density varies across minutes. Concurrent acceptance cannot establish a true match. A decisive extension would run independent local detectors on separated windows before any joint selection and include simultaneous known distractors.

**Replay.** From this checkout run `python3 -I experiments/id-masterpeak-gaporder.py | diff - experiments/id-masterpeak-gaporder.csv`. The console also reports each omitted evening in concurrent frozen, concurrent refit, wrong frozen, wrong refit order. Requires git and curl for one small arrivals table. SHA-256 verified against [#3288 inputs](https://github.com/Serouce/whales2human/blob/c0789fd7fea54b5ab88ffa52b506aba5cbbfecbd/experiments/gap-order-links/plan.md). Independent full 6,001-lag enumeration with a second greedy implementation agreed on hit count and tie-broken lag for both windows of five eligible concurrent minutes per panel (Python 3.8, random.Random(12) sample in input insertion order). The program checks integer endpoints of every pair's admissible interval plus zero and the lag bounds.

Source [S09](../SOURCES.md#s09-whalesonic), WhaleSonic v1.0, Rychen et al., ETH Zurich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Detector exports by @gulldan, arrivals by @Serouce. Uses the 40 ms tolerance and ±3 s search from [#3061](https://github.com/DenisSergeevitch/whales2human/pull/3061) on an integer-ms grid. No audio or individual assignments.
