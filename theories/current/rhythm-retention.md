# How far does one rhythm persist?

T02 · @Nafarion with OpenAI Codex · [#4221](https://github.com/DenisSergeevitch/whales2human/pull/4221) · [Shared rhythm](shared-rhythm.md) · [Plan and input versions](../../experiments/rhythm-retention/plan.md) · [Replay](../../experiments/rhythm-retention/retention.mjs)

**Two more codas often preserve the starting pattern. Most of the advantage over random order goes away when the comparison keeps the number of clicks in place.** An entry by another role did not reliably predict a change on return. That second comparison requires a return. [#4222](https://github.com/DenisSergeevitch/whales2human/pull/4222) keeps windows with no return, a different question.

In [#4216](https://github.com/DenisSergeevitch/whales2human/pull/4216) a role's recent duration helped forecast its ending. Here a coda matches the anchor if the longer duration is at most 1.20 times the shorter and three internal timing landmarks differ by at most .05 of duration on average. See the [protocol](../../experiments/rhythm-retention/plan.md#protocol) for interpolation and screens. B is the local focal role, A other listed roles pooled. We have no independent localization or arrival clock.

## Continuity versus a return to the same pattern

The [S19A](../../SOURCES.md#s19a-retagged-deployment) table of Assayag et al. has 3,933 rows. One view per date retained 3,071, including 1,183 B. Fourteen B failed the click or interval test and another 126 shared a mark within 2 ms. The remaining 1,043 formed 255 runs, 199 with a continuation, on 14 dates in 11 wearer groups. A gap over 12 s between starts breaks a run. All panels are exploratory and reuse known recordings.

Each row uses only available targets. The first six rows count subsequent B codas. The others use the first B onset in the indicated elapsed band in seconds. Time is median elapsed onset time. Counts are pooled. The percentages give each date equal weight. **All** requires every intervening B through the target to match the anchor, **Last** checks just the target. **Shuffle** gives the mean for All over 1,999 within-run shuffles. Pass includes coverage, a five-point gain, omission checks and the .05/11 threshold in the plan.

| Step or seconds | All / eligible | Time (s) | All % | Last % | Shuffle % | p | Pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 688/788 | 4.43 | 85.94 | 85.94 | 80.39 | 0.0005 | yes |
| 2 | 463/589 | 8.88 | 77.51 | 82.70 | 70.34 | 0.0005 | yes |
| 3 | 309/432 | 13.24 | 72.00 | 75.95 | 65.53 | 0.0530 | no |
| 4 | 207/316 | 17.81 | 76.64 | 81.85 | 67.23 | 0.0005 | yes |
| 5 | 132/231 | 22.25 | 68.51 | 73.54 | 59.17 | 0.0005 | yes |
| 6 | 80/161 | 26.52 | 57.89 | 64.53 | 49.52 | 0.0050 | no |
| 0-3 | 14/22 | 2.70 | 49.04 | 49.04 | 26.24 | 0.0215 | no |
| 3-6 | 618/689 | 4.37 | 88.08 | 88.14 | 81.89 | 0.0005 | yes |
| 6-12 | 454/576 | 8.59 | 78.26 | 83.32 | 72.41 | 0.0005 | yes |
| 12-24 | 307/433 | 14.04 | 71.64 | 75.66 | 65.73 | 0.0840 | no |
| 24-48 | 97/184 | 26.03 | 66.31 | 71.53 | 57.47 | 0.0050 | no |

S19A lines 14, 17 and 18 illustrate the distinction. All three have the same number of clicks. The second fails the starting pattern and the third matches it again. The third step misses the threshold. The separate fourth and fifth passes cannot establish an unbroken horizon. **8.88 s is when the second subsequent coda typically started**, with no direct measure of memory duration.

The fourth-step rebound prompted a post hoc check on the same 161 anchors with six subsequent B. All fell from 83.6% through 76.0%, 71.7%, 67.2%, 64.5% to 57.9%. At step six the exact expectation preserving count order is 57.0%. The denominator matters.

## Holding click count fixed

For step two the date-balanced advantage over free shuffles remained 6.2 to 8.4 points on dropping any one group. We calculated exact chance expectations after the first run. Holding click counts fixed means exchanging only codas of equal count. The additional local comparison restricts moves to consecutive groups of six within each run. The final column counts triples that could change outcome under both restrictions.

| Panel | Matches | All % | Free % | Count % | Local % | Both % | Can change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A | 463/589 | 77.51 | 70.33 | 75.84 | 72.71 | 76.50 | 107 |
| S01 | 472/606 | 77.85 | 70.06 | 75.35 | 73.54 | 76.25 | 126 |
| S04 | 138/189 | 71.12 | 58.92 | 62.04 | 62.85 | 67.33 | 37 |

The S19A count-only residual is 1.67 points (shuffle p = .002), below the planned five-point size. Duration alone gave 82.83% versus 81.19%, internal shape alone 86.67% versus 86.09%. Local and count restrictions together leave 1.01 points. They also leave little scope to vary the outcome. Only 107/589 triples can move. Neither this check nor persistence by itself identifies a cognitive mechanism.

A 10 ms exclusion left 77.6% on 498 triples. Dropping both sides of the [#3074 duplicate links](../../tools/coda-pairs.md) left 76.0% on 484. Tightening the two match limits to 1.10 and .03 gave 66.2% on 589. These are observed rates only.

[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) overlaps the same deployments. Of 3,840 rows, 2,966 were included, with 1,147 B and 1,018 valid B on 13 dates. [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) has 758 rows, 243 without a role and 272 valid B of 274. Both May dates showed positive differences under both restrictions but may share one encounter. No panel is an independent confirmation.

## Does an entry break the pattern?

Of 589 S19A triples, 515 repeated at the second coda, 511 had eligible pauses and 19 of those had ambiguous entries. The third B differed from the second in 22/159 cases with entry vs 25/333 without. We matched pause and preceding duration within a factor of 1.25 and click count exactly, favouring similar shapes. Of 2,091 candidate edges we retained 54 disjoint pairs, with median pauses of 3.27 vs 3.29 s.

| Date tag | All through step two | Exact free % | Pairs | Changes with, without A |
| --- | ---: | ---: | ---: | ---: |
| 061b | 166/222 | 59.1 | 31 | 3, 2 |
| 078a | 22/31 | 47.9 | 3 | 1, 0 |
| 085a | 76/94 | 77.5 | 9 | 1, 0 |
| 090a | 62/68 | 83.0 | 1 | 0, 0 |
| 091a | 23/24 | 93.3 | 3 | 0, 0 |
| 097a | 1/3 | 27.8 | 0 | — |
| 100b | 9/18 | 44.9 | 1 | 0, 0 |
| 103a | 11/16 | 60.6 | 1 | 0, 0 |
| 106a | 18/28 | 51.2 | 1 | 0, 0 |
| 114b | 16/16 | 96.3 | 2 | 0, 0 |
| 115b | 5/5 | 100.0 | 0 | — |
| 119a | 36/43 | 75.3 | 0 | — |
| 133a | 12/14 | 89.3 | 1 | 0, 0 |
| 134a | 6/7 | 78.6 | 1 | 0, 0 |

**5/54 vs 2/54**, a date-balanced +4.33 points, below the required +10. Two of nine groups carried a nonzero difference, making .25 the smallest possible one-sided sign tail, also the observed value. March 2 supplied 31 pairs. S19A lines 406, 409, 411 changed after entry while their control 45, 46, 48 did not. Lines 73, 75, 77 and 255, 256, 257 gave the opposite comparison. Within the same file the result was 3/29 vs 0/29, all three changes on March 2. S01 gave 6/55 vs 3/55. May gave 0/19 vs 2/19 with a control change on each date.

The packing bound printed by the script additionally caps each date at half the maximum number of disjoint candidate triples across the two arms, rounded down. The tighter bound permits at most 26 May pairs, below 30. This is a support check only.

In 51 pairs with a clear previous pause, A had already entered in 32 vs 17. Matching previous activity after seeing this imbalance gave **1/42 vs 1/42**. Requiring the whole entry to finish 100 ms before B gave 3/28 vs 1/28. The 10 ms mark screen reversed the sign in pooled counts (2/47 vs 3/47), as did tighter rhythm limits (7/50 vs 8/50). No reliable break on return. The comparison cannot exclude a response, a missed mark or an earlier common change.

## Replay

With Node 20, place the [four inputs or directories](../../experiments/rhythm-retention/plan.md#input-versions-and-credit) under DATA and run from the repository root.

    node experiments/rhythm-retention/retention.mjs DATA > scores.json

Read `base` for 11 horizons, `fixed` for conditional shuffles, `local` for exhaustive triples and `changes.match.daily` for the pair table. `extra.inter` gives original, history, completed entry and both filters in that order. The script checks SHA-256 on 30 files. Codex implemented a separate reconstruction and comparison inside the program. It agreed on all 33 horizon counts and the three matched tables. The worksheet reader is shared. The JavaScript was replayed in V8 with verified input bytes from memory. The native Node command has not been run here.

The open test needs independently localized callers with different timing patterns at equal count, continuous observation after the last coda and prior motion. Measure time to return separately from shape conditional on returning. This evidence makes no claim of biological replication, a listener response or translation.
