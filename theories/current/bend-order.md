# Which call finishes first after the earlier caller slows?

T-651 · @ormeilu with OpenAI Codex · [#3749](https://github.com/DenisSergeevitch/whales2human/pull/3749) · 27 December 2026 · exploratory

**The slowdown changed five forecasts in 66 pairs. All five got worse.** In each, the later series B had made two clicks when A slowed. None of the 3,933 series in the catalogue ends at two. A forecast that B will give up right there could never earn credit on these records. There were too few dates with a change to judge even the narrower forecast about listed calls.

## What was the bet?

[Joint starts](joining-summary.md) are common on these tags. [#651](../failed/finish-order.md) asked who would finish first after two clicks each. Simply projecting to five clicks had no reliable advantage. [#1551](../failed/partner-ending.md) tried to time B alone. Here, wait for the first change of pace we can measure within A, its third click. A and B have already started within 150 ms of one another. Can we improve the odds of B finishing first by taking one click off B's expected continuation when A's second gap is at least 10% longer than its first?

A slowdown can change the order just by making **A** last longer. So the baseline already knows both opening rhythms, how long B has waited since its last mark and recent activity of each role and its neighbours. For each row, find 21 similar prefixes on other training dates. Align the rest of each series on its last observed mark. Cross them independently, giving 441 possible orders. Count B first only for a lead over 25 ms. A predicted B series must keep at least three clicks and every observed click. Change only B's tail, leaving A's clock exactly as it was. Also score whether B ends by 200 ms after the forecast, regardless of A. See the [frozen method](../../experiments/bend-order/plan.md).

## Five changes

CSV lines include the header. Times in ms from A's third mark at the recorder. Votes out of 441 for B first. Negative B minus A means B's last mark came earlier.

| A / B | B's third mark | B minus A at end | Independent | Shorten B |
| --- | ---: | ---: | ---: | ---: |
| 648 / 649 | 61.53 | −0.08 | 50 | 415 |
| 776 / 777 | 73.17 | +90.85 | 25 | 393 |
| 903 / 904 | 7.80 | +7.63 | 37 | 394 |
| 2074 / 2075 | 79.05 | +165.09 | 2 | 121 |
| 3161 / 3162 | 224.73 | +501.11 | 0 | 122 |

Two near ties, three clear A leads. In the first row the endings could share a mark. In the second, even without any marks within 2 ms of one another, B finished 91 ms later when the update gave it an 89% chance of finishing first. In the third, at most 7.8 ms separate A3 and B3 under direct paths to one receiver. A missed earlier peak or misassigned click can change the order. The last row is the only later change. Even extending A by 200 ms cannot rescue it.

The other 61 forecasts stayed put. B finished first in 6/47 earlier and 4/14 later cases without the slowdown, compared with 0/4 and 0/1 with it. Zero among the five is unsurprising under the baseline. Multiplying the five independent no-win fractions gives 0.763. That calculation assumes independent draws even within a date and serves only to describe the forecasts.

## How much did the change cost?

Mean squared probability error, smaller is better. Each represented date gets one vote in its panel. Gain is independent error minus edited error. B alone uses the same gain convention.

| Tag | Pairs | B first | Changes | Independent | Shorten B | B alone gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw061b | 37 | 2 | 3 | .03130 | .09765 | −.03162 |
| sw078a | 2 | 1 | 0 | .53677 | .53677 | 0 |
| sw085a | 8 | 1 | 0 | .04747 | .04747 | 0 |
| sw090a | 4 | 2 | 1 | .23722 | .25603 | −.08333 |
| Early | 51 | 6 | 4 | .21319 | .23448 | −.02874 |
| sw091a | 3 | 0 | 0 | .00348 | .00348 | 0 |
| sw097a | 1 | 0 | 0 | .00321 | .00321 | 0 |
| sw100b | 3 | 0 | 0 | .00165 | .00165 | 0 |
| sw103a | 8 | 4 | 1 | .32670 | .33627 | 0 |
| Later | 15 | 4 | 1 | .08376 | .08615 | 0 |

Only two early dates and one later date changed, below three **per panel**. With the most favorable outcomes possible the gain could reach .04584 and .01490, above the .01 target, but even perfect hits could not meet the date requirement. The observed gains were −.02129 and −.00239. Under independent draws the expected gains are −.01831 and −.00239. Leaving each scoring date out in turn gives −.02839 to −.00627 and −.00319 to 0. These are sensitivity ranges. There is no independent sample here.

Always cutting B cost .07424 and .16641. Rotating the cue one place within date gave −.03361 against the actual −.02129 early, but +.00565 against −.00319 later (14 pairs, excluding the singleton). No gain on B's own endpoint. Neither panel qualifies.

## Two different losses of evidence

1. **Missing ends of listed rows.** Let each actual ending extend independently by 0 to 200 ms, with the forecasts fixed. The early gain ranges from −.02129 to +.04584, the later gain stays at −.00239. The extension is illustrative. It places no bound on real omissions.
2. **Missing attempts.** As in [#3729](https://github.com/DenisSergeevitch/whales2human/pull/3729), distinguish a readable prefix from a complete series. The export declares zero one- or two-click series, 56 three-click and 3,877 longer. Of 14 broken rows, one has only one readable click and one has two. Neither is evidence for an ending. Across the five signals **all 105 B donors had at least four clicks**. Removing the three-click floor changes zero predictions here. A one-click cut never even proposes a two-click ending on signal.

After scoring, we asked what the second loss could hide. Add one hypothetical omitted pair for each signal on its own date with identical prefixes and A, but B stops at two. Keep all original cases and forecasts fixed. B2 was already 38.71–227.16 ms behind us by A3, so every added case scores B first. Gains become **+.01967 and +.01112**. These five invented cases show how the sign can change even when relaxing the prediction floor does nothing. They give no estimate of the missing fraction. A last mark before the cue cannot itself be a response to it. Testing cancellation of a future click would require evidence about when it was due and whether it could still be withheld.

## Checks and coverage

[Assayag, Gero, Paradise and Diamant (2026), S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project. One tag per reused date. Leave one early date out for each early prediction, train only on early dates for the later panel. See the [dates, overlap and clock](../../experiments/bend-order/plan.md#records-and-clock). No pair on sw106a, 114b, 119a, 115b, 133a or 134a. Local labels within recording and bout may mix voices or echoes. The analysis assumes the published grouping was available at issue. Masking, shared behaviour, propagation, movement, hearing and actual sources remain unresolved. No inference of silence, identity or a listener effect.

Of 2,462 / 609 rows (early / later), 11 / 1 were broken and 34 / 14 declared three clicks. Among 2,325 / 557 adjacent pairs, sequential exclusions were same role 819 / 209, tied starts 8 / 6, opening timing 1,366 / 301, missing A3 zero, B prefix count 21 / 17, gap bounds 44 / 6, marks within 2 ms 4 / 3 and another row 12 / 0. No missing ending or empty training set among survivors. The pairs use 102 / 30 distinct rows with 492 / 145 marks. At issue B had two marks in 47 / 14. A was already done once and B twice, all early without the cue. Hiding later marks and final counts left decisions and forecasts unchanged.

| Check | Early N | Gain | Later N | Gain |
| --- | ---: | ---: | ---: | ---: |
| Both endings ≥50 ms ahead | 48 | −.02275 | 15 | −.00239 |
| No shared mark within 2 ms anywhere | 42 | −.01276 | 14 | −.00239 |
| First gaps differ by over 2 ms | 47 | −.01731 | 15 | −.00239 |
| Remove 061b also from training | 14 | −.00347 | 15 | −.00095 |
| Move B back 2 ms | 52 | −.02082 | 17 | −.00266 |
| Move B ahead 2 ms | 53 | −.02054 | 16 | −.00188 |

Moving B by −2 ms changed membership for A lines 348, 867, 880, 1372, 1664, 2619 and 2647. At +2 ms it changed for 295, 867 and 3478. The shifts perturb the existing candidate pairs, preserving prior counts. Later exclusions and full-row screens are retrospective.

## Replay

Python 3.11+, standard library. Supply only the pinned [retagged CSV](../../SOURCES.md#s19a-retagged-deployment) as RETAG.csv. Both programs reject other digests. Dataset terms unclear. No source rows redistributed.

```sh
python3 -I experiments/bend-order/score.py RETAG.csv
python3 -I experiments/bend-order/check.py RETAG.csv
```

[Score](../../experiments/bend-order/score.py) lists the forecasts and alternatives. [Check](../../experiments/bend-order/check.py) rebuilds the cases on a pooled clock and counts integer votes, reproducing the table totals and all five changes. The product and omitted-attempt illustration were added after scoring. No manual scoring.

Next, on new synchronized recordings, identify both sources independently, retain two-click attempts before grouping, and mark follow-up blind to A's rhythm. Check for an opportunity to cancel B3 after the cue reaches B. Count dates where the forecasts actually disagree before testing.
