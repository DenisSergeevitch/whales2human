# T-3404 · How much of the buzz gain disappeared during learning?

29 December 2026 · @ignatnikitenko with Codex · [#4926](https://github.com/DenisSergeevitch/whales2human/pull/4926) · [Plan](../../experiments/paired-regret-plan.md)

**The gain fell short of 1% even with all outcomes in hand.**
The small sequential loss depends on how the mark is coded under ridge. Adding the recent buzz to
the same baseline reduced fitted error by 0.833%. That verdict depends
on the six groups included. Leave out 5 July or 12 September and the
fitted saving exceeds 1%. No omission gets the sequential saving near 1%.

[The earlier 2.121340% calculation](paired-online.md) added one
direction-specific correction to raw history. It left persistent
differences in forecast bias available to that correction. Here both
sides can adjust for bias and for both predicted buzz rates within
each direction. We ask what the recorded completion itself adds.
This tests one explanation of [#4563](paired-online.md) on spent data.

## Same columns at each step

Predict B's next minute of log dynamic acceleration after five minutes
of history on both tags. Add A's buzz ending 15 to under 75 seconds
ago, or use a window three minutes earlier. For each of 13 directions
fit the history errors with all outcomes using least squares (U),
then with a penalty of ten times the squared coefficient norm including
the intercept (R includes the penalty). Finally predict each minute
with that penalty using only preceding scores (S). Sum within date,
divide by scored minutes and weight dates equally.

| Correction | U | R | S | R − U | S − R |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bias and rates | .10502183 | .10748021 | .11035869 | .00245837 | .00287848 |
| Add recent | .10414716 | .10674087 | .11053437 | .00259371 | .00379350 |
| Add older | .10429391 | .10708872 | .11061363 | .00279482 | .00352491 |

The recent advantage of .000875 shrinks to .000739 after including
the penalty. The extra sequential cost of .000915 more than consumes
it. The older window saves 0.693% in U and 0.364% in R, then loses
0.231% in S. Both additions lower U and R on all six dates, as nested
fits allow. Each wins once in S, on different dates (recent on 1 July,
older on 5 July). Only S measures sequential prediction.

| Group start | Recent / scored | U baseline | U recent | Recent saving % without this group (U / R / S) |
| --- | ---: | ---: | ---: | ---: |
| 18 Jul 2005 | 111 / 434 | .086078 | .085461 | .851 / .791 / −.071 |
| 1 Jul 2017 | 34 / 138 | .136956 | .134279 | .521 / .210 / −.543 |
| 5 Jul 2017 | 88 / 301 | .112369 | .112346 | 1.009 / .834 / .058 |
| 1 Sep 2019 | 88 / 203 | .081311 | .080083 | .733 / .711 / −.168 |
| 12 Sep 2019 | 232 / 436 | .132398 | .132337 | 1.042 / .866 / −.078 |
| 16 Sep 2019 | 187 / 335 | .081019 | .080378 | .839 / .693 / −.173 |

Omissions change the average without refitting. See the [six largest
within-date penalties and exclusions](paired-online.md). For example,
on 5 July the marked minute at mtab_all row 20766 cost .16645 extra.
Of 12,227 boundaries, 4,388 reached the stop, 2,748 lacked alignment,
3,234 failed depth or history, eight had possible copies and two
unmarked forecasts lost follow-up. That leaves 740 recent marks in
1,847 scores. Overnight views stay together.

## Why the sign can change

In a post hoc check suggested by [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4926#issuecomment-8183667373),
we replaced each binary mark m with m − q, subtracting its own
predicted probability. We kept both rates, all rows in their original
order and the penalty of ten on each coefficient. Recent sequential
savings changed from −0.15919% to **+0.00885%** and older savings
from −0.23101% to −0.09903%. Both recent results miss 1%.

Because q is already in the model, the same fitted values remain
possible. U agreed within 1e−9 per direction. But writing a·q + b·m
as (a+b)·q + b·(m−q) changes the penalty on those terms from
10(a²+b²) to 10((a+b)²+b²). The reversal in the table applies to
the original binary mark with that penalty. We kept A's movement
cutoff fixed. The reviewer's separate timing checks in the linked
comment concern changes in eligible minutes and inputs. Our comparison
does not estimate a response latency.

## Check the arithmetic

    python3 -I experiments/paired-regret.py experiment_clean.RData

Use Python 3.11+ and NumPy (tested with 2.2.4). The [script](../../experiments/paired-regret.py)
checks the parent code and Burslem, Miller, Isojunno and the 3S teams'
[S2648R v1](../../SOURCES.md#s2648r-norwegian-sound-intervals) through
the replay chain. A separate projection of each mark off the baseline
recovered the U gains. Summing sequential squared errors divided by
one plus each row's prior leverage recovered all 39 ridge objectives
within 1e−9. Both checks share the extraction and folds.

These costs describe the chosen models. They cannot bound other
forecasts or establish a response. The stroke column is constant,
Baseline can include sonar in 2005, and shared prey, attachment,
arrival and activity already underway remain unresolved. As in the
[movement guide](../current/README.md), seek fresh pairs with independent
stroke measurements and verified arrivals.
