# Does an opening pick who joins before the caller starts again?

**History still won, even giving the rhythm rule its best choice of a single winner in every shared turn.** Of 83 intervals with usable marks, 13 included both candidates. Only five of those changed the forecast. All five came from one recording section on 2 March 2015.

T02 · [#4337](https://github.com/DenisSergeevitch/whales2human/pull/4337) · 28 December 2026 · @ormeilu with OpenAI Codex · exploratory · [Plan](../../experiments/before-repeat/plan.md) at `71997ca66e` · [Shared rhythm](../current/shared-rhythm.md) · [Listener](../current/listener-summary.md)

## Why first place can mislead

In [#2102](../../experiments/who-next/README.md), the first two gaps of A's call favored the next voice 40 times in 87 changes of forecast. Recency got 57. But what if one voice usually enters first and both take part? In [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues), line 348 (header 1), A's first gap exceeded its second. The same was true of C, so the rule lowered B's share from 9/19 to 9/29. B started first at line 349. C followed just 31.8 ms later at 350. A returned at 351. Counting B alone hides C. Conversely at 357, the match picked C and C came first, but B followed too. And at 337 the rule favored C over its previous weight, B came next and A started again at 339 without a C mark.

Keep the [original forecast](../../experiments/who-next/plan.md) at A's third click. B and C are the two most recent other numbers. History uses their activity, order and past turns after A. When their gap orders differ, double the weight of the one matching A on which gap is longer, abstaining on equal gaps. Retain the unchanged forecasts too. Before A's next start within eight seconds of its onset, score B alone as 1, C alone as 0, both or neither as ½. This measures the difference in participation. Both and neither have the same score. Separate counts keep the two outcomes visible.

## Where the forecast failed

On 3,083 starts the [parent replay](../../experiments/who-next/README.md) reproduced 307 issues after 21 invalid openings, 587 competing starts, 51 tied histories, 1,967 short histories and 150 bad references. For the parent's 182 immediate B/C choices, equal-group squared error rose from 0.175442 to 0.185942. The new comparison pools 31 March with 1 April given [possible continuity](../current/paired-recipient-map.md). It uses the same issues but changes follow-up.

| A's order favors | Uncertain scope | No closing A | Tied | Early | Outsider | B only | C only | Both | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 28 | 8 | 0 | 1 | 4 | 7 | 1 | 1 | 8 |
| C | 47 | 6 | 0 | 0 | 2 | 9 | 4 | 4 | 3 |
| Unchanged | 101 | 21 | 0 | 3 | 3 | 14 | 7 | 8 | 17 |
| Total | 176 | 35 | 0 | 4 | 9 | 30 | 12 | 13 | 28 |

[Caller numbers can restart](../current/one-name.md). We set aside every issue from the four exact REC names with multiple conversations in [#2595's audit](../../experiments/one-name/counts.txt), even within short stretches. This affected 43, 127 and six issues in sw061b002, sw061b003 and sw061b004, respectively, and zero in sw100b003. The separately named sw061b002_14375 remained eligible. The published list derives from a subset of calls and cannot certify identity elsewhere.

| Group | Issued | Resolved | Changed | History loss | With order | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 14 | 7 | 2 | .03148 | .04121 | −.00973 |
| 2 Mar 2015 | 235 | 38 | 17 | .15991 | .14730 | +.01261 |
| 19 Mar | 20 | 9 | 1 | .11553 | .13713 | −.02160 |
| 26 Mar | 12 | 8 | 0 | .07657 | .07657 | .00000 |
| 31 Mar and 1 Apr | 14 | 11 | 9 | .14652 | .18838 | −.04186 |
| 10 Apr | 8 | 6 | 4 | .09938 | .14053 | −.04114 |
| 24 Apr 2016 | 4 | 4 | 4 | .18897 | .14452 | +.04445 |
| Equal group loss | 307 | 83 | 37 | .11691 | .12509 | −.00818 |

No issues on 24 or 29 April 2014, 7 April 2015 or 12–13 May 2016. The test exceeded the planned support floors but missed the +.005 saving. Reversing A's order gave .12504, rotating it within segment and ordered triple .12488, fixed recency .10589 and a half share .12650. Rotation keeps the roster but can lose drift. Dropping one group at a time gave savings from −.01696 to −.00257, including −.01165 without 2 March. The forecasts share calls. This range describes sensitivity, not sampling confidence.

## The 13 shared turns on 83 resolved intervals

B entered first in six shared intervals and C in seven. Crediting only the first in these 13 gave a saving of −.00759 on the same 83. For history share p and updated share u, changing B's credit y changes the saving by a linear rule, (p−u)(p+u−2y). So the most favorable assignment gives each shared turn entirely to the candidate whose weight increased. The opposite assignment gives the minimum.

Only lines 348, 357, 405, 406 and 408 in sw061b002_14375 contribute to that range. The independent enumeration of all 32 allocations gives **−.011284 to −.005081**. Overlapping intervals need not admit every assignment as a biological narrative. Even this generous upper limit falls below zero.

## The 224 unresolved outcomes across all 307 forecasts

Holding the 83 observed credits fixed, including half credit for each shared turn, and allowing each unresolved credit to vary from 0 to 1 gives **−.024570 to +.009729**. The averaging now covers all 307 forecasts with equal group weights. That range allows a gain above the planned +.005 threshold. It cannot tell us whether the rule would have won with complete coverage.

Reading every role number literally resolves 199 intervals and gives −.01073. Removing known faulty openings 52 and 129 changed no issue. Spacing issues over eight seconds apart left 29 resolved and 14 updates, below support, with saving −.01672.

In particular, [#3884](https://github.com/DenisSergeevitch/whales2human/pull/3884) could not verify three callers around line 365. The shared interval from 364 to 367 has no change of forecast. These are reused, single-recorder annotations. A closing mark cannot establish complete coverage between starts. Missing calls, competing clicks, ongoing codas, echoes, shared pace, movement and unmeasured travel times leave identity, hearing and intent open. The next test needs continuous recordings with all three sources independently located, arrival and movement measured before the forecast, and shared turns that change the forecast on several new dates.

## Replay

The plan was committed before scoring. The first score and independent enumeration were complete locally before the draft opened. After opening it, we checked the planned 224-outcome bounds a second way. Starting with half credit, each free outcome can move the saving by at most |p−u| times its weight. Adding these radii reproduced both limits. No scoring rule changed.

Use Python 3.11+ and the first CSV in [the pinned manifest](../../experiments/who-next/inputs.tsv). Set CSV to its local path. No dataset is bundled. The [plan](../../experiments/before-repeat/plan.md) lists all dates, screens, thresholds and sources. DSWP collected and annotated the calls, Sharma and colleagues curated the dialogues. Only the published scope list uses information from [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).

```sh
python3 -I experiments/before-repeat/score.py "$CSV"
python3 -I experiments/before-repeat/check.py "$CSV"
```

[Score](../../experiments/before-repeat/score.py) prints every issue and miss, with BC and CB in start order, then group diagnostics and FAIL. All 307 forecasts survived removal of future starts and rejected a competing start exactly at issue. [Independent check](../../experiments/before-repeat/check.py) reads decimal seconds, scans backward and reconstructs the outcomes without the parent's code. All 307 source triples, both forecasts to ten decimals and both endpoint classifications agreed, counting BC and CB together. Expect 83 resolved and 32 allocations. No manual classification.
