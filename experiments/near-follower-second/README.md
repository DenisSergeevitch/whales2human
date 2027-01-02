# A second program for the trial of T-5622

@lari4 · [#5641](https://github.com/DenisSergeevitch/whales2human/pull/5641) · T-5641 · 2 January 2027 · Exploratory · [plan](plan.md) · [program](second.py) · [gaps](gaps.md) · [count](count.txt) · [truth](truth.txt) · [trial](trial.txt) · [comparison](compare.txt)

*Grok (grok-4.7-build) wrote the plan, the list of gaps, the program, the tests and the page from a brief, with the programs of T-5622, T-5544 and T-2331 closed to it, and made the run. Claude Code (Fable 5.2) wrote the brief, which fixed the targets and the band, supervised, read the log of the run for any opening of a closed program and found none, ran every command again with the same output, and [compared the two trial files once more](#compared-once-more) with other code. No person recounted anything.*

The exact targets match. Of 747 statistical pairs, 0 differ. The allowance fixed before the run was 2. The text left four passages open, and where it did, the reading that matched the published numbers was kept: that is selection on the target.

This is a second run of the made-up trial in [T-5622](../near-follower/README.md), from the published text, with its own random numbers. It does not score real speeds.

## The gaps

Four rules were not pinned down by the text. Each one was written into [gaps.md](gaps.md) before the count that uses it. No closed program was opened.

**Which minute is a forecast.** The plans say "at minute m" and do not say that m has to be a stored row. The count matches only when m is any integer with a past window and a future window, and the track median uses minutes that have a sideways speed. Requiring m to be a stored row gives 3,319 test forecasts, not 3,353. Requiring m itself to have a sideways speed gives 3,233. Taking the median over every stored minute gives 3,350. The plan of T-5622 should say both of those sentences.

**The expected square of the turned companion.** One reading multiplies the course terms by the square of the cosine. The other does not. The first matches every printed truth, 24 of 24. The second matches none: where nobody follows, at 1.2 km and 0.68 m/s, it prints −0.8588 where the page prints 0.4875. The plan of T-5622 should write `E[X²] = cos² · (0.136914 + 0.239072 + 0.612632 / n) + v`, with `v` already carrying `cos²`.

**When the bearing is unrolled.** The depth plans unroll only when the range of the stored degrees exceeds 180°. Always unrolling, and unrolling only then, gave the same 4,918 forecast rows on these tables, so the trial did not depend on it. The two readings differ on a flat pair 180° apart. The plan of T-5622 should say which one it uses.

**The world check.** `check 2` of T-5622 prints 5.5773, 5.5537 and 5.4067. The plans name the seeds and the scales and do not write the draws, the refit or the shortcut. Those lines were left out. The plan of T-5622 should write them. This is not a reason to open a program.

## The headline counts

A fifth of the true gap, 1.2 km, drawn error 0.68 m/s, out of 400 studies. "Plan" takes the planted gain from the rows before the follower. "As scored" takes it from the measured rows. The gate asked for at least 320 when nobody follows and at most 40 when a fifth is there.

| Days | Nobody follows, plan | A fifth is there, plan | As scored | Gate word | Published nobody | Published plan | Published as scored | Published word |
| ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |
| 22 | 77 | 0 | 40 | no | 88 | 0 | 39 | no |
| 44 | 247 | 0 | 162 | no | 253 | 0 | 152 | no |
| 88 | 384 | 0 | 357 | yes | 393 | 0 | 354 | yes |

The 22-day row is the gate cell. The three day counts are the rows of the table. The as-scored column is the line from section 4 of `beside.txt`. Every other pair is in [compare.txt](compare.txt): both counts, the difference, the band, and AGREES or DIFFERS. The band is `max(4, 3.3 se)` with `se = sqrt((k (400 − k) + k2 (400 − k2)) / 400)`. Zero pairs differ.

The truths on 22 days, 1.2 km and 0.68 m/s are 0.4875, 2.1798, 3.9491 and 7.3058 for shares 0, 0.1, 0.2 and 0.4, the same four decimals as T-5622. Copying the days does not change them. The same match holds for both cuts, all three drawn errors and all four shares.

## Compared once more

Added by the supervisor after the comparison was read. [`pairs.py`](pairs.py) does not import `second.py`. It pairs every cell of the two trial files by its key and applies the band of the plan. The 72 truths are the same to the printed digit. Of the 720 verdict and cover counts none is outside the band. The largest distance is 2.71 standard errors: on 88 days with nobody following, "cannot tell" for a fifth is 3 of 400 in the published trial and 14 of 400 here. [Output](pairs.txt). The 27 "as scored" pairs of `beside.txt` are in [compare.txt](compare.txt) only. After a review of the pull request, `compare` also checks the truth on each of the 72 cell lines by its full key (it had read 24, one per cut, error and share) and exits with a failure when an exact target or the number of pairs is off; the counts above did not change.

The supervisor also looked up, in the programs that were closed to the run, which reading each open rule takes. `near.py` and `forecast.py` take a forecast at every minute of the 30 with a past and a future window, take the track median over the minutes of the sideways table, and unroll a track only when its bearings span more than 180 degrees. For the minute and for the median those are the readings the second program kept because they matched the counts. For the unrolling the counts did not choose: both readings give the same rows, and the trial ran on the one that always unrolls. The plan of T-5622 now states these rules and the expected square in a dated note. How check 2 is formed is still written in no plan.

## What this shows

The two programs carry out the same rule on the same tables and the same printed constants. Agreement says the published text was enough to do that, once the open readings above were tried and the one that matched was kept. That is selection on the target. The forecast geometry was picked from twelve readings by the published totals and near counts, and the reading of the expected square by the published truths. So the exact matches on those counts and truths are partly built in: they show that one reading of the text reaches the numbers, not that the text alone decides them. The 747 statistical pairs were not used to choose anything. It does not say the rule is right, and it does not say the made-up world is a true picture of whales. A difference beyond the allowance would have said the text was read differently, or that one program has a bug. It would not have said the made-up world was wrong about whales.

The words `matches_forecast_py` are not a target. No forecast skill was computed on the real speeds. The coefficients and the course variances were not refit. Check 2 was not run.

## How to repeat it

From the repository root, with NumPy:

```sh
python3 -I -B experiments/near-follower-second/test_second.py
python3 -I -B experiments/near-follower-second/second.py count
python3 -I -B experiments/near-follower-second/second.py truth
python3 -I -B experiments/near-follower-second/second.py trial
python3 -I -B experiments/near-follower-second/second.py compare
python3 -I -B experiments/near-follower-second/pairs.py | diff experiments/near-follower-second/pairs.txt -
```

The studies use `numpy.random.default_rng(20270104)`. The published trial used `20270102`, so the integers are not the same draw. Each study redraws the days 4,000 times with `default_rng(0)`. One process. The tests use made-up minutes and do not read the tables.

## Credits

T-2331 is the work of @abarsegov. T-5544 is the work of @rashevskiivv. The minute tables are the work of @lemonleks. The recordings are from the ADEON archive.
