# T02 · Timing the wearer's next coda in 100 ms steps

**Knowing when another voice had just started helped on two of three
later dates.** On 216 returns the model put about 3.9% more probability
on the observed timing, measured by the geometric mean with equal date
weights. But it lost on average across seven earlier dates. Retire the
general prediction under the [original rule](../../experiments/onset-plan.md).
A separate prediction of a return within 200 ms lost on all three later dates.

[Follow-up on six additional dates](#six-additional-recording-dates).
All five scorable dates improved, but only three met the coverage minimum.
The historical check remains inconclusive.

@hikkamisama with OpenAI Codex · [PR #543](https://github.com/DenisSergeevitch/whales2human/pull/543)
· [Replay and case output](../../experiments/README.md#onset-timing-in-100-ms-steps)

## What the forecast knows

Suppose the tag wearer B will start another marked click series more
than one and at most ten seconds after its previous start. Which tenth
of a second will it be? This question concerns **when**, conditional on
a recorded return. It cannot forecast whether the whale will call at all.

The [earlier return clock](../current/return-clock.md) in
[#19](https://github.com/DenisSergeevitch/whales2human/pull/19) used
quarter seconds and a 0.5–6 s window. Its corrected savings were .00005
bits on development and .02724 on transfer. This exploratory check uses
the same recording dates with a wider window, different histories and
a separate test at the other voice's first click. The same two later
dates improved. The samples and time bins differ, so the scores cannot
rank the two methods. This adds no independent encounters.

At each tick from one second onward, predict a start in the next 100 ms
given no return yet. Only earlier marks enter the predictors. Both models
use elapsed time, the wearer's previous interval if available within 20 s,
distance to its predicted return, recent wearer activity, its click count
so far and time since its latest click. They count other starts over the
last five seconds and the preceding fifteen. One model also knows how
long ago the latest other start occurred, in seven bands up to five seconds.
A pools the other annotated roles. There may be multiple animals.

Fit the two penalized logistic models on the other six dates for each
development date, then on all seven to score the later dates. Sum negative
log probabilities in bits across the bins of a return, including the bins
survived. The last bin gets any remaining probability. Lower loss is better.

## What held and what failed

| Date | Returns | History | With timing | Bits saved | Improved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 37 | 5.8950 | 5.8662 | +.02879 | 10 |
| 2014-04-24 | 23 | 5.0732 | 5.1977 | −.12449 | 4 |
| 2014-04-29 | 15 | 4.5575 | 4.5475 | +.00998 | 7 |
| 2015-03-02 | 324 | 5.2539 | 5.2586 | −.00473 | 150 |
| 2015-03-19 | 49 | 5.5869 | 5.5945 | −.00761 | 26 |
| 2015-03-26 | 163 | 5.2233 | 5.1814 | +.04188 | 73 |
| 2015-03-31 | 24 | 5.3330 | 5.3113 | +.02165 | 9 |
| **Development** | **635** | **5.27467** | **5.27960** | **−.00493** | **279** |
| 2016-04-12 | 30 | 5.4933 | 5.3763 | +.11704 | 22 |
| 2018-05-20 | 111 | 5.7050 | 5.6300 | +.07504 | 68 |
| 2018-05-23 | 75 | 5.7830 | 5.8114 | −.02842 | 28 |
| **Transfer** | **216** | **5.66045** | **5.60589** | **+.05455** | **118** |

Equal date weights give the main scores. The later probability ratio is
2 raised to .05455, about 1.039. Pooling individual returns gives savings
of +.00597 and +.04495 bits. March 2 supplied 324 of 635 early returns.
In sw140b_Coda_25, rows 31 → 36 gained 1.209 bits while 41 → 45 lost
1.677. Each pair locates successive wearer calls, with header row one.

The [plan before scoring](https://github.com/hikkamisama/whales2human/blob/ccc203f6ca1162d1199eddab7aa767167ec19e3a/experiments/onset-plan.md)
required at least ten returns per date, average savings of
.01 bits, improvement on at least 5/7 and 2/3 dates respectively,
and wins against at least 975 of 999 timing controls. Development
also required a positive mean after each date deletion. Only transfer
cleared its criteria.

- Rotate the fitted timing effects among bins with a recent A within
  each return. Keep both histories, coarse counts and outcomes fixed.
  **101/999** development and **1/999** transfer draws matched or beat
  the actual gain. The control conditions on each observed interval
  and can break the progression of time. These fractions do not
  measure statistical significance.
- Delay all A timestamps by 100 ms and refit. Savings were −.02083
  earlier and +.04472 later. Omitting each date from the original scores
  gave −.01273 to +.01499 earlier and +.02331 to +.09604 later.
- In [post-result checks](../../experiments/onset-plan.md#after-transfer-diagnostic-checks-only),
  removing one recording at a time gave −.01734 to +.01127 earlier and
  +.04158 to +.07754 later. A date drops out if it loses its only
  recording. Restricting to returns within eight seconds gave +.00205
  on 608 and +.05517 on 203. Dropping intervals with any cross-role
  pulse within 20 ms of either B series gave −.01091 on 419 and +.04105
  on 170. Predictions stayed fixed.
- Bins more than one and up to five seconds after A accounted for
  +.04597 of the +.05455 bits later. These bins lost .01828 earlier.
  This retrospective breakdown cannot identify an optimal delay.

## Did the wearer start within 200 ms?

After the development loss, the positive first age coefficient motivated
a [narrower test](../../experiments/onset-plan.md#second-plan-after-seven-development-dates-before-any-transfer).
Both rules were [fixed before transfer](https://github.com/hikkamisama/whales2human/blob/bc32baa0d953d1c684488acadbce2b674f493d4c/experiments/onset-plan.md). At an A start
1–9.8 s after B and strictly before B returns, freeze all prior marks.
Combine the next two history probabilities using survival, then multiply
the odds of a return within 200 ms by 1.5. More than one cue can precede
the same return. Compare mean squared probability error (Brier score).

| Sample | Returns / cues | Expected from history | History | Raised odds | Dates improved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 51/274 | 24.71 | .18172 | .17123 | 5/7 |
| Transfer | 5/96 | 7.66 | .08034 | .08446 | 0/3 |

Development was inconclusive. April 29 supplied only two opportunities, below
the minimum of five. Random delays of 0.5–2 s left 29 of 999 draws with
an empty date. Of the 970 complete draws, 53 matched or beat the gain.
Delays condition on B still being at risk. Counting hits within 20 ms
as misses left a gain of .00796. The later rule failed even without
this restriction. Moving the cue one second later gave savings of
−.00126 earlier and −.00925 later. On transfer 172/999 random delays
matched or beat the warning. Omitting one later date left losses of
.00227 to .00538. In sw143a_Coda_2, other row 6 raised .051 to .074,
but the wearer's row 5 started 1.106 s later.

## Coverage and limits

Use Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) on
the seven development dates only. Flag both wearer credits on different
tags of one date with identical counts and all gaps within 2 ms (90 rows)
before choosing one view. Block disputed histories or targets without
bridging them. Hold every view of a date together. Transfer uses Assayag
et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a only and
Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings). Follow the
[launch omissions](../../experiments/README.md#other-recordings) and
exclude ten more sheets for nonbinary labels or disputed assignments
as in [T-108](early-entry.md). Some retained recordings have one role.

| Sample | Clicks | Codas | Recording groups | B starts | No next mark | Outside window | Blocked | Used |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier | 13,891 | 2,453 | 101 | 860 | 71 | 67 | 87 | 635 |
| Later | 2,902 | 533 | 31 | 275 | 29 | 30 | 0 | 216 |

The scored returns span 57 and 27 groups. We also screened starts
within 2 ms of a competing marked click, dropping 26 earlier and three
later A onsets and blocking affected B histories and targets. These
checks use full annotations retrospectively. Microsecond rounding cannot
establish timing precision. A recording does not establish a direct
path or receipt, and gaps in annotations cannot establish silence.

Codex designed and ran the analysis locally before opening this PR.
A second calculation rebuilt the bins from source locators, verified
all 370 immediate opportunities and outcomes, and reproduced all 851
timing gains within .00000032 bits by Newton updates. It uses the
first analysis's B selection. Adjacent intervals share histories.
Shared activity, movement, echoes or annotation practice may explain
the result. Test a frozen rule on new localized pairs with verified
arrivals, movement of both whales and continuous coverage.

## Six additional recording dates

**The direction repeated on all five scorable dates. The confirmation
test is inconclusive.** Only three of the six dates reached the planned
minimum of ten returns each. Across the 83 usable intervals, knowing
the other onset improved 54 forecasts. The average saving was .19479
bits per return with equal date weights, or .16536 pooling returns.
The earlier seven-date failure still stands.

[Plan committed before scoring](https://github.com/hikkamisama/whales2human/blob/e3f8193516fea8d106b0b302be50f1019452323a/experiments/onset-plan.md#pr-543-follow-up--additional-recordings)
· [Reproduce the challenge](../../experiments/README.md#onset-challenge-on-additional-dates)

### Which observations are independent?

These six [S01](../../SOURCES.md#s01-dominica-dialogues) dates are
outside both the seven training dates and the three original transfer
dates. They remain part of the same archive, and [F04](dive-state.md)
already used them for a different question. Treat this as a historical
test on separate recordings. The [S81A](../../SOURCES.md#s81a-april-annotations)
workbook supplied no further date. Its recording prefixes matched S01
plus the already used April 2016 tag sw103a.

Recreate both forecasts using only the same 635 training intervals.
Keep the 100 ms clock, eligibility, weights and score unchanged.
Take the [T-131 views](../../experiments/continuation.py) fixed in
advance, screening all nine tags for duplicate credits first.
A return with A means at least one forecast bin had an eligible
other start in the previous five seconds.

| Date | Tag | Returns | With A | History | With timing | Bits saved | Improved |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 091b | 26 | 23 | 5.55879 | 5.33220 | +.22658 | 17 |
| 2015-04-07 | 097a | 12 | 10 | 4.56460 | 4.27599 | +.28862 | 9 |
| 2015-04-10 | 100b | 31 | 29 | 5.44553 | 5.39167 | +.05386 | 18 |
| 2016-04-24 | 115b | 5 | 5 | 5.49307 | 5.25727 | +.23580 | 4 |
| 2016-05-12 | 133b | 0 | 0 | — | — | — | — |
| 2016-05-13 | 134a | 9 | 7 | 4.85020 | 4.68112 | +.16908 | 6 |
| **Scorable dates** | | **83** | **74** | **5.18244** | **4.98765** | **+.19479** | **54** |

The six views contain 3,290 clicks in 592 series across 40 recording
groups. Of 149 wearer anchors, 19 lacked a next mark, three fell
outside the window and 44 failed the credit or collision checks.
Nineteen wearer rows across the nine tags had potential duplicate
credits. Twelve other-role starts in the primary views were excluded
for competing clicks. Sixteen groups contributed scores. The only
wearer mark on 133b (S01 row 3652) had no next wearer mark.
Rows 2783 → 2786 in sw091b002_13142 saved 1.236 bits. Rows 3052 → 3054
in sw100b002 lost 1.154 bits.

### Challenges to the gain

- Omitting each scorable date left +.17133 to +.23002 bits. None of
  999 within-return rotations matched the gain. Delaying A by 100 ms
  cut the saving to +.06311 and 35 rotations matched or beat it,
  missing the planned 975 wins for that sensitivity. The controls
  condition on each observed interval. They do not give a population
  significance level.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) focal IDs link
  097a to the training wearer on 119b. The other four scored tags,
  with IDs absent from the seven training views, saved .17133 bits
  across 71 returns. This cannot exclude recurring non-wearers.
  The first command stopped before scoring on blank 133b focal flags.
  Skip blanks for ID lookup only. S01 still determines eligibility.
- Switching all three paired days together to 091a, 100a and 133a
  gave +.12981 bits on 107 returns, with five of six dates improving
  and a loss of .04087 on 100a. This reuses encounters. No alternate
  tag fills the primary sample's missing date.
- [After scoring](../../experiments/onset-plan.md#after-the-challenge--attribution-and-timing-checks),
  deleting any one recording left +.16853 to +.21197 bits. Removing
  returns with competing pulses within 20 ms left +.13544 on 41.
  Removing the 17 returns with A starting within 250 ms before B
  left **+.06159 on 66**, with four dates improving. This selection
  uses the outcome. It cannot determine when B prepared to start.
- Bins within one second of A contributed +.10562 bits, the next four
  seconds +.09564 and bins without a recent A −.00647. Across whole
  intervals, those with any recent A saved .22629 on 74, while the
  remaining nine lost .02456 across four dates. The models estimate
  their shared predictors separately, so they can differ without A.

### A separate recording without a verified wearer

Use the [S05 birth encounter](../../SOURCES.md#s05-birth-encounter)
only as an annotation control. As in [#159](third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test),
assign B when no earlier series is still active, counting touching
endpoints as overlap and breaking onset ties by row. This reconstructs
**all 5,731 binary labels** from timing and row order. No persistent
wearer is established. The 17 segments on 8 July 2023 count as one
encounter and contribute nothing to the table above.

Of 3,969 apparent B starts, 17 lacked follow-up, 523 were outside the
window and 710 were blocked. On 2,719 returns the timing model lost
.03964 bits (6.26872 → 6.30836). This does not resolve source
assignment in the tag data.

The second implementation separately enumerated all 164 additional
tag intervals across both sets of views and all 2,719 control intervals.
It reproduced the gains within .000003 bits using the published S05
column instead of the reconstructed labels. The original replay is
unchanged. Confirmation still needs new, independently attributed
recordings with adequate coverage on every date.
