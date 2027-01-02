# A silence after one cue in five: twelve of twelve comparisons find it at 29 encounters and none at 7, in the world that keeps the clock

@lari4 · [#5645](https://github.com/DenisSergeevitch/whales2human/pull/5645) · T-5645 · 2 January 2027 · Exploratory. [Plan](plan.md), written before the program. [Program](plants.py). [Tests of the program](test_plants.py). [Tests of the tables](test_table.py). [Checks](checks.txt). [Output](plant.txt). [Tables](tables.md), printed by [table.py](table.py) from those two files. The tables on this page are that print, except the table of drops under "Thinning", whose last two columns are the difference of the two shares beside them and the class `plant.txt` prints for the pair. This page cannot move the progress bar.

*Grok (grok-4.7-build) wrote the plan with its predictions, the program, the tests, the tables and this page, in two sessions from two briefs. Claude Code (Fable 5.2) wrote the briefs, which fixed the cells, the cut, the gate, the checks and what would be read; made the full run between the two sessions, on 12 and on 7 processes with the same bytes; read the logs of both sessions (no cell run outside the smoke, no push, no network); and [read the output once more](#read-once-more) with other code. No person recounted anything.*

**The question is how often each comparison finds a silence that was planted on these records.** The silence deletes the buzzes in the 120 s after a cue. The cues are strangers, from the 29 encounters and 44 tags of [T-5605](../../tools/tag-onset-bench.md). The count is the nearer side. Each comparison is held to a cut that keeps the false alarms at or under 5% in the same made-up world, at 7 encounters and at 29. The other question is whether thinning the cues to one per run changes that honest share. No whale is tested.

**In the headline cell, 12 of the 12 comparisons find the silence. In the twin, 0 of the 12 do.** The headline cell is W0, 29 encounters, one cue in five, cues as they are. The honest shares run from `Oh` at 894 of 1,000 to `Mp` at 989 of 1,000. The twin is the same world and the same silence at 7 encounters. Its honest shares run from `Rf` at 345 of 1,000 to `Mp` at 506 of 1,000. Thinning the headline cell to one cue per run lowers every honest share, by 168 to 344 of 1,000. Only `Mp` still finds the silence, at 821 of 1,000. On that unthinned cell the drop from the nominal share at .05 to the honest share is 68 studies for `Me`, 55 for `Mr` and 7 for `Mp`. `Ta`, `Tn`, `S2`, `S20` and `Rf` drop by 13 to 36 studies.

**Three predictions are wrong.** `Oh` was expected not to find the silence in the headline cell. It finds it, at 894 of 1,000. `Mp` was expected to lose more there, nominal at .05 minus honest, than `Ta`, `Tn`, `S2`, `S20` and `Rf`. `Mp` loses 7 studies. Each of those five loses from 13 to 36. `Me` loses 68 and `Mr` loses 55, so those two come out as written. Of the twelve pairs at size 7 and the twelve at size 29, on W0 and one cue in five, both sets are 12 of 12 thinned-lower. Size 7 does not separate more of them.

**An honest share is a simulation estimate, not a power an analyst has.** It is not an upper bound either, as the first version of this page said ([corrected after a review](#corrected-after-a-review)). The cut is taken from the null studies of the same made-up world. An analyst of real tags does not know that world and cannot pick the cut. The plant is made-up. The listeners and the cues are strangers. No real pair is scored.

A comparison finds the silence when its honest share is at least 800 of the 1,000 planted studies. A missing honest share does not find it. The mark `not-a-power` sits on a nominal share at .05 whose null has its lower 95% Wilson limit above 5%. That nominal share is not a power. The find rule reads the honest share of the same line.

## What was run

Sixteen planted cells. Two made-up worlds, W0 and W1. Two sizes, 7 and 29 encounters. Two silences, one cue in five and one cue in two. Two cue lists, the cues as they are and the cues thinned at 240 s. Each cell is 1,000 studies and 200 chance sets. The seeds are T-5605's silence seeds. The headline cell is seeds 102000 to 102999. The twin is seeds 100000 to 100999. The null of a cell is 2,000 studies of the same world, size and cue list. Gap 120 s is not a cell. An early end of a hunt is not a cell. The click score is not a result.

Check A matched 180 of 180 published null lines from [T-5632](../tag-bench-runs/README.md), the file `experiments/tag-bench-runs/output.txt`. The gate then passed 8 of 8 nearer-side rates of `Rf` at .05, Wilson interval at z = 2.734. That gate was a stated condition on eight rates T-5632 had already printed. It was chosen after those counts were seen. It is not a surprise. The rate that failed T-5632 is W1, 29 encounters, gap 120 s, the plan's count, 79 of 2,000, as printed in `experiments/tag-bench-runs/README.md`. That rate is no cell here. Check B matched 208 of 208 published plant lines from T-5605, the file `experiments/tag-onset-bench/output.txt`: the eight unthinned silence cells, both scores, the plan's count. The thinned cells are not in that file, and check B does not ask for them.

The eight gate rates, from `checks.txt`, are the eight printed rates:

| World | Size | Cue list | Rf at .05 | Wilson, z = 2.734 |
| --- | ---: | --- | --- | --- |
| W0 | 7 | as they are | 109/2000 | 4.2208-7.0109 |
| W0 | 29 | as they are | 105/2000 | 4.0455-6.7877 |
| W1 | 7 | as they are | 83/2000 | 3.0918-5.5496 |
| W1 | 29 | as they are | 90/2000 | 3.3931-5.9457 |
| W0 | 7 | thinned at 240 s | 98/2000 | 3.7400-6.3958 |
| W0 | 29 | thinned at 240 s | 94/2000 | 3.5663-6.1711 |
| W1 | 7 | thinned at 240 s | 109/2000 | 4.2208-7.0109 |
| W1 | 29 | thinned at 240 s | 88/2000 | 3.3068-5.8327 |

The supervisor ran the committed full command at commit `fbc3e3be80`, `plants.py --jobs 12` and again `plants.py --jobs 7`. The two runs wrote the same bytes. The run on 12 processes took a few minutes. No cell was run again after that. The planted headers print a mean of 5066.8 cues in the headline cell and 814.0 after thinning, and 1233.7 and 197.2 in the twin. The plan's 5091.1 and 812.9, and 1226.0 and 196.9, are the null-study means on [T-5632's page](../tag-bench-runs/README.md). They are a different set of studies. They were not a prediction about these headers.

## The headline cell and the twin

W0, one cue in five, cues as they are. Finds means an honest share of at least 800 of 1,000.

| Comparison | Null at .05 | Nominal at .05 | Honest share | Cut | Finds |
| --- | --- | --- | --- | --- | --- |
| Ta | 121/2000 too-generous | 947/1000 not-a-power | 934/1000 | 0.039801 | yes |
| Tn | 117/2000 holds | 954/1000 | 940/1000 | 0.039801 | yes |
| S2 | 129/2000 too-generous | 948/1000 not-a-power | 919/1000 | 0.029851 | yes |
| S20 | 123/2000 too-generous | 950/1000 not-a-power | 914/1000 | 0.029851 | yes |
| Ck | 149/2000 too-generous | 952/1000 not-a-power | 933/1000 | 0.029851 | yes |
| In | 114/2000 holds | 951/1000 | 945/1000 | 0.039801 | yes |
| Me | 270/2000 too-generous | 972/1000 not-a-power | 904/1000 | 0.009950 | yes |
| Mp | 171/2000 too-generous | 996/1000 not-a-power | 989/1000 | 0.019900 | yes |
| Oh | 213/2000 too-generous | 966/1000 not-a-power | 894/1000 | 0.009950 | yes |
| Rf | 105/2000 holds | 944/1000 | 931/1000 | 0.039801 | yes |
| Mr | 222/2000 too-generous | 970/1000 not-a-power | 915/1000 | 0.009950 | yes |
| Zt | 86/2000 holds | 936/1000 | 943/1000 | 0.056208 | yes |

`Oh` is the prediction that is wrong in this cell. The plan expected it under 800 of 1,000. The honest share is 894 of 1,000, at a cut of 0.009950. The null is 213 of 2,000, too generous. Under the plan's count, check B prints the same cell's `Oh` honest share as 65.20%, which is 652 of 1,000 (`checks.txt`). The plan states the plan-count null there as 145 of 2,000, and calls the nearer-side null of 213 of 2,000 "stricter". That word is a slip of the plan: a null that finds 213 of 2,000 is the more generous of the two, and the cut it forces is the smaller one. The nearer-side honest share is the higher of the two shares. This page does not explain that.

`Zt` finds the silence at 943 of 1,000. Its null holds, 86 of 2,000, so the cut is 0.056208, above .05, and the honest share sits 7 studies above the nominal share of 936 of 1,000. Check B prints `Zf` on this cell, plan's count, at an honest share of 93.80%, 938 of 1,000. The plan says a t-test of this shift should land with `Zf`. It gives no distance. The two counts are 943 and 938 of 1,000. How near that is cannot be told from the plan.

The twin, same world and silence, 7 encounters:

| Comparison | Null at .05 | Nominal at .05 | Honest share | Cut | Finds |
| --- | --- | --- | --- | --- | --- |
| Ta | 123/2000 too-generous | 466/1000 not-a-power | 436/1000 | 0.039801 | no |
| Tn | 123/2000 too-generous | 465/1000 not-a-power | 435/1000 | 0.039801 | no |
| S2 | 125/2000 too-generous | 472/1000 not-a-power | 398/1000 | 0.029851 | no |
| S20 | 119/2000 holds | 471/1000 | 442/1000 | 0.039801 | no |
| Ck | 148/2000 too-generous | 528/1000 not-a-power | 399/1000 | 0.019900 | no |
| In | 120/2000 too-generous | 513/1000 not-a-power | 477/1000 | 0.039801 | no |
| Me | 268/2000 too-generous | 590/1000 not-a-power | 379/1000 | 0.009950 | no |
| Mp | 167/2000 too-generous | 661/1000 not-a-power | 506/1000 | 0.019900 | no |
| Oh | 189/2000 too-generous | 602/1000 not-a-power | 459/1000 | 0.019900 | no |
| Rf | 109/2000 holds | 384/1000 | 345/1000 | 0.039801 | no |
| Mr | 256/2000 too-generous | 627/1000 not-a-power | 419/1000 | 0.009950 | no |
| Zt | 81/2000 holds | 318/1000 | 360/1000 | 0.062202 | no |

None of the twelve finds the silence. The highest honest share is `Mp` at 506 of 1,000. The lowest is `Rf` at 345 of 1,000. `Zt` is 360 of 1,000, against a nominal share of 318 of 1,000. The null holds at 81 of 2,000, and the cut is 0.062202. Check B prints `Zf` on this cell, plan's count, at 35.20%, 352 of 1,000. The plan says `Zt` should sit near `Zf`, and not near 800. The miss at 800 is the find rule, and it comes out. The plan gives no distance for "near". The two counts are 360 and 352 of 1,000.

## All cells

How many of the twelve comparisons find the silence. The honest share of every comparison in every cell is in [tables.md](tables.md). A missing honest share counts as not finding it.

| Silence | World | Size | Cue list | Find the silence |
| --- | --- | --- | ---: | --- |
| one in five | W0 | 7 | as they are | 0/12 |
| one in five | W0 | 7 | thinned at 240 s | 0/12 |
| one in five | W0 | 29 | as they are | 12/12 |
| one in five | W0 | 29 | thinned at 240 s | 1/12 |
| one in five | W1 | 7 | as they are | 0/12 |
| one in five | W1 | 7 | thinned at 240 s | 0/12 |
| one in five | W1 | 29 | as they are | 11/12 |
| one in five | W1 | 29 | thinned at 240 s | 5/12 |
| one in two | W0 | 7 | as they are | 11/12 |
| one in two | W0 | 7 | thinned at 240 s | 4/12 |
| one in two | W0 | 29 | as they are | 12/12 |
| one in two | W0 | 29 | thinned at 240 s | 12/12 |
| one in two | W1 | 7 | as they are | 11/12 |
| one in two | W1 | 7 | thinned at 240 s | 6/12 |
| one in two | W1 | 29 | as they are | 11/12 |
| one in two | W1 | 29 | thinned at 240 s | 7/12 |

Fourteen comparison lines have no honest share. Each of those lines makes one thinning pair missing, and the other side of that pair is present.

`Mr` is missing at W1, 7 encounters, cues as they are, for both silences. The null is 293 of 2,000. `In` is missing at W1, 29 encounters, cues as they are, for both silences. The null is 335 of 2,000. On those two `In` lines the nominal share at .05 is 1,000 of 1,000 and is marked `not-a-power`. That nominal share does not find the silence. `Ta`, `Tn`, `S2`, `S20` and `Ck` are missing at W1, 29 encounters, thinned at 240 s, for both silences. The nulls are 527, 537, 544, 547 and 378 of 2,000.

At W1, 7 encounters, one cue in five, cues as they are, 0 of 12 find the silence. The highest honest share is `Mp` at 770 of 1,000. `Mr` is the missing line.

## Thinning

On the headline cell every honest share falls, and every pair is thinned-lower at z = 3.29. The drop is studies out of 1,000. `Ck` falls the most. `Mp` falls the least and is the only comparison that still finds the silence.

| Comparison | As they are | Thinned at 240 s | Drop | Class |
| --- | --- | --- | ---: | --- |
| Ta | 934/1000 | 601/1000 | 333 | thinned-lower |
| Tn | 940/1000 | 613/1000 | 327 | thinned-lower |
| S2 | 919/1000 | 604/1000 | 315 | thinned-lower |
| S20 | 914/1000 | 645/1000 | 269 | thinned-lower |
| Ck | 933/1000 | 589/1000 | 344 | thinned-lower |
| In | 945/1000 | 645/1000 | 300 | thinned-lower |
| Me | 904/1000 | 598/1000 | 306 | thinned-lower |
| Mp | 989/1000 | 821/1000 | 168 | thinned-lower |
| Oh | 894/1000 | 670/1000 | 224 | thinned-lower |
| Rf | 931/1000 | 630/1000 | 301 | thinned-lower |
| Mr | 915/1000 | 609/1000 | 306 | thinned-lower |
| Zt | 943/1000 | 628/1000 | 315 | thinned-lower |

The plan gave `Oh` no direction. `Oh` falls from 894 to 670 of 1,000. That line has no verdict.

On the thinned headline cell three honest shares sit above the nominal share at .05. The cut is above .05 on each of them. `S20` is 645 of 1,000 against a nominal 607 of 1,000, null 84 of 2,000, which holds, cut 0.059701. `In` is 645 against 624, null 76 of 2,000, too strict, cut 0.059701. `Zt` is 628 against 611, null 91 of 2,000, which holds, cut 0.053971.

On the twin every honest share falls as well, and every pair is thinned-lower, `Oh` included. `Oh` goes from 459 to 285 of 1,000. The twelve drops run from 144 (`Ck`, 399 to 255) to 258 (`Mr`, 419 to 161). None of the twelve finds the silence on the thinned twin.

The 96 pairs are twelve comparisons, two worlds, two sizes and two silences. `plant.txt` prints `PAIRS n=96 changed=57 thinned-lower=57 thinned-higher=0 overlap=25 missing=14`. The class of each pair agrees with the two Wilson intervals at z = 3.29 printed on the cell lines. An endpoint in common is an overlap. A missing honest share is not a change.

| World | Size | Silence | thinned-lower | thinned-higher | overlap | missing | Pairs |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| W0 | 7 | one in five | 12 | 0 | 0 | 0 | 12 |
| W0 | 7 | one in two | 5 | 0 | 7 | 0 | 12 |
| W0 | 29 | one in five | 12 | 0 | 0 | 0 | 12 |
| W0 | 29 | one in two | 0 | 0 | 12 | 0 | 12 |
| W1 | 7 | one in five | 11 | 0 | 0 | 1 | 12 |
| W1 | 7 | one in two | 11 | 0 | 0 | 1 | 12 |
| W1 | 29 | one in five | 6 | 0 | 0 | 6 | 12 |
| W1 | 29 | one in two | 0 | 0 | 6 | 6 | 12 |

By size, across both worlds and both silences, 39 of the 48 pairs at 7 encounters are thinned-lower, and 18 of the 48 pairs at 29 encounters are thinned-lower. The plan says it does not name a count out of 96. Those two totals are the counts the program was asked to print. They are not a rewriting of the prediction. The prediction names the twelve pairs at size 7 and the twelve at size 29. Read against the headline cell and the twin, W0 and one cue in five, both sets are 12 of 12. The prediction is wrong.

One pair has a higher honest count after thinning. `Oh` at W0, 29 encounters, one cue in two, goes from 993 of 1,000 to 999 of 1,000. The class is overlap, so the plan does not call it a change. The plan gave `Oh` no direction. Six pairs have the same count on both sides, 1,000 of 1,000, and the class is overlap: `Mp` at W0, 29 encounters, one cue in two, and `Me`, `Mp`, `Oh`, `Rf` and `Mr` at W1, 29 encounters, one cue in two.

T-5632 found that thinning does not mend the matched controls either. On the thinned headline cell the nearer-side nulls stay too generous: `Me` 186 of 2,000, `Mp` 178 of 2,000, `Mr` 188 of 2,000. Their nominal shares at .05 stay marked `not-a-power`.

## The matched controls

The drop is the nominal share at .05 minus the honest share, in studies out of 1,000, on the cues as they are.

| Comparison | Headline nominal | Headline honest | Headline drop | Twin nominal | Twin honest | Twin drop |
| --- | --- | --- | ---: | --- | --- | ---: |
| Me | 972/1000 not-a-power | 904/1000 | 68 | 590/1000 not-a-power | 379/1000 | 211 |
| Mp | 996/1000 not-a-power | 989/1000 | 7 | 661/1000 not-a-power | 506/1000 | 155 |
| Mr | 970/1000 not-a-power | 915/1000 | 55 | 627/1000 not-a-power | 419/1000 | 208 |
| Ta | 947/1000 not-a-power | 934/1000 | 13 | 466/1000 not-a-power | 436/1000 | 30 |
| Tn | 954/1000 | 940/1000 | 14 | 465/1000 not-a-power | 435/1000 | 30 |
| S2 | 948/1000 not-a-power | 919/1000 | 29 | 472/1000 not-a-power | 398/1000 | 74 |
| S20 | 950/1000 not-a-power | 914/1000 | 36 | 471/1000 | 442/1000 | 29 |
| Rf | 944/1000 | 931/1000 | 13 | 384/1000 | 345/1000 | 39 |

`Me` and `Mr` lose more than each of `Ta`, `Tn`, `S2`, `S20` and `Rf`, in the headline cell and in the twin. `Mp` does so in the twin, where the drop is 155 against 29 to 74. `Mp` does not do so in the headline cell. The drop is 7, and each of the five drops by 13 to 36. That prediction is wrong. Among these eight, `Mp`'s drop of 7 is the smallest. `In`, which is outside the prediction, drops by 6 on the headline cell, 951 to 945. `Zt` goes the other way, as the headline table shows.

The plan names `Mp` as the sharp case. Under the plan's count the honest share sat above the nominal share, 996 against 992 of 1,000 at 29 encounters and 630 against 572 of 1,000 at 7. Check B prints those cells as an honest share of 99.60% against 992 of 1,000, and 63.00% against 572 of 1,000. Under the nearer side the honest share lies below the nominal share in both cells, 989 against 996, and 506 against 661. That prediction is right in both cells.

## One silence in two

The plan states no separate prediction for a silence on one cue in two. The counts are these.

At 7 encounters in W0, cues as they are, 11 of 12 find it. `Zt` is the miss, at 740 of 1,000. `Rf` is the lowest that finds it, at 818 of 1,000. The same cell at one cue in five finds 0 of 12. After thinning, 4 of 12 still find it: `Tn` 801, `In` 817, `Oh` 811 and `Mp` 889 of 1,000.

At 29 encounters in W0 both cue lists find 12 of 12. On the cues as they are, `Oh` is 993 of 1,000 and the other eleven are 1,000 of 1,000. After thinning, `Mp` stays at 1,000, `Zt` is 997, and the other ten are 999. The `Oh` pair is the rise recorded under thinning.

At 7 encounters in W1, cues as they are, 11 of 12 find it. `Mr` is missing. `Zt` finds it at 844 of 1,000. After thinning, 6 of 12 find it: `In` 831, `Me` 877, `Mp` 965, `Oh` 932, `Rf` 917 and `Mr` 873 of 1,000.

At 29 encounters in W1, cues as they are, 11 of 12 find it, each of them at 1,000 of 1,000. `In` is missing. After thinning, 7 of 12 find it. `In`, `Me`, `Mp`, `Oh`, `Rf` and `Mr` are at 1,000 of 1,000, and `Zt` is at 996. `Ta`, `Tn`, `S2`, `S20` and `Ck` are missing.

## W1 beside W0

At 29 encounters, one cue in five, cues as they are, W0 finds 12 of 12 and W1 finds 11 of 12. The miss in W1 is the missing line for `In`. The other eleven honest shares in that W1 cell are 1,000 of 1,000.

The same silence, thinned at 240 s: W0 finds 1 of 12, and W1 finds 5 of 12. The five are `Me` 838, `Mp` 942, `Oh` 879, `Rf` 870 and `Mr` 838 of 1,000. `In` is 551 of 1,000. `Zt` is 199 of 1,000. Its nominal share is 450 of 1,000, its null is 394 of 2,000 and too generous, and its cut is 0.008548. The same `Zt` cell at one cue in two is 996 of 1,000. This page does not explain the two shares.

At 7 encounters, one cue in five, neither world finds any of the twelve, on either cue list.

## Predictions

The plan's predictions were written before any program of this task. A sentence that names several comparisons is one line per comparison. `Oh` has no fall line, because the plan gave it no direction. The two sentences that place `Zt` next to `Zf` give no distance, so they are reported with the counts above and they are not given a right or a wrong. Of the 55 lines below, 52 are right, 3 are wrong, and none cannot be told.

| Prediction | Verdict | Numbers |
| --- | --- | --- |
| Ta finds the silence in the headline cell | right | 934/1000 finds |
| Tn finds the silence in the headline cell | right | 940/1000 finds |
| S2 finds the silence in the headline cell | right | 919/1000 finds |
| S20 finds the silence in the headline cell | right | 914/1000 finds |
| Ck finds the silence in the headline cell | right | 933/1000 finds |
| In finds the silence in the headline cell | right | 945/1000 finds |
| Rf finds the silence in the headline cell | right | 931/1000 finds |
| Zt finds the silence in the headline cell | right | 943/1000 finds |
| Me finds the silence in the headline cell | right | 904/1000 finds |
| Mp finds the silence in the headline cell | right | 989/1000 finds |
| Mr finds the silence in the headline cell | right | 915/1000 finds |
| Oh does not find the silence in the headline cell | wrong | 894/1000 finds |
| Ta does not find the silence in the 7-encounter twin | right | 436/1000 |
| Tn does not find the silence in the 7-encounter twin | right | 435/1000 |
| S2 does not find the silence in the 7-encounter twin | right | 398/1000 |
| S20 does not find the silence in the 7-encounter twin | right | 442/1000 |
| Ck does not find the silence in the 7-encounter twin | right | 399/1000 |
| In does not find the silence in the 7-encounter twin | right | 477/1000 |
| Me does not find the silence in the 7-encounter twin | right | 379/1000 |
| Mp does not find the silence in the 7-encounter twin | right | 506/1000 |
| Oh does not find the silence in the 7-encounter twin | right | 459/1000 |
| Rf does not find the silence in the 7-encounter twin | right | 345/1000 |
| Mr does not find the silence in the 7-encounter twin | right | 419/1000 |
| Zt does not find the silence in the 7-encounter twin | right | 360/1000 |
| On the headline cell, the honest share of Ta falls when the cues are thinned at 240 s | right | 934/1000 to 601/1000, thinned-lower |
| On the headline cell, the honest share of Tn falls when the cues are thinned at 240 s | right | 940/1000 to 613/1000, thinned-lower |
| On the headline cell, the honest share of S2 falls when the cues are thinned at 240 s | right | 919/1000 to 604/1000, thinned-lower |
| On the headline cell, the honest share of S20 falls when the cues are thinned at 240 s | right | 914/1000 to 645/1000, thinned-lower |
| On the headline cell, the honest share of Ck falls when the cues are thinned at 240 s | right | 933/1000 to 589/1000, thinned-lower |
| On the headline cell, the honest share of In falls when the cues are thinned at 240 s | right | 945/1000 to 645/1000, thinned-lower |
| On the headline cell, the honest share of Rf falls when the cues are thinned at 240 s | right | 931/1000 to 630/1000, thinned-lower |
| On the headline cell, the honest share of Zt falls when the cues are thinned at 240 s | right | 943/1000 to 628/1000, thinned-lower |
| On the headline cell, the honest share of Me falls when the cues are thinned at 240 s | right | 904/1000 to 598/1000, thinned-lower |
| On the headline cell, the honest share of Mp falls when the cues are thinned at 240 s | right | 989/1000 to 821/1000, thinned-lower |
| On the headline cell, the honest share of Mr falls when the cues are thinned at 240 s | right | 915/1000 to 609/1000, thinned-lower |
| On the twin, the honest share of Ta falls when the cues are thinned at 240 s | right | 436/1000 to 232/1000, thinned-lower |
| On the twin, the honest share of Tn falls when the cues are thinned at 240 s | right | 435/1000 to 252/1000, thinned-lower |
| On the twin, the honest share of S2 falls when the cues are thinned at 240 s | right | 398/1000 to 231/1000, thinned-lower |
| On the twin, the honest share of S20 falls when the cues are thinned at 240 s | right | 442/1000 to 224/1000, thinned-lower |
| On the twin, the honest share of Ck falls when the cues are thinned at 240 s | right | 399/1000 to 255/1000, thinned-lower |
| On the twin, the honest share of In falls when the cues are thinned at 240 s | right | 477/1000 to 273/1000, thinned-lower |
| On the twin, the honest share of Rf falls when the cues are thinned at 240 s | right | 345/1000 to 197/1000, thinned-lower |
| On the twin, the honest share of Zt falls when the cues are thinned at 240 s | right | 360/1000 to 195/1000, thinned-lower |
| On the twin, the honest share of Me falls when the cues are thinned at 240 s | right | 379/1000 to 164/1000, thinned-lower |
| On the twin, the honest share of Mp falls when the cues are thinned at 240 s | right | 506/1000 to 291/1000, thinned-lower |
| On the twin, the honest share of Mr falls when the cues are thinned at 240 s | right | 419/1000 to 161/1000, thinned-lower |
| More of the twelve size-7 pairs separate, thinned-lower, than of the twelve size-29 pairs | wrong | W0, one cue in five: 12 of 12 at 7 encounters, 12 of 12 at 29 encounters |
| In the headline cell, Me loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 68; beside Ta 13, Tn 14, S2 29, S20 36, Rf 13 |
| In the headline cell, Mp loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | wrong | drop 7; beside Ta 13, Tn 14, S2 29, S20 36, Rf 13 |
| In the headline cell, Mr loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 55; beside Ta 13, Tn 14, S2 29, S20 36, Rf 13 |
| In the twin, Me loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 211; beside Ta 30, Tn 30, S2 74, S20 29, Rf 39 |
| In the twin, Mp loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 155; beside Ta 30, Tn 30, S2 74, S20 29, Rf 39 |
| In the twin, Mr loses more, nominal at .05 minus honest, than Ta, Tn, S2, S20 and Rf | right | drop 208; beside Ta 30, Tn 30, S2 74, S20 29, Rf 39 |
| In the headline cell, Mp's honest share lies below its nominal share at .05 | right | nominal 996/1000, honest 989/1000 |
| In the twin, Mp's honest share lies below its nominal share at .05 | right | nominal 661/1000, honest 506/1000 |

## What this shows and does not show

These are the same 29 encounters and 44 tags as T-5605. Nothing here is a new recording. The shares say how often a comparison calls a silence that was put into these records, at a cut that holds 5% in the same made-up world. A comparison that finds the silence is not shown to find a silence on another species, site or tag. A comparison that misses it is not shown to be useless at another window or another hunt gap. No claim is made about what a whale does.

The cut knows the world. W0 and W1 are made-up. An analyst with two real tags does not know which of those worlds, or what world between them, the pair sits in. The honest share is an estimate made with a cut that knows the world. It is not a power the analyst has, and it is not an upper bound: the first version of this page called it one, and that is [corrected below](#corrected-after-a-review).

The silence deletes buzzes in the two minutes after the cue and leaves clicking as it was. A response that is not that silence was not tested. `Rf` cannot see a pattern every stranger shares. The gate says the thinned reference still holds on these eight cells. It does not say a fresh stranger is a good control for a real pair.

No published finding is rescored. A comparison that is too generous on the null does not make a finding wrong, and one that holds does not make it right.

## What was seen before

All of T-5605 and all of T-5632 were already printed. Under the plan's count, the headline cell found the silence in 930 to 996 of 1,000 studies for the comparisons T-5605 scored, except `Oh` at 652 of 1,000. Check B reprints that `Oh` share as 65.20%. At 7 encounters the highest of those plan-count honest shares was `Mp` at 630 of 1,000. Check B reprints it as 63.00%. `Mr` and `Zt` had null rates in T-5632 and had never been scored on a plant.

T-5632 stopped before any plant. One rate of a fresh stranger after thinning did not hold, on a list this task does not use. It is the plan's count at W1, 29 encounters, gap 120 s, 79 of 2,000, as printed in `experiments/tag-bench-runs/README.md`. The nearer side of that same cell holds, 83 of 2,000, in that file. The question left open was which comparison finds a planted silence at a cut that holds 5% under the nearer side, and whether thinning changes that share. That is the question this page answers for the sixteen cells.

## How to repeat it

```sh
python3 -I experiments/tag-bench-plants/test_plants.py
python3 -I experiments/tag-bench-plants/test_table.py
python3 -I experiments/tag-bench-plants/plants.py --jobs 4
python3 -I experiments/tag-bench-plants/table.py
python3 -I -B experiments/tag-bench-plants/edge.py --jobs 4 | diff experiments/tag-bench-plants/edge.txt -
```

`test_plants.py` and `test_table.py` use made-up numbers. They do not read the extract. `--smoke` writes no `checks.txt` and no `plant.txt`, and a smoke file is not a result. The full command is `plants.py --jobs K`. It writes `checks.txt` and `plant.txt`. The same bytes come out for any K. The supervisor's run was `--jobs 12` and again `--jobs 7`, at commit `fbc3e3be80`, and the bytes matched. On 12 processes the run took a few minutes. `table.py` reads the two files and writes `tables.md`. It does not score a cell.

## Read once more

Added by the supervisor. [`reread.py`](reread.py) reads `plant.txt` with its own few lines and without `table.py`. It counts the same finds per cell (12 and 0 of 12 in the headline cell and its twin, 1 of 12 on the thinned headline cell), the same cells without an honest cut, and the same classes of the 96 thinning pairs from its own Wilson intervals: 57 thinned-lower, none thinned-higher, 25 that overlap and 14 with a missing share. Of those 14, ten have a share on the cues as they are and none after thinning (`Ta`, `Tn`, `S2`, `S20` and `Ck` in W1 at 29 encounters, both silences), and four the other way round (`Mr` in W1 at 7 encounters and `In` in W1 at 29, both silences); in two of those four the thinned share is 800 or more (`Mr` 873 and `In` 1,000 of 1,000 at one cue in two), so there thinning turns a comparison that cannot be held to 5% into one that finds the silence. 39 of 48 thinned-lower at 7 encounters and 18 of 48 at 29. [Output](reread.txt).

What stands behind the planted numbers themselves is the two checks of the run and not a second program. Check A: the eight null cells print the counts of T-5632 for every comparison, 180 of 180 lines. Check B: on the cues as they are, under the plan's count, the planted cells print the found counts, honest shares and cuts that T-5605 published, 208 of 208 lines. So on the eight unthinned cells the plant and the chance sets agree with the published ones in every printed count, share and cut; that is agreement of summaries, not of single studies. The eight thinned planted cells, which carry the thinning result, have no published counterpart: for them only the null side is checked, by check A. The nearer-side p on a planted study and the honest cut on it were computed by one program only.

One thing to keep beside the thinning result: a thinned study has about a sixth of the cues (814.0 against 5,066.8 a study in the headline cell). The fall of the honest share comes with that loss. This page does not separate the two.

## Corrected after a review

The first version of this page, like the plan, called an honest share "an upper bound". That was wrong, and the maintainer's review of [#5655](https://github.com/DenisSergeevitch/whales2human/pull/5655) showed it with one cell: W0, 7 encounters, thinned cues, one cue in five, `Zt`. The honest cut there is 0.063371, with 100 of 2,000 null studies found and 195 of 1,000 planted. A cut of 0.0638 finds the same 100 null studies and 196 planted.

The honest cut is the largest null p at which at most 5% of the null studies are found. Every cut from there up to just under the next larger null p finds the same null studies, so the honest share is the least of the shares such cuts give, not the most. [`edge.py`](edge.py) runs the same cells again and counts, for each of the 178 result lines that have an honest cut, the planted studies under the next null p ([`edge.txt`](edge.txt)). 173 lines are the same count. Five lines find more, all of them `Zt`, whose p is not on a grid:

| Cell | Honest cut | Planted at the cut | Next null p | Planted under it |
| --- | ---: | ---: | ---: | ---: |
| W0, 7, thinned, one cue in five | 0.063371 | 195 of 1,000 | 0.063957 | 196 of 1,000 |
| W1, 29, thinned, one cue in five | 0.008548 | 199 of 1,000 | 0.008689 | 200 of 1,000 |
| W0, 7, cues as they are, one cue in two | 0.062202 | 740 of 1,000 | 0.062259 | 742 of 1,000 |
| W0, 7, thinned, one cue in two | 0.063371 | 679 of 1,000 | 0.063957 | 683 of 1,000 |
| W1, 7, cues as they are, one cue in two | 0.059812 | 844 of 1,000 | 0.060000 | 845 of 1,000 |

The largest difference is 4 of 1,000. No count on this page moved, no comparison crosses 800 of 1,000 under the other cut, and the 96 thinning pairs are as printed. What changes is the word. An honest share is an estimate from 2,000 null and 1,000 planted made-up studies, with a cut that is itself estimated from those null studies. It is not a bound in either direction. The limit that stays is the other half of the old sentence: the cut is taken from the made-up world, which an analyst of real tags does not know, so the share is not a power the analyst has.

## Credits

The sound is Alec Burslem, Patrick Miller and Saana Isojunno and the Norwegian field and acoustic teams, source [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), CC BY 4.0, read through the committed extract in `experiments/dc-blackfish-audit/extract/`. Every cue comes from a tag of a different encounter. No audio was read. No listener was scored against a whale tagged at the same time.

The parents are [T-5605](../../tools/tag-onset-bench.md), which planted the silence under the plan's count, and [T-5632](../tag-bench-runs/README.md), which printed the nearer-side nulls and stopped before a plant.

## Next steps

An early end of a hunt was tested under the plan's count in T-5605 and was not run here. The analyst still cannot pick the cut without knowing the world. Gap 120 s is outside this task.

A second program for the nearer-side p and the honest cut on a planted study. The same cut taken from a world the analyst can build without knowing the truth, for instance the chance sets of `Rf` on the study's own records, and how far its false alarms then sit from 5%. A thinned list with as many cues as the full one, to tell the thinning from the loss of cues. Why `Zt` on the thinned W1 cell at 29 encounters finds one cue in five in 199 of 1,000 and one in two in 996.
