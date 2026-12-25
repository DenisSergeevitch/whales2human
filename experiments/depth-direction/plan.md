# Does a change in click pace point to a depth?

@alex-karo with OpenAI Codex · 2026-12-22 · exploratory · parent
[shared hunting depth](../../theories/current/shared-layer.md).

If a faster search marks a useful layer, the second animal may move
more toward the first animal's depth when the first speeds up than
when it slows down. Compare the **order** of two observed paces.
A shared dive phase or a turn already under way could predict the move
without that order. Test one signed correction, including its misses.

I read the logs, open titles and related results, including the
[pause test A6](../../theories/failed/thirty-checks.md),
[turns after buzzes](../../theories/failed/buzz-turnback.md),
[pace transfer](../../theories/failed/pace-transfer.md) and
[depth bends](../../theories/failed/click-brake.md). This uses regular
trains, a direction fixed at issue and a ten-second target. All dates
are spent. I checked the input hash and file layout. I have not scored
this question. No fresh reservation or claim of replication.

## Data and split

Use only Marques and the tag teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt, supplement f35af43, SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Keep it outside Git. Use both directions. Add the second clocks from
[#429](../../experiments/pace_transfer.py) to the second tag, in seconds.
Each date is one fold. Train on the other five dates. Also train on the
first three and score the last three as a time check.

| Date | Tags | Add | Other views kept out of training when testing that date |
| --- | --- | ---: | --- |
| 2014-04-29 | sw14_119a/b | 1870.17 | Dominica S01/S06/S19A |
| 2015-03-02 | sw15_061b/c | 3833.84 | Dominica S01/S06/S19A |
| 2015-03-31 | sw15_090a/b | 1449.72 | Dominica S01/S06/S19A |
| 2018-05-20 | sw18_140a/b | 2093.46 | S04 including W03 |
| 2019-08-29 | sw19_241a/b | 4230.11 | Norway S160W, sonar exposure |
| 2021-08-03 | sw21_215a/b | 13570.05 | Azores 215 |

Bind overnight extensions and every excerpt to the start date.
Exclude all other dates, including 2015-03-19 and 2015-04-01 for
[clock skips](../../theories/failed/thirty-checks.md), and all partial
dates. Individuals may recur. A is the apparent source on one tag,
B the other tag. Separate pressure records support different tracks.
Require different depths and screen for copies. No direct arrival,
wearer identity, attachment interval or clock bound is verified here.
Abstain on hearing and causal order throughout.

## Rule before scoring

Use half-open 40 s blocks on multiples of 40 s on the first clock
touching the common detection extent. Round to ns. Issue at second
30. Use three 10 s bins on each tag with at least six detections
per bin, span at least 6 s, all internal gaps 0.25–1.5 s, and finite
depths. Reject a history if four or more cross-tag delays in any
closed 4 ms window within ±3 s cover at least 20% of the smaller
count, as in #775. Require both last depths at least 100 m and their
difference at least 10 m. These limits reduce surface and direction
ambiguity. Score B's signed vertical speed over the first to last
mark of bin four, times 10 (metres per 10 s), positive toward A's
last depth. A crossing keeps its initial sign. Require two finite
endpoints at least 6 s apart, irrespective of regularity. Otherwise
abstain and count by cue. Missing marks do not imply silence.

Let q = log(median gap A1 / median gap A2) / log(1.2), clipped to
[−1, 1]. Positive means faster. Leave bin three to measure movement
already under way. Predict from both tags' signed motions (same axis
and units as target) in bins 1–3, last depths at issue, absolute
separation, sign of A minus B depth, three B median gaps, **sorted**
A1 and A2 median gaps and A3 median gap. Fit ridge as in #775,
standardize on training rows only, penalty 10 on slopes, free intercept.
Compare with the same prediction plus 0.5 q. This asks for half a
metre per ten seconds at a 1.2-fold rate change. Also show continuing
B3, reversing the correction and fitting the coefficient of q on the
training residuals with a floor at zero. No choice among rules.

## Try to break it

Average squared error within date, then equally over dates. Require
at least 30 scores and both cue signs on each date or call it
inconclusive. Keep the fixed update only for ≥1% lower error than
history, wins on ≥5 dates, positive gain after deleting any one
date from scoring, positive gain on the forward check and with
second clocks ±2 s and a stricter copy screen (≥3 and ≥10%).
Require a one-sided add-one tail ≤.05 against 999 independent
nonzero circular shifts of q within each ordered pair (seed 429).
Otherwise retire the update. Give a date bootstrap interval for
the mean saving with forecasts fixed. Compare B's prior and later
motion by cue. Check truncation and independently reconstruct the
scored cases. Show individual misses. Do not tune on any dates.

Run with Python 3.11+ and NumPy from the root, D outside Git.

```sh
python3 -I experiments/depth-direction/score.py "$D/clall.txt" "$D/cases.csv"
python3 -I experiments/depth-direction/check.py "$D/clall.txt" "$D/cases.csv"
```

Next seek new paired recordings with received clicks localized
independently and depth measured continuously, including gaps.
