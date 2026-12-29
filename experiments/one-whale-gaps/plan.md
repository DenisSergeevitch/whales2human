# Plan · Is the steadier last gap of `1+1+3` codas there inside single whales?

T-4043 · @lebedevilya with an AI agent · 2026-12-27 · follow-up to [T-2953](../../theories/current/cross-ocean-coda-opening-vs-closing-var.md) by @kviz781

**Exploratory.** The recordings are old and the pooled result is known. This plan and the check on made-up codas are committed before any score of a named whale was computed. Before that we saw only counts of cells, the pooled scores and the pooled gap lengths.

## Question

A `1+1+3` coda has two long gaps and then two short ones. In T-2953 the last gap of these codas off Dominica varied less, in relative terms, than the first: -0.3048 on 48 dates. Each group there mixed all whales of one social unit on one date. Is the difference there inside single whales, or does it come from mixing them?

**Rival.** Suppose each whale is equally steady in both gaps, but whales differ from each other more in the first gap than in the last. Then a mixed group alone gives a negative score.

**What we knew.** Tag wearers in S19A gave +0.0191 on 10 dates of 2014 to 2016 (-0.42 to +0.56). In `DominicaCodas.csv` all 765 named `1+1+3` codas of 2014 to 2016 are codas of the wearer in S19A. So that half repeats known codas, with other type labels and another grouping. Named whales of 2005 to 2012 are the part not scored before in this way.

## Codas

- File: `DominicaCodas.csv` (S01), SHA-256 `53dd44fb…b45`, checked by the program. Five clicks, label `1+1+3`, four gaps above zero, a date and a unit. Dates are read with `/` and `-`. Periods are split by the year, because dates with `/` also occur in 2015 and 2016.
- **Named whale:** `IDN` is not empty, `0`, `NA` or `9999`.
- **Every coda once.** Pairs heard on two tags come from [T-3074](../../tools/coda-pairs.md). The second row is left out if its twin is in the same subset. If the twin is not there, the row stays. So a coda named on one tag only is kept with its name.
- **Two names.** A coda that carries one whale's name on one tag and another's on the other (48 rows) has no sure caller. It is left out of the one-whale cells and counts once in the pooled cells.

## Score

- Cell: date, unit and whale, at least 10 codas. Pooled cell: date and unit, at least 10 codas.
- Score of a cell: ln(SD of ln(last gap) / SD of ln(first gap)), with n - 1. Below zero means a steadier last gap. This is the score of T-2953, through its own function.
- Main result: mean over the cells of a date, then the mean over dates.
- Matched comparison: pooled cells that hold a one-whale cell and at least 5 codas not credited to that whale. Pooled score minus the mean score of the one-whale cells in it, then the mean over dates. Unnamed codas may be from the named whale too. That makes this difference smaller, not larger.

Counts: 38 one-whale cells, 1,233 codas, 26 dates, 15 whales. Of these 24 cells, 492 codas and 16 dates are from 2005 to 2012. There are 22 matched pooled cells with 32 one-whale cells.

## Uncertainty

Two 95% intervals, 10,000 draws each, seed 20261227. One draws dates again. The other draws whales again, each with all its cells on all dates, because whales come back on several dates. The verdict needs both. Whales in one unit may be alike, and 15 whales are few, so we also show the result without each whale, each date and each unit.

## Verdict

| Verdict | Rule |
| --- | --- |
| `WITHIN_WHALE` | Both intervals lie below 0, and the means of 2005–2012 and of 2014–2016 are both below 0 |
| `POOLING` | Both intervals lie above -0.15, which is half the published score, and the interval of the matched difference (dates) lies below 0 |
| `UNDECIDED` | Everything else |

`WITHIN_WHALE` does not exclude that pooling adds something. The matched difference tells that.

## Check on made-up codas

`score.py --power` keeps the real cells, dates, whales and numbers of codas. It makes the four gaps up. Their mean, spread and correlation come from the pooled cells. True scores differ between cells as much as pooled scores do beyond chance, half of it by whale. Unnamed codas are shared out to at most three more whales. 400 tables for each of three cases:

1. No effect.
2. The published score inside every whale, whales alike.
3. No effect inside a whale. Whales differ in the two opening gaps, just enough to give the published pooled score.

**Stop rule.** A verdict other than `UNDECIDED` counts only if case 2 gives `WITHIN_WHALE` in at least 50% of tables and case 3 gives it in at most 10%, with and without the clipping below. Output: [power.txt](power.txt).

## The label comes from the gaps

`1+1+3` is given from the timing. A coda whose first gap is short or whose last gap is long gets another label, mostly `5R1`. This cuts off one side of both gaps and can change both spreads. The rule is the same for every coda, whoever made it, so the cut is in the same place for pooled and one-whale cells. It takes more from a wider group, and a pooled group can be wider. So it need not cancel in the matched comparison. Each case is therefore also run with codas removed when the shorter opening gap is not more than 1.25 times the longer closing gap. On the real codas we also use that cut in place of the label.

## Side checks, no part of the verdict

Each period alone. One date, whale or unit left out. Quartile range in place of SD. Codas with two names kept once. Rows as published, with twins. The 1.25 cut in place of the label.

A second program that shares no code with the first recounts the cells, the scores and the matched difference.

## What this cannot show

Names come from the catalogue. They were given partly from the sound, and wrong names would mix whales again. Marking errors are not measured here. A result says nothing about listeners or meaning.
