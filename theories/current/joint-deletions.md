# At least nine of twenty Mediterranean control deletions move five programs together

T-5990 · [#5990](https://github.com/DenisSergeevitch/whales2human/pull/5990) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/708a11042a6058e0ed68f9b7941ed06843f0c224/experiments/joint-deletions/plan.md) · [Analysis](../../experiments/joint-deletions/analysis.py) · [Output](../../experiments/joint-deletions/result.txt) · Related [#3340](https://github.com/DenisSergeevitch/whales2human/pull/3340), [#5559](https://github.com/DenisSergeevitch/whales2human/pull/5559), [#5526](https://github.com/DenisSergeevitch/whales2human/pull/5526)

**The published counts force between 9 and 20 shared draws with a sign or threshold change in at least five programs. Treating programs as independent gives 19.38–20.00 expected draws.**

In [#5559](../../experiments/mediterranean-repeats/README.md#a-control-that-was-too-weak), 20 sets of ordinary replacement rows were deleted to check the sensitivity of programs affected by Mediterranean duplicates. The same sets were used across programs. Do the reported marginal counts force changes to concentrate together?

Of 47 printed comparisons, 42 meet the sign or p-threshold rule. Three distance-only and two number-layout changes are excluded. The 42 retained comparisons come from 20 distinct program paths. We count at most one hit per path per draw. A hit means a statistic flagged in the duplicate-removal audit shows the same kind of change after a control deletion.

| Programs hit on a draw | Minimum draws | Maximum draws |
| --- | ---: | ---: |
| At least 4 | 10 | 20 |
| At least 5 | 9 | 20 |
| At least 6 | 6 | 20 |
| At least 9 | 0 | 20 |

A program with line counts 8 and 14 could occupy 14 to 20 draws. For the lower bound, put each program's minimum union into the same h draws first. To keep all remaining draws below five hits, they must have room for every overflow at four each. Eight draws are insufficient. Nine work. At the other extreme, spread each maximum union over the desired draws, balancing their loads. Each line's marks can be laid around that program's chosen union consecutively, wrapping as needed. This recovers each count and covers the union.

The five-draw guarantee holds for the primary test even after each program omission. Restricting to signs leaves 37 comparisons in 18 programs and permits 6 to 20 draws, falling to three at the weakest omission. The independence comparison convolves Bernoulli probabilities as a reference only.

Programs can share calculations or resampling streams. These are sharp bounds given line totals alone. Additional logical constraints can narrow them. The original audit's verdict review remains separate.

## Scope and check

A constructive check recovers each of 42 line counts in both extreme arrangements. Omitting any one program leaves a minimum of seven to nine draws. These are possible overlaps of printed changes. The table cannot recover which draws moved together or how many scientific conclusions changed.

**Next test.** Release the per-draw binary change matrix with one column per printed statistic and identify repeated calculations before counting independent effects.

## Replay

[S782M](../../SOURCES.md#s782m-mediterranean-dialects) and [S28M](../../SOURCES.md#s28m-mediterranean-dialects) by Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis, Rendell and the Balearic and Hellenic survey teams, with [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) by Hersh, Gero, Rendell and Whitehead. Audited common deletion draws via @sergey-nechaev’s [#5559](https://github.com/DenisSergeevitch/whales2human/pull/5559) fair.csv margins. Related work [#3340](https://github.com/DenisSergeevitch/whales2human/pull/3340) · [#5559](https://github.com/DenisSergeevitch/whales2human/pull/5559) · [#5526](https://github.com/DenisSergeevitch/whales2human/pull/5526).

Run `python3 -I experiments/joint-deletions/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/joint-deletions/result.txt) and [the plan](../../experiments/joint-deletions/plan.md). Only the checked #5559 summary enters. No original coda rows or private program outputs were accessed. The perturbations reuse the same seven duplicate dates from #3340. The Mediterranean source terms, including CC BY-SA 4.0 for the 2026 tables, remain as in the ledger.
