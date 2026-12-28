# T-3020 · Does the tag wearer start when the next click is overdue?

**Inconclusive.** Eight marked wearer starts ended 249 risk intervals. All eight came before the first comparison window. The first quarter period after the deadline contained **0 starts in 5.387 tag-seconds**, compared with **0 in 5.713** just before and **0 in 5.325** just after. The support rules required at least 30 marked starts and five screened starts followed by a later click of the same caller across three encounters. These records supply zero such starts after the deadline.

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3020](https://github.com/DenisSergeevitch/whales2human/pull/3020) · [registered plan](https://github.com/SeiOkami/whales2human/blob/68b0b01d9eef9f6a08ba7b7c8decb07273d8e05f/experiments/recheck-overdue-entry/plan.md) · [T02 parent](shared-rhythm.md)

## What the receiver tag shows

Two regular intervals in the nonfocal coda set a deadline of 1.25 periods after the current mark. At that deadline the tag wearer's start is forecast over a quarter period. Follow every eligible interval from the same anchor and stop when the wearer starts, the other voice adds a click, a third row adds a click or the horizon ends. A later mark from the first row can confirm continuation on this receiver clock. The forecast does not use that later mark. [#519](https://github.com/DenisSergeevitch/whales2human/pull/519) tested B's timing when B was already clicking. [#1915](https://github.com/DenisSergeevitch/whales2human/pull/1915) audited W01 warnings in completed gaps. [#2825](https://github.com/DenisSergeevitch/whales2human/pull/2825) starts its forecast at the last click.

| Group | A rows | Opportunities | B starts | Earlier s | Overdue s | Later s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 55 | 10 | 0 | 0.016 | 0.000 | 0.000 |
| 2014-04-24 | 22 | 10 | 0 | 0.465 | 0.465 | 0.465 |
| 2014-04-29 | 40 | 1 | 0 | 0.039 | 0.039 | 0.039 |
| 2015-03-02 | 863 | 144 | 5 | 2.521 | 2.257 | 2.195 |
| 2015-03-19 | 112 | 34 | 3 | 1.289 | 1.276 | 1.276 |
| 2015-03-26 | 228 | 38 | 0 | 1.278 | 1.260 | 1.260 |
| 2015-03-31 to 04-01 | 255 | 12 | 0 | 0.105 | 0.089 | 0.089 |
| **Total** | **1,575** | **249** | **8** | **5.713** | **5.387** | **5.325** |

Of the 1,575 starts of apparent other voices, 320 lacked a regular prefix, 915 lacked eligible wearer history, 53 had a competing mark at the prefix, 24 lacked a later local listing, nine were outside attachment bounds and five failed the depth gate. The 249 retained opportunities stopped on 109 A clicks, 118 horizons, 14 other marks and eight B starts. In 127, the A row contained no later mark at all. The eight starts occurred 0.23–0.89 periods after the anchor. Two A rows continued within the horizon after one of these starts. One passed the local mark-collision and competing-credit checks at both margins, with A's next marked arrival 13.63 ms after B's start. B had already started 195.20 ms before its predicted deadline. It shows that an annotated overlap can precede the deadline. The second prospective ordering candidate failed the screen requiring a second B mark in the horizon. All exceptions are retained in the private replay output.

The held-out model's descriptive losses per start were **2.71599** for the baseline, **2.71281** for the overdue flag, **2.70120** for the earlier flag and **2.71583** for the later flag. These are averages over the two groups with starts. With zero starts in all three windows, flag effects in this model can arise when rates are adjusted downward on observed exposure. There is no replication across groups. Leaving out 2 March leaves only one group with any event, so a held-group fit after this omission cannot be estimated. The equal-group gain against baseline over the five estimable deletions ranges from **0.00310 to 0.00347 nat per start**. The registered support and timing discrimination are both lacking.

| Comparison | Baseline minus overdue, nat per start |
| --- | ---: |
| Held out 2015-03-02 | 0.00389 |
| Held out 2015-03-19 | 0.00248 |
| Delete 2014-04-16, average both held groups | 0.00347 |
| Delete 2014-04-24, average both held groups | 0.00310 |
| Delete 2014-04-29, average both held groups | 0.00317 |
| Delete 2015-03-26, average both held groups | 0.00324 |
| Delete 2015-03-31, average both held groups | 0.00326 |

**Review correction, 2026-12-25.** The previous range used 0.00255 from one held group after a deletion. The corrected range averages both evaluable held groups for each deletion. The registered plan and verdict stay as written. [Independent reviewer recount](https://github.com/DenisSergeevitch/whales2human/pull/3020#pullrequestreview-6509350472)

## Inputs and replay

[S19A](../../SOURCES.md#s19a-retagged-deployment) is from Assayag, Gero, Paradise and Diamant and reuses Dominica Sperm Whale Project recordings. The seven groups and the release overlap are specified in the [plan](../../experiments/recheck-overdue-entry/plan.md). Use [S06](../../SOURCES.md#s06-depth-and-posture) pressure from Jacobs and colleagues, v2, CC BY 4.0, and published attachment bounds. Retag table terms remain unresolved. The raw table, track pointers and pressure remain private. The group breakdown concerns annotation times on B's own recorder. A tag pressure record and another coda listing do not document silence. The analysis cannot establish source emissions, hearing, or coverage while a click is masked. A common schedule and changing propagation or detectability could influence the mark sequence.

Run with NumPy and SciPy, using a local folder with `retag.csv` and the seven [pinned MAT files](../../experiments/recheck-overdue-entry/pins.json). The optional case file contains source pointers and belongs outside the worktree.

```sh
python -I experiments/recheck-overdue-entry/score.py --data "$DATA" --cases ../private/overdue-cases.json > ../private/overdue-score.txt
python -I experiments/recheck-overdue-entry/check_losses.py --data "$DATA" --score-output ../private/overdue-score.txt
python -I experiments/recheck-overdue-entry/check.py --data "$DATA" --cases ../private/overdue-cases.json
python -I experiments/recheck-overdue-entry/test_score.py
```

The loss check uses the registered feature matrix and independently fits the baseline and overdue models by Newton iteration. It agrees with the scorer on each group gain within 10⁻⁷ nat per start. The exact-fraction recount independently rebuilds every stop, witness and at-risk duration. The synthetic check moves future marks, exercises a start exactly at a deadline and tests order margins and simultaneous stops. A deciding test needs continuous synchronized sound on independently identified animals, documented detection of quiet clicks near wearer starts, and enough starts in positively bracketed gaps for both clock windows.
