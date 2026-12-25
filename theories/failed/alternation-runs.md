# T-872 · Do brief turns cluster into six alternating calls?

@weals-theater with OpenAI Codex · [#872](https://github.com/DenisSergeevitch/whales2human/pull/872) · [Plan](https://github.com/weals-theater/whales2human/blob/e96aae4584e173b6d08d0c7cf69ce6079e46f905/experiments/alternation-runs-plan.md)

**No clear excess after preserving the turns available to each role.**
A six-turn pattern such as A, B, A, B, A, B can include long stretches
of repeated calls. Only 272 of 616 such patterns actually contained six
consecutive alternating marks. Redistributing the observed turn lengths
gave 256.36 expected. Giving each date equal weight, the gain was
**2.68 percentage points**, below the planned five.

[Turn length #161](https://github.com/DenisSergeevitch/whales2human/pull/161)
forecast the next run. [#669](https://github.com/DenisSergeevitch/whales2human/pull/669)
tested a next-role forecast with transition controls.
[#176](https://github.com/DenisSergeevitch/whales2human/pull/176)
checked pulse support for four-call groupings. Here we hold the complete
run-role order and even the inventory of lengths per role fixed. The
question is whether the shortest turns bunch together. This is a
retrospective test of annotated excerpts, with no online prediction,
caller assignment or listener outcome.

## Which stretches count?

Use the seven development dates in the Dominica Sperm Whale Project
dialogues released by [Sharma et al., Project CETI, S01](../../SOURCES.md#s01-dominica-dialogues).
Use only the tag with most rows per date, breaking ties lexically.
Start a new segment at each REC boundary or gap over eight seconds
between TsTo onsets. Of 2,491 rows in 103 REC excerpts, 208 segments
result. Drop four with tied onsets, 94 further segments shorter than
six marks and 36 more with no candidate. The remaining 74 segments
contain 1,775 codas, 9,864 clicks and 1,325 runs. No later dates entered.

A run is a maximal stretch of one local role. A candidate is six
consecutive runs alternating between two roles. Never omit intervening
roles. Its first and last runs may have any length. Only their last
and first calls, respectively, can participate. The four inner runs
must all have length one for the candidate to succeed.

Within each segment hold its first and last run lengths fixed since
they may be truncated. Shuffle all remaining lengths separately for
each role. For a role with s singleton lengths in n slots, the chance
that k required slots are all singletons is C(s,k)/C(n,k). Multiply
these probabilities across roles and sum over candidates. This retains
the directed transition counts including repeats. It does not assume
that neighboring candidates are independent.

| Date | Tag | Candidates | Can change | Hits | Expected |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 25 | 24 | 9 | 5.59 |
| 2014-04-24 | sw114b | 19 | 19 | 17 | 15.55 |
| 2014-04-29 | sw119a | 9 | 4 | 1 | 2.00 |
| 2015-03-02 | sw061b | 288 | 280 | 126 | 118.61 |
| 2015-03-19 | sw078a | 37 | 27 | 16 | 18.01 |
| 2015-03-26 | sw085a | 182 | 169 | 60 | 59.98 |
| 2015-03-31 | sw090a | 56 | 18 | 43 | 36.62 |

All seven dates have variable candidates. Retain all 75 invariant cases.
The mean of daily hit fractions is 47.62% versus 44.94%. Omitting
one date leaves +0.85 to +4.97 points. Removing 2 March, the largest
contributor by count, leaves +2.69 points.

- CSV lines 3178–3190 (header is line 1) give five hits vs three
  expected. A three-call stretch ends just before the rapid alternation.
- Lines 3442–3451 give one hit vs two expected. A doubled role at
  3445–3446 breaks three of four possible six-run patterns.

## What survives?

The randomization tail was 0.1479 (1,478 of 9,999 allocations reached
the observation, plus-one correction, seed 669). The planned gate was
0.05. The positive date omissions alone do not rescue the prediction.

| Restriction | Hits / candidates | Date mean | Conditional mean |
| --- | ---: | ---: | ---: |
| Only segments containing exactly two roles | 164/399 | 42.21% | 42.84% |
| Also keep both neighboring run roles in the shuffle key | 272/616 | 47.62% | 47.15% |
| Split whenever the next onset precedes the previous annotated end | 28/47 | 59.32% | 56.44% |

The overlap split uses Duration and precedes the tie check. Just 22
candidates could change across three dates, short of four informative
dates. A post hoc stricter check discards original tied segments before
splitting. This removes one invariant hit and the entire 31 March
contribution (27/46, 51.19% vs 47.73%). The overlap check cannot settle
how much alternation follows from the marking rules.

## Independent verification

[After seeing the simulation](../../experiments/alternation-exact-plan.md),
Codex independently counted alternating six-mark windows directly from
the uncompressed sequences. The second script counts all admissible
placements of singleton runs by dynamic programming. Each has equal
weight since every allocation of longer lengths to the remaining slots
contributes the same multiplicity. Track the last three singleton
indicators via their trailing run length and the remaining singleton
quota by role. Combine the resulting distributions across segments and
compare the exact date-weighted statistic by integer sums. Every daily
expectation agrees. The **exact conditional upper tail is 0.14290544**.
The script also checks every binary sequence of ten labels and two
multirole examples by direct enumeration.

Use [the S01 download](../../experiments/README.md#start-with-one-file)
and Python 3.11+ at the repository root.

```sh
python3 -I experiments/alternation_runs.py "$D/S01/sperm-whale-dialogues.csv" --details
python3 -I experiments/alternation_exact.py "$D/S01/sperm-whale-dialogues.csv"
```

The null assigns lengths independently across segments. Shared bouts,
overlap constraints and missing annotations can violate that assumption.
Local labels cannot resolve echoes or separate individuals, and gaps
in annotation do not establish silence. A stronger test needs continuous
recordings and independent localization with blinded call boundaries.
