# W01 · Does a rising prefix improve the ninth-click forecast?

**The timing-order feature increased average prediction error across dates.**
The planned verdict is inconclusive. With 9,999 bootstrap draws and seed
20261222, the upper limit was +0.020155 bits per row, just above the +0.020000
cutoff for ruling out the target gain. The decision at that cutoff is
sensitive to bootstrap Monte Carlo variation. With the same predictions
and draw count, 135 of 200 post hoc seeds (0–199) put the upper limit below
the cutoff, with limits from +0.018065 to +0.021270. At 200,000 draws per
seed, all five post hoc seeds (200–204) placed it below the cutoff
(+0.019606 to +0.019938).

[T03](endings.md) · [W01](../../discoveries/closing.md) ·
[#1500](https://github.com/DenisSergeevitch/whales2human/pull/1500) ·
@SeiOkami with OpenAI Codex · 22 December 2026

## What could the ninth click tell us?

The forecast starts at click nine and asks whether at most two more marks
remain in the annotated train. The baseline sees W01 opening pace, elapsed
time, the continuous ninth gap and its W01 threshold, the eighth gap and
the sizes of gaps six and seven. The expanded model also sees whether
intervals grew from click six through eight, and the size of the change
between the first two of those gaps. It uses the signed log ratio of gaps
seven to six only when gap eight is the largest. This compares gradual
rises with dips and rebounds after accounting for the same recent gap
magnitudes and the most recent earlier gap. The W01 pace feature can
retain some order information.

We used all nine-click prefixes that pass the W01 opening screen in the
pinned [S02 v2](../../SOURCES.md#s02-pacific-codas) catalogue from Hersh et
al. and the Pacific field teams. Of 24,237 rows, 37 have incomplete or
conflicting dates, 22,133 lack nine clicks and 1,713 fail the opening.
The 354 eligible rows include 258 near ends across 56 dates and 14 years.
Eighteen dates contribute one row each. Each probability comes from a model
fit on other years. Both fits add half the sum of squared coefficients
on standardized predictors to the summed natural-log loss and leave the
intercept unpenalized. Both models use only the prefix. Every prefix kept
the same features when its later gaps were removed or changed. The source
lacks an independently identified caller or recipient and verified audio
coverage after the annotated end.

## Prediction errors

| Weighting | Baseline loss | Adding order | Gain (baseline minus expanded) |
| --- | ---: | ---: | ---: |
| Equal weight by date | 0.726148 | 0.751358 | −0.025211 |
| Equal weight by row | 0.629220 | 0.623771 | +0.005449 |

Loss and gain are in bits per row. The fixed-prediction 95% date bootstrap
interval for the primary gain is [−0.076195, +0.020155]. Every deletion of
one date or one year left a negative equal-date gain. Omitting the largest
date (34 rows) gave −0.026289. The date resampling describes archive
stability under date exchangeability. Reused recordings, repeated whales
and potentially linked dates limit generalization.

The order feature was nonzero in 277 rows on 48 dates in all 14 years. The
expanded model assigned a positive coefficient in all 14 folds and had
lower loss on 207 rows and higher loss on 147. A positive ascending feature
was present in 137/152 near ends and 5/7 longer rows among ninth-click triggers.
Among prefixes with no ninth-click trigger it was present in 80/106 near ends
and 22/89 longer rows. This direction alone did not yield better forecasts
across dates.

In source row 19388, the rising feature accompanied three or more later
marks, and the near-end probability rose from 0.818 to 0.946. The largest
individual loss increase was row 21732, where the feature was zero and the
expanded model lowered the near-end probability from 0.636 to 0.181. That
row had at most two marks left. The [replay](../../experiments/README.md#w01-ninth-click-prefix-order)
can generate the complete local row audit, including every increased loss.

## Scope and next test

The [frozen plan](../../experiments/w01-prefix-rise-plan.md) at
`cb049f30d619bcccb219f464477c9713c19bfdc9` targeted an improvement of
+0.02 bits per row and required the improvement to hold across dates.
The implementation was frozen at `2ab55120439f5d5fc7a5913255f8e3ea65900a6c`.
A separate parser and SciPy fit reproduced all 354 row identifications and
probabilities within 0.000000029. This is a forecast of row endings on
known encounters. To distinguish progressive slowing from how the archive
was segmented, score the same prefix comparison on new continuous audio
with annotation of boundaries blinded to the forecast and with enough
coverage to follow each train.
