# Pulse order gives a fragile clue to a shared event

[Plan](plan.md) · [Code](trace.py) · [Support](support.csv) · [Date scores](scores.csv)

**The order advantage disappears without 12 May 2016.** We asked
whether the spacing of pulses inside successive clicks could distinguish
two recordings of the same coda from a similar alternative. After removing
each coda's average spacing, the linked partner won 59.3% credit against
one matched rival, versus 55.0% with both candidates reversed. Leave out
that date and the comparison becomes 53.3% versus 54.1%. The planned
test fails. Nothing here determines who made the clicks.

## A comparison with the answer available

Of [461 time links](../../tools/coda-pairs.md), six were partial, 12
had a doubled click, 60 more lacked equal fully aligned counts, two
were short and 60 lacked complete qualifying pulse measurements.
That left 321 links in both directions. Of 642 directed queries, 615
had a rival. Competitors had the same length and their mean was within
0.1 ms of the **known partner's** mean. We averaged half-credit ties
and wins over rivals per query, then queries per ordered tag pair,
ordered pairs per date and dates equally. The 34,568 comparisons
reuse the same events.

| Date | Queries | Centred | Reversed | Mean alone | Raw order |
|---|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 123 | .542 | .478 | .577 | .595 |
| 19 Mar 2015 | 15 | .448 | .667 | .813 | .740 |
| 31 Mar 2015 | 359 | .565 | .510 | .599 | .631 |
| 1 Apr 2015 | 100 | .576 | .511 | .585 | .581 |
| 12 May 2016 | 18 | .833 | .583 | .753 | .823 |
| Equal dates | 615 | .593 | .550 | .665 | .674 |

* [Nearest rival within ten seconds](local.md) reduced the advantage
  to 1.5 percentage points. Removing May reversed it again.
* [Removing extreme values](exact.md) narrowly preserved the advantage
  without May. No linked pair had identical vectors. Equality at some
  click positions does not establish copying.
* [Removing a linear trend](trend.md) kept an advantage on the full
  sequence. After also dropping the two end clicks, only 37 queries on
  three dates had enough positions for order to matter under this rule.

## Searching without the partner mean

In a [separately planned follow-up](search-plan.md), search every
same-length partner in the eligible catalogue. Require at least three
options. Ties abstain. A separate cutoff for each held date uses the
lower tail of nearest substitute distances on the other dates only.
The different eligibility rule yields 620 queries. The last column
repeats the search after removing the linked partner.

| Distance and cutoff | Correct | Wrong | Abstained | Substitute calls after removal |
|---|---:|---:|---:|---:|
| Mean alone | 44 | 378 | 198 | 421 |
| Centred | 33 | 441 | 146 | 477 |
| Raw order | 57 | 444 | 119 | 500 |
| Mean with cutoff | 0 | 0 | 620 | 0 |
| Centred with cutoff | 0 | 20 | 600 | 20 |
| Raw with cutoff | 2 | 34 | 584 | 34 |

Both correct calls under the raw cutoff came from May. On 31 March,
30 of 358 queries accepted a substitute, above the 5% target.
[Date results](search.csv) and [code](search.py) count agreement with
the time catalogue. The catalogue itself can contain errors. This is
a search among preselected events on reused days, with no verified
individual labels. Independent synchronized recordings would be needed
to separate emitter, path and annotation effects.

## Replay

Set TABLE to the external [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Dominica Sperm Whale Project fieldwork, Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment), 2026. Separate data
terms are unclear. Only aggregate outputs are included. Use @lemonleks'
[link table](../../tools/coda-pairs.csv) already in the repository.
The [input pins](plan.md) cover both. We follow @weals-theater's
[#3321](../../theories/current/paired-profiles.md) pulse quantization.
The same recordings also occur in S01. No date was reserved as new.

From the repository root with Python 3.11 run

```sh
for check in trace ind trend exact local search
do
  python3 -IB "experiments/ipi-trace/${check}.py" "$TABLE" || exit 1
done
git diff --exit-code -- experiments/ipi-trace
```

The [independent replay](ind.md) reproduced the primary comparisons
and omissions. A separate distance-matrix check reproduced all counts
with and without target deletion across all five held dates.

## What if timing already narrows the search?

[Three-click search](prefix.md) left 451 ambiguous queries. Timing
and pulse spacing agreed 214 times. Removing the linked candidate
still gave 206 agreements, close to the 206.74 expected by shuffling.
All 13 timing errors rescued by pulse spacing came from one date.
