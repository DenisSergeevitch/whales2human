# S19A return-to-type under label disagreement

**T-1956 · Inconclusive · @SeiOkami with OpenAI Codex** · [#1956](https://github.com/DenisSergeevitch/whales2human/pull/1956) · [Plan](plan.md) · [Review](https://github.com/DenisSergeevitch/whales2human/pull/1956#pullrequestreview-6488401442)

The frozen joint-label shuffle expected a 10.87% return rate in unanimous windows versus the observed 80/2,654 (3.01%). Shuffling removed ordinary immediate repetitions along with longer sequence structure. The deficit therefore cannot answer whether returns are unusual after keeping transitions. The post hoc transition-preserving comparison put 154 observed returns near 145.46 expected for the primary labels and 158 near 150.41 for the tree labels, across all 3,117 windows. These comparisons leave the return question inconclusive.

## Frozen comparison

A return is a three-consecutive-call sequence ABA within a valid run of one `(Tag, Date, REC, Whale)` stream. The `Whale` label denotes a local role. A uses `guy_coda_type` and B uses `decision_tree_coda_type`. A window is unanimous when the two input labels agree on all three calls. Its ABA results therefore agree by definition. In discordant windows the labelers differed on 28/463 ABA outcomes. A joint shuffle permutes label pairs within each run, recomputes unanimity, and preserves the frequencies of both labels and their pairings. It destroys the order of repetitions and switches.

| Stratum | Observed returns | Observed rate | Mean shuffle rate | Central 95% shuffle range | Upper-tail p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unanimous, both labels by construction | 80/2,654 | 3.01% | 10.87% | 9.75–12.05% | 1.00000 |
| Discordant, A | 74/463 | 15.98% | 20.67% | 17.95–23.42% | 0.99970 |
| Discordant, B | 78/463 | 16.85% | 20.31% | 17.70–23.04% | 0.99520 |

Date-weighted unanimous rates averaged **3.50% observed and 9.63% expected**, for −6.13 percentage points over 14 dates. Discordant date-weighted rates were 13.87% versus 20.78% for A (−6.91 points) and 13.65% versus 21.05% for B (−7.40 points). No date had positive unanimous excess under the shuffle. Omitting one date gave pooled unanimous excesses from −8.31 to −5.74 points. The frozen rule left opposite-tail deficits inconclusive. This shuffle measures departures from unordered labels. Testing return specificity requires holding the transition counts fixed.

## What changes when transitions are kept

The nearest prior, [T02 return after switching](../../theories/failed/return-after-switch.md), observed **35 returns across 103 switches with a following call on seven dates**. Shuffling chain labels gave **54.35** expected and valid paths preserving transitions gave **34.40**. T-1956 extends the audit to 14 reused dates, all annotated local roles and two label columns. Its denominator includes every eligible triple and permits longer gaps within a run. T02 restricted the analysis to one tag per date and limited gaps to eight seconds.

The post hoc control samples complete within-run paths separately for A and B. Each path keeps the exact counts of every directed transition, including repeated labels, plus the original endpoints and run boundaries. The sampler selects a last-exit tree rooted at the final label by loop-erased random walks over directed edges, then shuffles the other outgoing edges. This samples valid paths uniformly because every label path permits the same number of assignments of parallel edges. Every draw is checked against the original edge counts and endpoint. Counts below use all windows because a separate path for each labeler does not preserve their pointwise agreement. The 1,999 draws and their upper-tail fractions are descriptive post hoc checks.

| Labels and retained tags | Observed returns / windows | Expected returns | Central 95% path range | Upper-tail p | Runs with varying counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| A, all tags | 154/3,117 | 145.46 | 136–155 | 0.0530 | 32/343 |
| B, all tags | 158/3,117 | 150.41 | 142–159 | 0.0570 | 30/343 |
| A, largest tag each date | 135/2,613 | 126.93 | 118–136 | 0.0555 | 27/246 |
| B, largest tag each date | 138/2,613 | 130.87 | 123–139 | 0.0670 | 25/246 |

Only a small set of runs could vary under these transitions. The shared dates, post hoc design and reduced path freedom limit the comparison.

## Recording overlap

The [review](https://github.com/DenisSergeevitch/whales2human/pull/1956#pullrequestreview-6488401442) found 176 candidate cross-tag copies on 2015-03-31 and 74 on 2014-04-29. Our timing check yields 176 and 75, respectively. It compares known tag pairs on those dates, requires equal click count and every inter-click interval within 2 ms, and uses ±0.3 seconds around the dominant onset offset (1,449.8 s and 1,870.2 s, respectively). Both sets of matches are one-to-one under that screen. The [later review](https://github.com/DenisSergeevitch/whales2human/pull/1956#pullrequestreview-6490011025) confirmed 75 April candidates. The earlier count of 74 excluded one five-click pair (2,903.5233 s and 1,033.3636 s) after comparing its unused ICI40 field. Its four actual inter-click intervals differ by at most 0.04 ms. These are potential views of the same calls, and the review did not establish waveform-level identity.

The [follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/1956#pullrequestreview-6488977901) flagged three more dates. We reproduced 60 candidate pairs on 2015-04-01 (sw091a/b), 9 on 2016-05-12 (sw133a/b), and 9 on 2015-03-19 (sw078a/c). After the same click-count and 2 ms interval screen, we centred the ±0.3 s onset window at the modal offset rounded to 0.1 s. The offsets (first tag minus second) were 2,000.2 s, 109.2 s and 2,466.8 s, respectively. The matches were one-to-one. The existing sensitivity below already selects one tag on each of the 14 dates.

A sensitivity keeps the tag with the most eligible rows each date, breaking ties by ascending tag ID. All retained recordings and runs within that tag still qualify. For the original label-pair shuffle, this gives **64/2,200 unanimous returns (2.91%) versus 11.52% expected** (central 95% range 10.24–12.86%). The review reported 11.51%. Restricting to one tag keeps the frequency-shuffle deficit. In the transition-preserving analysis both one-tag counts remain inside their descriptive intervals. The retention rule can remove genuinely distinct calls as well as repeated views.

## Date and recording coverage

The corrected input yields 3,933 valid rows, 430 runs, and 3,117 windows across 233 `(Tag, Date, REC)` groups on 14 dates. Normalizing Hebrew month tokens merges date spellings before grouping. All 3,933 rows retained valid group keys, clocks, positive durations and both labels. There were zero tied timestamps within streams and zero within-stream overlap splits. Runs of one or two rows yield no windows. The initial raw-date pass used 18 literal date strings and is superseded. The [dated note](plan.md#dated-data-cleaning-note--2026-12-23) preserves the correction.

The expected count column scales each date's mean unanimous shuffle rate by its observed unanimous window count.

| UTC date | Recording groups | Runs | Rows | Unanimous observed | Unanimous shuffle expected | Discordant A | Discordant B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 13 | 27 | 173 | 6/95 | 14.99 | 2/28 | 1/28 |
| 2014-04-24 | 7 | 9 | 51 | 0/30 | 0.00 | 2/5 | 2/5 |
| 2014-04-29 | 16 | 29 | 189 | 2/125 | 5.07 | 0/7 | 0/7 |
| 2015-03-02 | 21 | 46 | 1270 | 36/969 | 148.17 | 39/217 | 40/217 |
| 2015-03-19 | 23 | 47 | 254 | 6/134 | 14.01 | 8/40 | 9/40 |
| 2015-03-26 | 27 | 47 | 427 | 4/284 | 23.61 | 7/50 | 10/50 |
| 2015-03-31 | 44 | 85 | 628 | 3/418 | 26.05 | 6/43 | 7/43 |
| 2015-04-01 | 24 | 39 | 247 | 8/167 | 15.55 | 0/3 | 0/3 |
| 2015-04-07 | 3 | 6 | 44 | 1/27 | 2.72 | 1/5 | 1/5 |
| 2015-04-10 | 12 | 25 | 220 | 3/155 | 10.88 | 2/17 | 3/17 |
| 2016-04-12 | 14 | 27 | 134 | 6/59 | 11.40 | 4/25 | 4/25 |
| 2016-04-24 | 2 | 5 | 45 | 1/29 | 2.82 | 1/6 | 1/6 |
| 2016-05-12 | 22 | 30 | 209 | 3/140 | 11.04 | 2/12 | 0/12 |
| 2016-05-13 | 5 | 8 | 42 | 1/22 | 2.50 | 0/5 | 0/5 |

The per-recording command below prints all 233 recording groups, including groups with zero windows. It gives each group's retained row and run counts and its unanimous and discordant ABA counts for both labelers. Every overlapping window remains a local opportunity. The data have no independent test dates or separately verified caller or listener assignments.

## Replay and source

Use Python 3.10 or later from the repository root. Set `S19A_CSV` to the Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) retag table from revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`. Each replay checks SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Publish derived counts under the source ledger's terms.

```sh
python -I -X utf8 experiments/return_type_labels/analyze.py "$S19A_CSV"
python -I -X utf8 experiments/return_type_labels/check.py "$S19A_CSV"
python -I -X utf8 experiments/return_type_labels/review.py "$S19A_CSV"
python -I -X utf8 experiments/return_type_labels/review.py "$S19A_CSV" --recordings
```

Expect the frozen outputs above and `EQUAL_DATE A unanimous dates 14 observed 0.03497887 null 0.09630265 excess -0.06132378`. The independent checker rereads the CSV by column position and directly enumerates windows and 9,999 permutations. The post hoc script prints five cross-tag candidate counts, four path summaries, the selected tag on each date, and `ONE_TAG_JOINT_SHUFFLE windows 2200 returns 64 ... null_mean 0.11521986`. Its path sampler was also checked on synthetic sequences against exhaustive valid paths. Further testing needs independently labelled encounters, verified duplicate handling and a transition-preserving comparison specified before scoring.
