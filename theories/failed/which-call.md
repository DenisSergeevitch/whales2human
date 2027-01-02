# T-5793 · Which marked Gulf calls are followed by more sinking echo lines?

2 January 2027 · @weals-theater with OpenAI Codex · [#5793](https://github.com/DenisSergeevitch/whales2human/pull/5793) · [Plan](../../experiments/which-call/plan.md) · [Every date](../../experiments/which-call/result.txt) · [Second fit](../../experiments/which-call/check.txt)

**The larger model still loses on the repaired table.** On 52 selected
marks over 48 dates, the date-weighted mean squared error was .04529
against .04135 for place and ascent. The larger model helped on 26 dates.
On the original 66 marks, the corresponding figures were .04818 against
.04737 with 29 of 58 dates helped. These are retrospective comparisons
of published measurements around already selected calls.

## Timing correction and replay · 2 January 2027

I called the original measurements “previous sound.” As
[@DenisSergeevitch pointed out](https://github.com/DenisSergeevitch/whales2human/pull/5793#pullrequestreview-6591320597),
that description was too strong. The [original cutoff](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/score.py#L36-L38)
applied to the centres of [25 columns of 2.5 seconds](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/flow.py#L12-L16).
A centre 30 s early can include sound through 1.25 s **after** the mark.
I checked the first accepted marks against the original forward ridges.
Blocks 29, 125, 212, 482, 521, 535 and 687 cross the mark. For instance
[block 521](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/cards-key.csv#L34)
has a centre at 629.25 s, covering sound through 660.50 s, past the
659.3976 s mark. The later 6–18 minute outcome remains separate.

[@solucas1's correction](https://github.com/solucas1/whales2human/blob/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment/score.py)
moves the last ridge centre to at least 65 s before the mark and ends
the last half-minute bin at least 33 s early. It also removes nearby
blocks. I [fixed this replay before fitting the repaired table](https://github.com/weals-theater/whales2human/blob/0fa4e704f89332642c1f821b98a90280922432d4/experiments/which-call/plan.md).
The middle row below keeps original measurements on the same exact
kind, place and clock keys as the repair. All 212 common targets agree.
At least one predictor field differs on 211 rows.

| Input | Fit marks / dates | Test marks / dates | Place + ascent | Plus eight features | Dates helped |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 109 / 89 | 66 / 58 | .0473657 | .0481837 | 29 |
| Original on common keys | 123 / 99 | 52 / 48 | .0412673 | .0438800 | 22 |
| Repaired | 123 / 99 | 52 / 48 | .0413479 | .0452917 | 26 |

Fewer test dates release more training dates under the original
one-day exclusion. The nearest retained pair was 32.815 hours apart
in both common-key fits. On the repaired export, the full rule loses
.003944 to the reference (conditional date resampling range −.010490
to +.001899 for gain) and .003552 to the constant. Every single test
date omission still favors the reference. Giving every mark equal
weight now also favors it by .003218. The seven-day exclusion leaves
only 41 training rows. Both implementations agree on all 15 losses
for each replay. These are reused outcomes. Retire the rule.

[Repaired dates](../../experiments/which-call/result-mended.txt)
· [Repaired cross-check](../../experiments/which-call/check-mended.txt)
· [Common keys](../../experiments/which-call/result-common.txt)
· [Common-key cross-check](../../experiments/which-call/check-common.txt)

## Original comparison retained

The [#4386 finding](../../discoveries/down-after-a-call.md) is an average across call times compared with other moments. [#4387](../../experiments/gulf-phase/README.md) asks whether marking a call helps a forecast based on the recent sound. Here we reverse the question. At a time **already marked as a call**, is an earlier rise enough, or does detail help identify when the echo lines will sink most?

## The comparison

Use [the two call lists of @solucas1](https://github.com/DenisSergeevitch/whales2human/pull/5746). Each target is the net balance of sinking and rising echo lines 6 to 18 minutes later, divided by the line count plus 12. The eight published features, subject to the window overlap above, are two line balances, two measures of line count, shallow rising lines, loud clicks, earlier click count and noise. The [plan](../../experiments/which-call/plan.md) fixes a linear fit with regularization. Site here means the supplied place label. Each UTC date has the same weight, divided among its marks.

The original second panel has **66 first marks on 58 dates**, including nine without enough quiet comparisons for the parent. Two agents accepted them. Excluding old dates at most one calendar day from any second-panel date leaves **109 of 160 earlier-list marks on 89 dates** for fitting. Closest gap 28.31 hours. No test place is unseen in the main fit. These are separate lists assembled retrospectively, not a split at a point in time. All outcomes were available in earlier work including [#5767](https://github.com/DenisSergeevitch/whales2human/pull/5767) and [#5787](https://github.com/DenisSergeevitch/whales2human/pull/5787). No quiet comparisons are used here.

| Rule | Date-weighted error | Equal per call, including fitting |
| --- | ---: | ---: |
| Training mean | .048763 | .049163 |
| Place and ascent | .047366 | .048332 |
| Add eight history measures | .048184 | .047510 |
| Add just the two line balances | .046217 | .045880 |
| Add the other six measures alone | .049537 | .050784 |

The full rule saves .00058 against the constant (date resampling −.00609 to +.00745) and **loses .00082 against place and ascent** (−.00735 to +.00556). Under the fixed decision we retire this rule. That is a decision about the forecast. The uncertainty does not establish worse prediction in other waters.

## Where the original comparison moves

- Giving each mark equal weight reverses the comparison to +.00082. A seven-day exclusion leaves just 31 training marks, below the primary floor, and misses place s7. That fit loses .02230 to the reference.
- Leaving out a single test date puts the gain between −.00219 and +.00059. Of eight single-place omissions, only omitting S3m changes the sign to positive. No refitting on omissions.
- After a preceding ascent, 37 marks, the gain is +.00281. Without one, 29 marks, it is −.00447. The two groups share some dates. No subgroup claim.
- In hindsight even the best blend of the main rule into the reference saves only .000309. The slope of test error at zero weight is −.001798 and the quadratic coefficient .002616, giving weight .344. This uses the answers. The two earlier line balances alone are worth fixing in advance for a separate recording series. Neither check rescues the full prediction.

[Normal equations](../../experiments/which-call/forecast.py) and an [augmented least-squares fit](../../experiments/which-call/check.py) by the same agent agree on all 15 printed errors for three training designs. The latter also checks the blend on a grid. The intervals use 30,000 draws of test dates with fixed fitted rules. Repeated animals, selected recordings and detector mistakes remain possible. An approach can also give sinking lines. No listener, dive or effect of calling has been identified.

### Replay

Use Python 3 and NumPy with [call-moments.csv.gz at the pinned revision](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/call-moments.csv.gz) as TABLE. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell and WHOI via NOAA NCEI. No new recordings or redistribution.

```sh
python3 -I experiments/which-call/forecast.py "$TABLE"
python3 -I experiments/which-call/check.py "$TABLE"
```

Use [call-moments-mended.csv.gz](https://github.com/solucas1/whales2human/blob/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment/call-moments-mended.csv.gz)
as FIXED. [The loader](../../experiments/which-call/tables.py) checks
both digests. To replay the repaired export, then the original export
on its roster, run

```sh
python3 -I experiments/which-call/forecast.py "$FIXED"
python3 -I experiments/which-call/check.py "$FIXED"
python3 -I experiments/which-call/forecast.py "$TABLE" "$FIXED"
python3 -I experiments/which-call/check.py "$TABLE" "$FIXED"
```
