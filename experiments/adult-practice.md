# Do adults also repeat the third rhythm more closely?

**Inconclusive.** The third coda was closer to the second than the second
was to the first in 23 of 41 adult runs. Matching the juvenile's mix of
types gives a small mean reduction that disappears when we omit Sam.
The pooled prediction held but failed the [planned](adult-practice-plan.md)
stability check (`60fc5cbf`). This exploratory comparison cannot estimate
an age effect from one juvenile on one date.

## Comparison

We replayed [#1075](https://github.com/DenisSergeevitch/whales2human/pull/1075)
on juvenile Tweak and applied the same screen to adults. Divide each of
four interclick gaps by their sum. For each adjacent pair sum the absolute
differences of corresponding shares (L1). Positive reduction means the
first distance exceeded the second. Reversing the triple simply negates
the reduction. For adults, average the two type-specific fractions and
means with weights 2/3 for 1+1+3 and 1/3 for 5R1, matching Tweak.

| Distance | Adult drops | Adult weighted fraction | Adult weighted reduction | Tweak drops | Tweak reduction |
|---|---:|---:|---:|---:|---:|
| L1 | 23/41 | 56.24% | .002907 | 3/3 | .010211 |
| Euclidean | 24/41 | 58.80% | .001471 | 2/3 | .004558 |
| Maximum absolute difference | 23/41 | 56.24% | .000928 | 2/3 | .003224 |

Unweighted adult L1 reduction averaged .002810. For 1+1+3 it was
.003898 (15/26 drops) and for 5R1 .000923 (8/15). Below are raw
margins over the same runs, with dates and callers listed independently.

| Date | Drops | Mean | Caller | Drops | Mean |
|---|---:|---:|---|---:|---:|
| 2014-04-24 | 2/2 | .002577 | Atwood | 6/9 | .006417 |
| 2014-04-29 | 2/3 | .009570 | Fork | 5/9 | .005049 |
| 2015-03-02 | 6/9 | .006417 | Jocasta | 2/2 | .002577 |
| 2015-03-19 | 2/3 | .003249 | Pinchy | 4/9 | −.003706 |
| 2015-03-26 | 2/5 | .004520 | Sally | 1/1 | .024461 |
| 2015-03-31 | 5/10 | −.002025 | Sam | 3/4 | .025043 |
| 2015-04-01 | 4/8 | .001597 | Sophocles | 0/1 | −.001279 |
| 2015-04-10 | 0/1 | −.001279 | TBB | 2/6 | −.013858 |

Deleting one date at a time leaves 53.10–59.05% weighted drops and
.001806–.004827 mean reduction. Deleting one whale gives 53.10–60.10%
and −.000017 to .005766. These are sensitivity ranges. Runs share dates
and animals. Sam contributed four 5R1 runs, including S01 rows
2827/2828/2830 (.116631 to .033741). Without her, 5R1 averages
−.007848. On Tweak's own date Fork's three runs were all 1+1+3,
including a miss at 1433–1435 (.036889 to .042841).

## Could one adult show the same pattern?

After scoring we enumerated all sets of two 1+1+3 runs and one 5R1
run from a single adult on a single date. Only Atwood and Pinchy
qualified. Atwood had 12 of 40 sets with three L1 reductions, 11 of
which also equalled or exceeded Tweak’s mean reduction. Pinchy had
three of 42 sets with three reductions, all three reaching that mean.
These overlapping subsets reuse runs. They provide counterexamples
to juvenile specificity, not independent trials or probabilities.

Starting variability also differed. Tweak’s two initial 1+1+3
distances (.109278 and .125281) both exceeded the adult maximum
(.099764). Even their final distances (.106563 and .111443) exceeded
the adult final maximum (.070603). More room to converge and regression
toward typical timing could contribute to Tweak’s larger reduction.
The comparison also confounds age with sex and individual identity.
All adults here are female and Tweak is male.

## Selection and limits

Match named adult and juvenile IDs by deployment date from
[Tønnesen et al., S196T, Table 1](../SOURCES.md#s196t-tag-inventory)
to [Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment)
role 1. The script prints the dates, names and IDs for manual comparison.
Seven [Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues)
tags outside these matches contribute no candidates. Keep their role 1
marks as possible rival credits. Require unique agreement on recording,
click count, start and each gap within 1 ms with S19A focal role 1.
Reject missing type or bout, fewer than two positive gaps or any
nonpositive gap, overlapping S01 marks on that tag and rival wearer
credits on another tag that day in either table within 2 ms per gap
at equal count.

On 14 adult deployments, 1,223 S01 role 1 marks lost 309 to failed
agreement, 380 to overlap and 99 to rival credits in that order.
Of 435 remaining, 113 were outside the two five-click types.
Break runs at rejected wearer marks, recording, bout, type or count
changes or starts over 10 seconds apart. There were 82 singletons
and 22 pairs without sufficient follow-up. Take only the first three
calls in each longer run (123 calls, 615 clicks), leaving 73 later
calls unused. Tweak retained 17/22 after five overlaps, including
four other calls, four target singletons and three triples.

Both annotations may share errors. No waveform check excludes echoes
or independently verifies emitters. Partial annotation and exclusions
can create apparent run boundaries. Ordinary settling after a switch
could mimic practice. No training, unseen dates, recipient behavior or
hearing claims. Next compare multiple juveniles and adults sharing
types on independent dates with continuous coverage and separately
verified callers and practice context.

## Replay

Save the linked S01 and S19A CSVs under an external directory as
`S01/sperm-whale-dialogues.csv` and `Assayag/roles.csv`. With Python 3.11+
run the [script](adult_practice.py), adapted from #1075.

```sh
D="$HOME/whales2human-inputs"
python3 -IB experiments/adult_practice.py "$D"
```

It verifies both SHA-256 hashes and prints all exclusions of screened
wearer marks and every scored triple including misses. Row numbers
count headers as 1. Distances print in L1, Euclidean, maximum order
for pair one then pair two. Initial parsing failed on S19A row 396
(54 clicks, only 40 gap columns). It cannot match any S01 count.
Retain its metadata and bypass gap parsing. No scoring rules changed.

Independent arithmetic check on the same selected S01 rows, without
retesting selection. Read ICI1–4 as decimals, normalize and double
the sum of positive share differences per pair. This gave 15/26 and
8/15 drops, weighted reduction .00290664815. Excluding Sam left
5/11 drops for 5R1 and weighted reduction −.00001699964.
