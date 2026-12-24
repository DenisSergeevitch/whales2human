# T-978 · How many listener opportunities does S01 actually contain?

**On the seven development dates S01 holds 3,242 to 3,300 cue-listener pairs, counted with one view per exchange.** They sit on **7 dates**. One date supplies three quarters of them and one recording more than half. Cues are not scarce. Independent encounters are few.

The first count was **3,463** pairs, from 1,813 distinct cue onsets in 75 recordings: it included 14 recordings that are a second tag's view of an exchange already counted. The figures on this page that were counted before that correction are marked as first reported.

The pre-registered reading fired as **data-capable**: six of seven dates reach a minimum detectable risk ratio of 1.5× or better on their own, and pooled the figure is **1.13×**, between 1.05× and 1.13× over baselines from 13% to 50%, and 1.22× at a baseline of 5%. That reading counts codas as independent trials, which they are not.

**With the recording date as the unit, the unweighted sign test needs all seven dates.** Six of seven gives a one-sided p = 0.0625. That is a limit of the sign test, not of the date unit. A signed-rank test on the same seven date-level differences gives p = 0.0156, 0.0234 or 0.0391 when the one opposing date has the smallest, second or third smallest difference.

**Corrected after review.** The [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/978#pullrequestreview-6453517872) found that the first headline stated the sign-test limit as a limit of the unit, that the composition figures covered every date and not the development dates, and that the date map was wrong outside the development dates. See [Corrections after review](#corrections-after-review).

Scope: **vocal responses only.** S01 records codas. Depth and heading need [S06](../SOURCES.md#s06-depth-and-posture), and nothing here speaks to them.

## What was counted

A **listener opportunity** is a coda by local role A at onset `t` in one recording, where another role B is present, B has at least **m = 2** prior codas finished before `t`, the recording runs at least **H = 10 s** past `t`, and **B is not already calling at `t`**. The outcome is whether B starts a coda in `(t, t+H]`. Definitions were [fixed in advance](listener-ceiling-plan.md); the input's SHA-256 is checked against the repository's pinned [inputs.sha256](inputs.sha256) before reading.

| Rejected | Seven development dates | Every mapped date, as first reported |
| --- | ---: | ---: |
| Listener's prior pace not observable (pairs) | 2,575 | 2,777 |
| Listener was already calling at the cue (pairs) | 630 | 692 |
| Follow-up window runs past the recording (pairs) | 465 | 590 |
| Single-role recording (codas) | 272 | 335 |

The first report also listed 297 codas as "deployment not in the date map". Those are four deployments that belong to S01 and were missing from the map (sw115b, sw133a, sw133b, sw134a).

The 3,463 development pairs as first counted come from **1,813 distinct cue onsets** in **75 recordings**. The largest recording, on 2 March 2015, supplies 1,893 of them, **55%**. The first report gave 2,018 cue codas, 96 recordings and 51%; those were counted over every mapped date.

Attrition is real but nothing like [T-89](../theories/failed/positive-control.md)'s 30 of 31. Requiring a prior state of the *listener* costs the most, as T-89 predicted it would.

## Opportunities do not vanish as the rules tighten

| m | H = 5 s | H = 10 s | H = 20 s |
| ---: | ---: | ---: | ---: |
| 1 | 4,271 | 4,084 | 3,760 |
| 2 | 3,615 | **3,463** | 3,210 |
| 3 | 3,427 | 3,293 | 3,065 |

All nine settings keep all seven development dates. Strictness is not what empties these tests.

## Per date

| Date | Opportunities | B started | Baseline | MDRR |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 79 | 68.4% | 68.8% | 1.22× |
| 2014-04-24 | 16 | 87.5% | 100.0% | — |
| 2014-04-29 | 98 | 18.4% | 54.5% | 1.27× |
| 2015-03-02 | **2,469** | 41.3% | 5.7% | 1.25× |
| 2015-03-19 | 235 | 47.2% | 56.0% | 1.17× |
| 2015-03-26 | 219 | 74.0% | 83.1% | 1.08× |
| 2015-03-31 | 347 | 48.7% | 79.7% | 1.08× |

As first counted, one date carries 71% of the development opportunities. With one view per exchange, 29 April 2014 has 48 to 50 pairs and 31 March 2015 has 176 to 232, and 2 March 2015 carries 75% to 76% of the total. That is below the 80% at which the plan refuses a pooled reading, but only just, and 2015-03-02 is a single deployment.

## All 13 dates

The plan promised the count for all 13 dates. The first run could not give it, because its date map was wrong outside the development dates. With the corrected map, at m = 2 and H = 10 s, second-tag views not removed:

| Date | Opportunities | B started | |
| --- | ---: | ---: | --- |
| 2014-04-16 | 79 | 54 | development |
| 2014-04-24 | 16 | 14 | development |
| 2014-04-29 | 98 | 18 | development |
| 2015-03-02 | 2,469 | 1,020 | development |
| 2015-03-19 | 235 | 111 | development |
| 2015-03-26 | 219 | 162 | development |
| 2015-03-31 | 347 | 169 | development |
| 2015-04-01 | 80 | 63 | already scored |
| 2015-04-07 | 20 | 9 | already scored |
| 2015-04-10 | 156 | 90 | already scored |
| 2016-04-24 | 29 | 17 | already scored |
| 2016-05-12 | 60 | 56 | already scored |
| 2016-05-13 | 13 | 13 | already scored |

The six already scored dates add 358 pairs, for 3,821 on all dates. Second-tag views were searched for on the development dates only.

## What this does not establish

- **Some pairs were counted on two tags** (first correction). [@siriusfreak's review of T-1002](https://github.com/DenisSergeevitch/whales2human/pull/1002#pullrequestreview-6446454990) found recordings on these dates that are the same exchange heard on a second tag. Fourteen such pairs of recordings carry cue-listener pairs here: twelve on 31 March 2015 (090a and 090b) and two on 29 April 2014 (119a and 119b). With one view per exchange the census is **3,242 to 3,300 pairs**, not 3,463. The pooled minimum detectable risk ratio stays at 1.13× (1.23× at a 5% baseline), so the ceiling and the reading do not move, but the counts for those two dates were too high. The numbers above are kept as first reported; [replay](listener_ceiling_review.py).
- **An opportunity is not audibility.** S01 shows a recorder captured both voices. It does not show B heard A. Arrival times and direct paths are not established here, so every count is an **upper bound**.
- **Missing annotation is not silence.** "B did not start" means no B coda is annotated in the window. The dialogue table is a partial annotation.
- **The pairs are not independent, and I under-specified this in the plan.** The plan called MDRR "a best case" without saying why. The reason is clustering: the 3,463 development pairs as first counted come from 1,813 cue onsets in 75 recordings, one of which supplies 55% of them. A Fisher test treats them as 3,463 independent trials. They are not, and the per-coda MDRRs above are therefore optimistic by an amount this census does not estimate. The date-level statements at the top do not depend on that assumption.
- **The baseline is the weakest input.** It is B's start rate in cue-free windows tiled across each recording, so it is diluted by silent stretches — visibly so on 2015-03-02, where it reads 5.7% against a 41.3% cue rate. That is why the pooled MDRR is reported across baselines from 13% to 50%; it moves from 1.13× to 1.05×, so the reading does not rest on it; even at a 5% baseline, the lowest any date shows, it is 1.22×.
- **No hypothesis was scored and no forecast fitted.** This counts what exists. It is not evidence that whales answer each other, and the high raw response rates above are exactly what a diluted baseline would produce.

## Corrections after review

From the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/978#pullrequestreview-6453517872). The first version's sentences are kept here so the change is visible.

| First version | Now |
| --- | --- |
| "With seven dates, a sign test needs all seven to point the same way... At this unit, that outcome **cannot** reach significance, whatever the effect is." | True of the unweighted sign test only. With one opposing date an exact one-sided signed-rank test gives p = 0.0156, 0.0234 or 0.0391 when that date's difference is the smallest, second or third smallest, and 0.0547 when it is fourth. "Whatever the effect is" is withdrawn. |
| "The binding constraint on S01 is the number of independent encounters, not the number of cues, and no design choice can relieve it." | Withdrawn. The census counts pairs and dates. It does not test which constraint binds. |
| "Collecting more annotation on existing recordings will not make a listener test work." | Withdrawn. The census does not test that. |
| "3,463 cue-listener pairs from 2,018 distinct cue codas" in 96 recordings; "a single recording supplies 51% of all pairs in the file". | The 2,018, the 96 and the 51% covered every mapped date. On the seven development dates: 1,813 distinct cue onsets, 75 recordings, and the largest recording supplies 55%. |
| Exclusions 2,777 / 692 / 590 / 335. | Those covered every mapped date. On the development dates: 2,575 / 630 / 465 / 272. |
| Date map "as pinned by W01". | W01's map holds only development dates and was not the source. The map listed sw103a, sw104a, sw105a and sw109a, which are not in S01, omitted sw115b, sw133a, sw133b and sw134a (297 codas), and misdated sw097a (2015-04-07) and sw100a and sw100b (2015-04-10). The thirteen development deployments were right, so no development count changes. The corrected dates are those of the `Date` column of [S19A](../SOURCES.md#s19a-retagged-deployment). |
| Links to `selection-audit.md` and `listener-power.md`. | Those pages exist only in open pull requests [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) and [#970](https://github.com/DenisSergeevitch/whales2human/pull/970). They are linked as such and their results are unmerged. |

## What follows

Three audits look at the same question from different directions. The other two are open and unmerged.

| | Found |
| --- | --- |
| [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) (unmerged) | Abstained: two blind readings of the log's verdicts disagreed on 16.8% |
| [#970](https://github.com/DenisSergeevitch/whales2human/pull/970) (unmerged) | After its own correction it bounds no listener effect; 12 of 69 failed listener pages state a two-group comparison as their result |
| **T-978** | Cues are abundant on **seven dates**, three quarters of them on one |

What the census supports is a count. A listener test on S01's development dates has thousands of cue-listener pairs and seven dates to compare. Seven is few for an unweighted sign test, which needs all of them; a test that uses the size of each date's difference can tolerate one small opposing date. With nine dates the sign test reaches p = 0.0195 at 8 of 9.

## Replay

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/listener_ceiling.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/listener_ceiling_review.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
```

The second command holds every correction: one view per exchange, the corrected date map with all 13 dates, the development-only composition and the date-level tests.

Checks the input's SHA-256, prints the census at every setting, the exclusion tally, what the surviving opportunities are made of, the per-date table, the date-unit sign test and the baseline sensitivity. Its counts are as first run; after review two printed sentences about the date unit were reworded and a note was added that its figures outside the development dates use the wrong map. Writes nothing; source data stays outside the checkout. No third-party package — the Fisher test is computed in log space from `math.lgamma`. It was validated twice: against an exact rational implementation on small tables, and against an independent exact big-integer implementation on the published figures themselves, which agreed on every value at n = 3,463, 2,469, 347, 235 and 98.

[Plan](listener-ceiling-plan.md) · [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) and [#970](https://github.com/DenisSergeevitch/whales2human/pull/970), both unmerged · [T-89](../theories/failed/positive-control.md) · [S01](../SOURCES.md#s01-dominica-dialogues)
