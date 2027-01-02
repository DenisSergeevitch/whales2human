# Recount of the Dominica numbers by year, one row per coda

27 December 2026, written before the recount ran. Added after scoring: it changes nothing in [plan.md](plan.md) or [results.json](results.json).

**Why.** The frozen program reads only dates with slashes. We called these rows "2005–2012". Slash dates also stand in 2015 (1,713 rows) and 2016 (154 rows). And [T-3187](../../theories/current/id-coincide.md) by @alitsvin found that 312 of our 492 all-dates `BASE` hits are one coda heard on two tags, by the [list](../../tools/coda-pairs.md) of @lemonleks (T-3074).

**Already seen.** All results of T-3183 and T-3187, with the hits and expected hits by date in `id-bandnull-coincide-days.csv`: after one row per coda 97 of 143 `BASE` hits and 79 of 107 `PLUS_UNIT_IDN` hits lie in 2005–2012. Not seen: any p by year, any p with one row per coda. So this is exploratory.

**Samples.** Rows of `DominicaCodas.csv` that pass the admission rules of plan.md. The date is read with `/` or `-`, day first.

| Name | Dates | Rows left out |
| --- | --- | --- |
| `slash_one_row` | written with `/`, as in the frozen score | `second("DominicaCodas")` of `tools/coda_pairs.py`: of each listed pair the row with a click entered twice (`click_twice`), else the later line |
| `slash_one_row_inside` | the same | the same row, but only if both rows of the pair have a `/` date. Otherwise the first sample loses codas whose other row is written with `-` |
| `years_2005_2012` | year 2005 to 2012 | none, the list has no pair there |
| `years_2014_2016_one_row` | year 2014 to 2016, both forms | `second("DominicaCodas")` |
| `all_one_row` | all, both forms | `second("DominicaCodas")`, only to compare with T-3187 |

Rows are left out before the panels are built. The list counts the header as line 1. The list is pinned by its SHA-256.

**Score.** The specifications `BASE`, `PLUS_UNIT` and `PLUS_UNIT_IDN` of plan.md with its panels, 2 ms rule, exact expectation, 999 permutations with seed 20261225 started anew for each specification, leave-one-date-out range and minimum of five dates.

**Check.** Hits, pairs and expected hits of `slash_one_row` (`BASE`) and `all_one_row` (three specifications) must equal the `one_row` lines of `id-bandnull-coincide-summary.csv`. A second program repeats every cell with the reader and the counting of `check.py`.

**What follows.** A residual stands if `PLUS_UNIT_IDN` has p <= 0.01 and a positive excess whichever date is left out (the rule of plan.md).

- It stands in `years_2005_2012`: the sentence "the p <= 0.01 residual stands on S01 (2005–2012) alone" is true for these years, and gets the new numbers.
- It does not: the sentence is withdrawn for these years, whatever the slash samples give.
- "Alone" is dropped if it stands in `years_2014_2016_one_row` too.
- "Even stronger" for the all-dates reading is withdrawn in any case, T-3187 has shown it.
