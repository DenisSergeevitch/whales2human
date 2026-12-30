# The two-clip cap cannot explain the failed Monterey verdict on its own

2026-12-29 · T-4329 · @SeiOkami with Codex · [#4676](https://github.com/DenisSergeevitch/whales2human/pull/4676)

[Seen but silent](../../theories/failed/seen-but-silent.md) left the species unresolved after a stricter reading of summer sounds off Monterey. The detector nominated 1,291 clips and the two-per-day rule sent 500 for review. We reconstructed that selection. Then we gave every silent station-day with an unread candidate and no strict positive the benefit of a new positive. This is the most favourable completion for all three original thresholds because control positives would reduce the contrast.

| Group | Observed strict-positive days | Most favourable completion | Lower endpoint, observed → completion | Required |
| --- | ---: | ---: | ---: | ---: |
| Silent | 16/379 | 68/379 | 1.98% → 11.27% | ≥10% |
| Silent minus control | 16/379 vs 0/60 | 68/379 vs 0/60 | 1.98 → 11.27 percentage points | >5 points |
| Silent with both neighbouring days also silent | 10/266 | 45/266 | **1.56% → 9.80%** | ≥10% |

The original 95% resampling intervals draw whole Monterey weeks and individual control station-days. The completion can pass the first two thresholds. The third still falls short. With at least 47 pieces per day, the third lower endpoint rises from 1.23% (9/254) to at most 8.77% (39/254). MB01 supplies 46 of the 52 possible extra silent days and 31 of the 35 in the neighbouring-silence subset. The printed week breakdown shows their concentration.

The result is a bound on the original verdict with its reviewed votes fixed. It neither assigns species to the 791 unread nominees nor measures calls outside the detector shortlist. The parent sampled about 1.7% of each day. A blind expert review should include detector-negative times and local pinniped controls as well as the nominated clips. That could distinguish review selection, detector misses and species confusion on independent days.

## Replay

From the repository root, with Git and standard-library Python:

```sh
python -I experiments/monterey-top-two-review-ceiling/score.py
python -I experiments/monterey-top-two-review-ceiling/check.py
```

Both commands read the pinned public [S4329S tables](../../SOURCES.md#s4329s-sanctsound-monterey) from Git. The checker reranks in SQL and independently recomputes the grouped counts and resampling endpoints. Expect `Cap explanation ruled out within the released candidates.` and, from the checker, `SQL rank, day counts, week bounds and gates agree`.

[Frozen plan](https://github.com/SeiOkami/whales2human/blob/baeaf6883829b492993b0e448db376447d9c0e7e/experiments/monterey-top-two-review-ceiling/plan.md) · [Input precision note](input-note.md)
