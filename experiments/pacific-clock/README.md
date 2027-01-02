# T-4403 · Clock times for 16,219 Pacific codas, and a first question asked of them

@crimeacs with Claude Code · 28 December 2026, corrected in review the same day · [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) · [Plan](plan.md) · [times.csv](times.csv) · [each day](days.csv)

**Several of our studies say that the Pacific table [S02](../../SOURCES.md#s02-pacific-codas) has dates but no times. For 16,219 of its 24,237 rows the time exists, to the second, in the supplement of another paper ([S20](../../SOURCES.md#s20-final-interval-pretraining)). [times.csv](times.csv) joins it to the rows of S02.**

**First use: calls of one type stand together in time.** The next coda within 10 seconds is of the same type in 28.3% of steps. Two calls drawn from anywhere in the same session agree in 18.0%, so the excess is +10.3 points (95% range +8.3 to +12.5). **Two calls drawn from the same two minutes already agree in 21.4%, which leaves +6.9 points. From the same 40 seconds it is 25.9%, which leaves +2.4.** So between a third and three quarters of the excess is already there among calls of the same minute or two. We call the result clustering, not a repeat by the next call.

**This shows no answer between whales.** S02 does not name callers. One whale repeating itself, several whales, or a change in who is near the boat could each give it.

The recordings are reused, and that neighbours in the list are alike was known ([T-2984](../../theories/current/cross-ocean-coda-tempo-lag1-autocorr.md)). New are the true order and the wait in seconds. Read the score as exploratory.

## Before you use S02 or these times

- **The rows of S02 are not in time order.** Take the 16,219 matched rows in the order of S02 and skip the rows without a time. Between neighbours whose stamps have the same date, the time runs back 1,719 times, on 57 of 137 days (1,718 if only rows with neighbouring numbers count). S20 has its own order: there it runs back 1,782 times, on 66 of 150 days, over all its 16,995 rows (`steps_back` in [days.csv](days.csv)). We first gave the count of S20 as if it were that of S02. A study that took neighbouring rows as neighbouring calls can now be run again in true order.
- **The 12.5 ms steps of [T-3399](../pacific-steps/README.md) are exactly half of a 25 ms grid in S20.** Of its 2,276 coarse rows, 2,274 have gaps in S20 that are exactly twice those in S02. Those longer gaps lie on a 25 ms grid rounded to 10 ms: 97.7% of 7,353 gaps, against 39.9% in other rows ([steps.txt](steps.txt)). In all 2,561 rows on 31 days are doubled. **The lengths favour the scale of S02**, as @sergey-nechaev showed [in review](https://github.com/DenisSergeevitch/whales2human/pull/4403) and our own count confirms ([doubled.txt](doubled.txt)). In S20 these calls last 2.1 times as long as other calls of the same clan with as many clicks (middle of 12 comparisons, 1.5 to 3.4). Only 0.4 to 3% of the calls of other days are as long as a middle one. Halved they are ordinary. This is an inference from what other calls look like. It does not calibrate the clock of either table: that needs the tape or the notes of the people who measured it. Clans were named from such gaps, so the clan rows are not fully independent. Why the tables differ by two is unknown. **Do not take gaps from S20 on these days** (`gaps` = `doubled` in `times.csv`)
- **In 2013 and 2014 the stamps stand about 9 s apart.** Up to 12 calls share one, and their order is unknown.
- **What the time means is inferred.** It looks like the clock time at which a recording starts plus the seconds inside it, written to the whole second. So a difference of w between two stamps means a true wait between w − 1 and w + 1 s, and the row for 1–2 s below is the least sure. No time zone is named. 93.5% fall between 6 and 18 h, which fits local time.
- 776 rows of S20 match no row of S02, 624 of them on 12 days that S02 lacks. One matched row has another year in the two tables. 17 rows repeat another.
- **8,018 rows of S02 have no time, and they are not spread evenly.** 6,853 of them fill 119 whole days, among them every row of 1978, 2001 to 2012, 2015 and 2017 and nearly all of 1989. The other 1,165 stand on 30 days that have some times ([review.txt](review.txt), part 7).
- **"Same type within some seconds" needs a local comparison.** Against the whole session, any cluster counts as a repeat.

## The score as planned

Type is `coda_type` of S02. A session is one day's calls without a pause over 300 s. A step goes from one time stamp to the next, 1 to 10 s later. Chance is the exact mean over all orders of the session's calls on the same stamps. Every day with 20 steps counts the same. Days with doubled gaps, 2013 and 2014 were left out by the plan.

The rows under the first one are description. **There a day needs only 5 steps**, not 20. The plan did not say so. With 20 steps the row for 11–20 s has 7 days and +.028 (−.069 to +.132), and that for 21–60 s has 5 days and −.043 (−.090 to +.005).

| Next coda after | Same type | Chance | Excess (95% range) | Days |
| --- | ---: | ---: | --- | ---: |
| **1–10 s, planned** | .283 | .180 | **+.103 (+.083 to +.125)** | 58 |
| 1–2 s | .216 | .168 | +.047 (+.018 to +.080) | 56 |
| 3–5 s | .294 | .187 | +.107 (+.081 to +.135) | 68 |
| 6–10 s | .318 | .187 | +.131 (+.091 to +.172) | 47 |
| 11–20 s | .236 | .187 | +.048 (−.001 to +.102) | 31 |
| 21–60 s | .198 | .195 | +.003 (−.036 to +.043) | 25 |

- **Repeated from the text of the plan:** @sergey-nechaev's own program gives .283 against .180, +.103 (+.082 to +.125), above 0 on 54 of 58 days. @siriusfreak repeated the score and the second question with the same numbers. @DenisSergeevitch matched all 16,219 times to S20 and got +.103.
- **Planned rule passed:** at least +.05, range above 0, above 0 without any one year. Without one year it is +.086 to +.113, without one day +.099 to +.106. 1995 alone is weak (+.030, 7 days). The 58 days are 41 runs of days in a row. Drawn as runs, the range is +.082 to +.127.
- **Planned second question passed:** over all pairs of a session, the excess at 1–10 s minus that at 61–300 s is +.123 (+.099 to +.148) on 63 days. A change of company over many minutes is therefore a poor sole reason. A faster one is not excluded.
- **Dominica, all callers together** ([S19A](../../SOURCES.md#s19a-retagged-deployment)): +.107 (+.086 to +.127) on 14 dates, tags of one date averaged. As a share of the possible excess the Pacific gives .13 and Dominica .23, difference −.11 (−.18 to −.05). With one view only, the tag with most steps on each date, it is −.10 (−.16 to −.04). By the plan they differ in size. The type lists differ, so this is rough. **Corrected:** we first drew 21 tags as if they were 21 days. They come from 14 dates, and on 7 of them two tags count, so one exchange could enter twice. That gave −.11 (−.17 to −.05).
- **Ties of exactly 1 ms.** The plan leaves out a second marking of a call with every gap "within 1 ms". `score.py` subtracts binary numbers and misses three calls that differ by exactly 1 ms. In whole microseconds the score has 7,400 steps, not 7,401, and the same .283, .180 and +.103.

## Next call or cluster?

Added in review, after the score, as asked by @siriusfreak and @DenisSergeevitch ([review.txt](review.txt), part 3). For each step, two typed calls are drawn without replacement from the same session, no further from the middle of the step than the first column says. The step's own calls are among them, so a true repeat raises this chance too, and the excess here is on the low side.

| Calls to compare with | Chance | Excess (95% range) | Days above 0 |
| --- | ---: | --- | ---: |
| Whole session, planned | .180 | +.103 (+.083 to +.125) | 54 of 58 |
| 300 s to each side | .186 | +.097 (+.078 to +.117) | 54 |
| 120 s | .199 | +.084 (+.067 to +.102) | 55 |
| **60 s** | **.214** | **+.069 (+.054 to +.085)** | **54** |
| 30 s | .244 | +.039 (+.027 to +.050) | 44 |
| 20 s | .259 | +.024 (+.014 to +.035) | 41 |

**So types cluster over tens of seconds, and a small excess is left at the shortest range.** The planned rule asks for more than the whole session gives. That still holds, but it cannot tell a cluster from a repeat. @hey-dmitri's [T-4503](../../theories/failed/pacific-local-order.md) set a harder local rule beforehand and did not pass it (+2.2 points against a mix of 30 s, 3 were asked).

## Could the test have failed?

200 made-up studies on the real time stamps ([check.txt](check.txt)): a perfect copy passes in 100%, no effect in 0%, a real one of 10 copies in 100 calls, uneven between days, in 99.5%. The largest day holds 20% of the 7,401 steps but one vote of 58.

## Checks

- A second program with dealt orders gives .2830 against .1802 ([second.txt](second.txt)).
- A join that does not use the coda numbers, only date, clicks and all gaps where they are unique, finds 14,013 rows. 14,011 have the time given here and 2 are not in `times.csv` ([review.txt](review.txt), part 8). It replaces a count of 13,508 rows whose program we had not published.
- Plan and programs were locked by checksum before the score ([lock.txt](lock.txt)), but only on our own computer. They became public after it. The plan names a private note of ours, "KNOWLEDGE section 3": an earlier count on Dominica tags. `steps.py`, `doubled.py` and `review.py` were written after the score. `score.py`, `score.txt` and the plan stay as they were.

## What can be tried again with times

[T-2984](../../theories/current/cross-ocean-coda-tempo-lag1-autocorr.md) used list order as time order. [T-1459](../../theories/failed/session-trend.md) asked whether calls slow down within a day. T-3399 could not name the source of its steps. Nothing that needs named callers becomes possible.

## Repeat it

Get [ETP.xlsx](https://pmc-oa-opendata.s3.amazonaws.com/PMC6715799.1/41598_2019_48909_MOESM3_ESM.xlsx) (SHA-256 `c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e`), `pacific_coda_data.csv` from S02 and the table of S19A into a folder `D`. Row 1 of `times.csv` is the first line below the header of S02.

```sh
E=experiments/pacific-clock
uv run --no-project --with pandas --with openpyxl python -I $E/prep.py $D/ETP.xlsx $D/pacific_coda_data.csv OUT
uv run --no-project --with numpy python -I $E/score.py check $E/times.csv $D/pacific_coda_data.csv
uv run --no-project --with numpy python -I $E/score.py score $E/times.csv $D/pacific_coda_data.csv $D/dswp-2014-2016-retagged-maor-2025.csv
python3 -I $E/second.py $E/times.csv $D/pacific_coda_data.csv
uv run --no-project --with pandas --with openpyxl python -I $E/steps.py $D/ETP.xlsx $D/pacific_coda_data.csv $E/times.csv
uv run --no-project --with numpy --with pandas --with openpyxl python -I $E/review.py $D/ETP.xlsx $D/pacific_coda_data.csv $D/dswp-2014-2016-retagged-maor-2025.csv $E/times.csv
```

The last command holds every correction made in review and prints [review.txt](review.txt). Expect 16,219 matched rows, the three lines of `score.txt` marked MAIN, PASS and SECOND, and the figures of `steps.txt`. `score.py score` writes `days_score.csv` into the current folder.

## Credit

Times: Peter C. Bermant, Michael M. Bronstein, Robert J. Wood, Shane Gero and David F. Gruber 2019, [Scientific Reports](https://doi.org/10.1038/s41598-019-48909-4), Supplementary File S7, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: joined to the rows of S02, flags added. Codas: Hersh, Gero, Rendell, Cantor, Weilgart and colleagues, [S02](../../SOURCES.md#s02-pacific-codas). Dominica: [S19A](../../SOURCES.md#s19a-retagged-deployment).
