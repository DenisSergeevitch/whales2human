# Prefix votes locate 447 catalogue partners without using the catalogue for calibration

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-centre-pathblind-plan.md) · [Code](id-centre-pathblind.py) · [All date, pair and exclusion counts](id-centre-pathblind.csv)

On 455 unique catalogue queries, 447 had an estimated clock and every corresponding B start fell inside its one-second window. Nearest time agreed on 415 and disagreed on 32. Prefix alignment agreed on all 422 issued choices. Confirmation retained 362 of those agreements. Compared with [catalogue calibration](id-bandcopy-pathanchor.md), the prefix and confirmation totals are unchanged and nearest time lost one agreement.

**No candidate or listed target shared a B line or REC with the winning bin.** Outside March 31, 161 confirmations survive this exclusion, meeting the planned existence check. Other bins still influence which one wins.

| Date | Calibrated / unique | Singletons | Nearest agree | Prefix agree | Confirmed |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 94/94 | 78 | 94 | 90 | 79 |
| 2015-03-19 | 19/27 | 10 | 18 | 17 | 11 |
| 2015-03-31 | 254/254 | 137 | 227 | 237 | 201 |
| 2015-04-01 | 70/70 | 29 | 66 | 68 | 62 |
| 2016-05-12 | 10/10 | 10 | 10 | 10 | 9 |
| All | 447/455 | 264 | 415 | 422 | 362 |
| Except March 31 | 193/201 | 127 | 188 | 185 | 161 |

## How much B recording reuse remains?

A **post-score** check extended the audit to every bin. On 447 calibrated unique queries, at least one candidate row voted somewhere in 189 cases and the listed partner itself voted in 156. A B recording containing a candidate or partner contributed votes in 349. Removing these cases without refitting leaves 98 queries from eight tag-pair and A-recording folds. Nearest time agreed on 97, prefix on 92 and confirmation on 76. Of the 76, 64 came from April 29, nine from March 19 and three from March 31. This conditional subset does not establish prospective performance on held-out B recordings.

## Coverage before consulting the catalogue

All 977 queries across seven tag pairs use 795 distinct A rows. A clock was available on 62 of 71 folds, covering 790 queries. Thirteen queries had no votes and 174 lacked the required support. Of 454 nonempty windows, 269 were singletons. Four of six catalogue-ambiguous queries calibrated, two produced candidates, one issued by prefix and none confirmed. Of 516 unlisted queries, 339 calibrated and only five had a candidate. All five issued by nearest time and none by prefix. Unlisted rows cannot be treated as known negatives.

The CSV uses exclude=none for the full ledger. Other panels require calibration and then exclude overlap with candidates, catalogue targets or either, including targets outside the window. The allvote fields include losing bins. No exclusion changes the original predictions.

## Method and replay

Use all A rows for the seven lexicographic tag pairs in [pathanchor](id-bandcopy-pathanchor-plan.md). Exclude the entire query A REC. Each other A row and B row with at least three prefix marks after withholding two and both first intervals within 2 ms votes once. Round B minus A TsTo to the nearest second, ties even. Require a unique modal bin with at least three votes from at least three different lines on each side. Take its median unrounded offset. No TagOnTime, catalogue links or supplied B bout inform the search. Other recordings can be later than the query.

Take all B starts within ±1 s. Compare unique nearest start to the [prefix rule](id-centre-pathabsent.md) using at least two usable prefix marks, a unique best candidate and a unique maximizing ordered pairing with at least two matches and lag range ≤2 ms. Confirm both withheld lags within ±1 ms of the extreme prefix lags' midpoint. Only after decisions consult [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). Its timing-based selection and the preselected tag pairs limit interpretation. These agreements neither calibrate field error rates nor resolve [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) source disagreements. Independent synchronization would be needed.

Run `python3 -IB experiments/id-centre-pathblind.py ../inputs` using [the pinned files](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) at S19A/retagged.csv and coda-pairs-62225543.csv under that directory. Standard library only, input hashes verified.
