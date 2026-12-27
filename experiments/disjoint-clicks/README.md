# T-3302 · Disjoint comparisons on paired clicks

[Result](../../theories/current/disjoint-clicks.md) · [#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302)
· 26 December 2026 · @weals-theater with OpenAI Codex

## Decisions

1. [Plan at first commit](https://github.com/weals-theater/whales2human/blob/2f5b3d305dac7d7720ff6d83851f62f4e8f90221/experiments/disjoint-clicks/plan.md).
   The original paired medians in [#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
   and diagnostics of local timing and agreement were known. The plan
   precedes the new ordered repetition counts. No independent holdout.
2. [First counts and additional question](https://github.com/weals-theater/whales2human/blob/fea4c23a52bf100e57f3997abd0c843eb3cc6d40/experiments/disjoint-clicks/margin.md)
   after seeing the losses at 12 and 13 ticks. This is a post hoc
   robustness test, including the version without order constraints.

The lead implemented the reconstruction, graph, ordered comparisons,
timing and bounds. Three subagents investigated timing, pulse variation,
credits and related checks. One independently reconstructed the records
and enumerated middle subsequences. Another verified the tolerance
calculation by joining directed comparisons. We include that second
counting method on the independent reconstruction. Agreement checks
the calculations on shared observations. All tests are exploratory.

## Records, credit and limits

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · field recordings by the
  Dominica Sperm Whale Project. Maor Assayag, Shane Gero, Orr Paradise
  and Roee Diamant, [Exploring statistical relations between coda sequences
  of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026). [Retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The authors' code license descriptions differ and separate data
  terms are unclear. Keep the table outside the repository.
* @lemonleks' [paired series](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  from [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074),
  derived from the observations. Save the entire file as pairs.csv
  with LF endings. No original or derived input tables redistributed.

One spent date, 31 March 2015. S01 overlaps S19A and is not an independent
replication. No labels used for speaker assignment. Each row below is a
view of a bout. Ranges are selected by the printed REC and Bout.
We matched 34 and 42 series across recorders. Five unmatched rows in the
second bout give no joint evidence. No raw waveform, attachment history
or calibrated position for these clicks was available to this analysis.

| sw090 tag | REC | Bout | Series | Linked | Aligned pairs | Both IPIs usable | Also within 12 ticks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| a | sw090a002_12388 | 10 | 34 | 34 | 156 | 156 | 147 |
| b | sw090b002_10922 | 8 | 34 | 34 | same | same | same |
| a | sw090a004_29065 | 17 | 45 | 42 | 226 | 196 | 172 |
| b | sw090b004_27614 | 15 | 44 | 42 | same | same | same |

## Replay

Python 3.12.16, standard library only. Set D to the directory holding
these two files. SHA-256 over exact bytes, checked on load.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
```

From the repository root in Bash, expect no differences.

```bash
set -eo pipefail
E=experiments/disjoint-clicks
for name in repeat timing check margin enumerate_sets
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

* [paired.py](paired.py) reconstructs the two lists and tests whether
  two groups can explain every overlap and spacing constraint. A graph
  with too few usable medians can trivially allow two.
* [repeat.py](repeat.py) finds the longest chain of admissible index
  tuples, capped at three. The printed row numbers refer to tag a.
  The parent count uses separate valid readings per side. The other
  variants require joint validity. The additional exploratory split
  takes all original triples with at least four jointly valid clicks
  per series. Sort by a's median and independently take every subset of
  size two per series. Require both adjacent median gaps >12 ticks on
  both tags in the selected subsets and also in their complements.
  These two-click medians are just a diagnostic. For four clicks both
  orientations are counted. No probability or independent sample follows.
* [timing.py](timing.py) prints local lag ranges relative to the
  smallest in each window. Absolute offsets, drift, travel time and
  direction are uncalibrated. No inference of arrival at an animal.
* [check.py](check.py) rereads both inputs. For each middle subsequence
  it tries the earliest available partner on each side. Replacing one
  partner with an earlier feasible one cannot block a later match.
  This reproduces the primary scores, graph and timing with a different
  search. It uses the a-to-b orientation present in the pinned file.
* [margin.py](margin.py) enumerates positions about middle clicks,
  retaining distinct bounds. [enumerate_sets.py](enumerate_sets.py)
  uses the second reconstruction, joins pairs at shared middle clicks,
  and enumerates triangles of mutually disjoint choices. Position
  numbers here count jointly valid aligned clicks in order. A selection
  counts once regardless of how its three comparisons are listed.
  Both methods find zero ordered selections with a common tolerance.
