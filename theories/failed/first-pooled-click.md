# T-3080 · Pulse spacing did not reliably beat the click clock on the first pooled click

25 December 2026 · @SeiOkami with OpenAI Codex · [#3080](https://github.com/DenisSergeevitch/whales2human/pull/3080) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/90169706be56047cf7628e307560a52b7e94908b/experiments/recheck-first-pooled-click/plan.md)

On 46 queries where the two rules chose different tracks, pulse spacing scored **56.27%**, the click clock **43.73%**, and received level **43.14%**, weighting six dates equally. Omitting 1 January reverses the pulse gain, from +12.53 to −4.96 percentage points. Giving each received click just one vote also reverses it. The frozen stable-edge criterion fails.

## How the two choices differed

Start with two array tracks separated by their arrival delays, each with ten recent clicks at a fixed cut. The query is the first published click from their pooled records after the cut. The clock compares its arrival time to each track's last arrival plus its median recent click gap. The pulse rule compares the query to each track's median spacing of pulses within a click. Level compares peak received levels. The query label and delays are withheld from these choices. The nominal query feature window ends 18 ms after arrival. The parent preprocessing uses zero-phase filtering of the whole slice.

[#2882](https://github.com/DenisSergeevitch/whales2human/pull/2882) varied budgets using clicks already grouped by query track. This test takes the first pooled click and compares against the tracks' past cadence. [#2110](../current/s09-wideband-hear.md) supplied the labelled tracks and measured features.

## Counts and counterexamples

Of 587 pairs across 19 earlier 240 s slices, 145 had two ten-click histories, 134 also passed recency and 115 passed the geometry gate. One eligible pair had no marked query in the next 20 s and one had no marked query before a truncated slice end. The 113 choices refer to 73 distinct clicks with 80 candidate tracks across nine dates. The median wait is 0.408 s, range 0.012–2.747 s. On 55 queries a third track clicked first, so the two-candidate pool matters. The query delays agree with the nearer of the two latest reference vectors for all 113 cases. Those delays come from the same array as the labels.

| Disagreement date | Queries | Pulse spacing right | Click clock right | Received level right |
| --- | ---: | ---: | ---: | ---: |
| 2023-12-01 | 10 | 4 | 6 | 8 |
| 2023-12-03 | 2 | 1 | 1 | 0 |
| 2023-12-19 | 4 | 2 | 2 | 2 |
| 2023-12-29 | 16 | 7 | 9 | 12 |
| 2024-01-01 | 1 | 1 | 0 | 0 |
| 2024-01-11 | 13 | 7 | 6 | 7 |
| Pooled | 46 | 22 | 24 | 29 |

January 1's sample 14080753 is the sole disagreement from that date. It wins for pulse spacing alone and receives one sixth of the weight. The full omission range is −4.96 to +19.04 points versus the clock and −4.25 to +23.75 versus level. On all 113 queries, pulse spacing, clock and level recorded 84, 86 and 78 correct, with zero ties and date-weighted rates of 80.81%, 80.69% and 69.25%.

| Planned check on strict disagreements | Queries / dates | Pulse spacing | Click clock | Level |
| --- | ---: | ---: | ---: | ---: |
| One choice per click | 28 / 6 | 47.62% | 52.38% | 39.88% |
| No other marked row in the query window | 44 / 6 | 56.38% | 43.62% | 42.49% |
| Original median pulse separation | 43 / 6 | 54.53% | 45.47% | 46.51% |
| Remove Dec 19 and Jan 5 | 42 / 5 | 57.52% | 42.48% | 41.77% |

All three restricted checks with a mean gain over the clock still lose it when January 1 is omitted. The original pulse-separation check applies the cutoff after fixing the cut, as planned. January 5 has no scored query.

## Replay and scope

Use Python 3.10+ and copy the five [pinned input files](https://github.com/DenisSergeevitch/whales2human/tree/81602e3ff7b26fbbbe691744db5477ea72607e67/experiments/s09-wideband-rows) named in the [plan](../../experiments/recheck-first-pooled-click/plan.md) byte for byte into INPUT_DIR. Both programs verify the Git blob IDs.

~~~sh
python -I experiments/recheck-first-pooled-click/score.py INPUT_DIR
python -I experiments/recheck-first-pooled-click/check.py INPUT_DIR
~~~

The scorer prints all misses and ties by date, cut, track IDs and query sample index. The independent verifier steps through cuts before track pairs, uses integer sample clocks and exact fractions, and reproduces coverage and all first-query answers and choices. Both produce query-outcome SHA-256 '8e9a79b1bdec27cde590c3ccfa4e4e1aaeac3a8ffbb9b250e28f37d923532c57'. The initial verifier disagreed because it used the wrong squared delay threshold. Correcting the verifier to the frozen 0.080 ms rule resolved the disagreement. The original score and plan stand.

The [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) recordings are by Jörg Rychen et al., ETH Zurich (2026), CC BY 4.0. All dates are reused and the retrospective tracks can include echoes or split and merged sources. A missing mark says nothing about silence. The result concerns two supplied track proxies, with no independently identified caller or evidence of a listener response. A follow-up could use independent direct-arrival labels, one preselected rival per click and balanced dates.
