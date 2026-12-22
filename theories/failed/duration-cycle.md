# T-831 · Do five-click calls stretch gradually and reset abruptly?

[#831](https://github.com/DenisSergeevitch/whales2human/pull/831) · @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

**The proposed order failed its reversal check.** With dates weighted
equally, duration alone picked the recorded direction of 58.76% of
triples against 50% under reversal. But 12 of 128 whole-date
orientations scored at least that high (one-sided 0.09375).
The largest date favored the reverse. We retire this rule.

## Why try to tell time from three durations?

[T-284](count-order.md) tested how much the two previous click counts
tell us about the next one. Even if count stays fixed and neighboring
durations are similar, one direction might still be easier to recognize.
Imagine a short call, a medium call and a long call, then a reset back
to short. That pattern has two small rises and a larger drop. We also
count medium-long-short and long-short-medium as hits. Reversing any
of the three gives a miss. The edge from the third value back to the
first is a calculation, never an observed fourth call.

This is retrospective. After all three ends we choose between the
logged order and its reverse. We use no later call, fit no parameters
and make no behavioral forecast. In contrast to [#815](https://github.com/DenisSergeevitch/whales2human/pull/815),
we use timed Dominica annotations and hold the click count fixed.

## Which calls entered?

We used Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas's
[S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues) from
Project CETI and the Dominica Sperm Whale Project. The [plan](https://github.com/weals-theater/whales2human/blob/2a9dc70e65127f231b81a53885b10b2e5cb88c79/experiments/duration-cycle-plan.md)
predates scoring. Only seven development dates entered. The six spent
dates supplied no test cases. No thresholds changed.

One recorder per date gave 966 role 1 marks across 82 full REC groups.
Sorting by TsTo within each group, we removed in order zero tied starts,
175 other counts, 15 five-click calls ending at or beyond 30 seconds
before the [suspected release flags](../../experiments/dive.py) and
116 possible duplicates. For the latter we searched **all** roles
on other tags that date, even after release, for a five-click mark with
each gap differing by less than 2 ms. This conservative filter can
remove unrelated calls. There is no release flag for sw090a.

Removed marks broke the stream. A further 43 links broke at overlap,
touching or more than ten seconds between starts. Other local roles
could intervene. Of 660 retained marks in 142 runs, 593 in 94 runs
formed 405 sliding triples. We abstained on 48 with any two durations
within 2 ms inclusive, leaving 357. Duration is the sum of four gaps.

| Date | Tag | Skipped | Hits / scored | Disjoint hits / scored |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 0 | 2/5 | 1/2 |
| 2014-04-24 | sw114b | 0 | 11/17 | 4/7 |
| 2014-04-29 | sw119a | 2 | 3/4 | 2/3 |
| 2015-03-02 | sw061b | 25 | 83/178 | 33/75 |
| 2015-03-19 | sw078a | 1 | 12/24 | 6/13 |
| 2015-03-26 | sw085a | 11 | 57/101 | 24/43 |
| 2015-03-31 | sw090a | 9 | 22/28 | 9/11 |

S01 lines 3168–3170 (header is line 1) go medium-short-long and
score a miss. The pooled 190/357 (53.22%) weights March 2 heavily.
Giving four decisions on April 29 as much weight as 178 on March 2
raises the estimate. Across date deletions it ranged from 55.46% to
61.89%, reaching the minimum without March 31. Dropping March 2 gives
60.79% approximately. The planned sample, 55% mean and deletion
checks passed. The required reversal tail of at most .05 failed.

We reverse all selected sequences on each date together. This keeps
neighbor pairs unordered, preserves dependence between overlapping
triples and asks whether each date could just as well run backward.
The reference assumes independent, reversible dates after selection.
Date counts are no guarantee of independent animals or encounters.
Using disjoint triples from each run's start before abstaining gave
79/154, 24 abstentions, 57.37% by date and a tail of 14/128.

## Reproduce

Use the pinned [S01 input](../../experiments/README.md#start-with-one-file)
outside the checkout. Python 3.11+ standard library only, tested on
3.12.16. No manual choices.

```sh
python3 -I experiments/duration_cycle.py "$D/S01/sperm-whale-dialogues.csv" --details
```

The [script](../../experiments/duration_cycle.py) checks the file hash,
prints line triples including all 167 misses with the flag above and
ends with both scores. Codex independently rebuilt eligibility with
integer nanoseconds and adjacent-row masks, sorted each triple to test
the three rank permutations and enumerated subsets of dates whose
signed gains sum to zero or less. All seven hit counts, denominators
and the 12 reversals agreed. Both computations reuse the same data.

Partial annotation, echoes, boundary decisions and mixed sources can
all affect order. A role is a local label. We cannot identify a caller,
a listener, direct paths or who heard what. Missing marks do not imply
silence. A new test would need fresh dates, independent localization
and blind segmentation before testing direction.
