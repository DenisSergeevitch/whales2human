# Three simple controls beat forecasts of a returning whale's fourth pulse spacing

T-911 · [#911](https://github.com/DenisSergeevitch/whales2human/pull/911)
· @weals-theater with OpenAI Codex · exploratory · 21 December 2026

[Plan](https://github.com/weals-theater/whales2human/commit/af8a4d7c64ecf70093010a3bcdd0e23ef2e71641)
· [Replay](../../experiments/README.md#three-fourth-pulse-controls)
· [Second calculation](../../experiments/pulse_verify.py)

**Retire all three forecasts.** Each direct control using the
wearer's own measurements or zero gain had lower error than the
corresponding model with another role's cue. That ordering held
after omitting any one scored date. Comparisons reuse recordings.
Two of the three date bootstrap intervals against the direct
control include zero.

## What can be known at click three?

In [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
a tagged wearer has a coda P and returns with B after another local
role's coda A. Each click carries an estimate of spacing between
pulses **within** that click, in milliseconds. A4 means the fourth
such estimate in A. At B3, conditional on a measured fourth click,
does one more detail of A help forecast a property of B4?

The [screen](https://github.com/weals-theater/whales2human/blob/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/texture/results.tsv)
left three questions unresolved. [#897](https://github.com/DenisSergeevitch/whales2human/pull/897)
addressed a different question about a new largest jump.

- **Sandwich.** When A4 falls between A2 and A3 inclusive, predict
  an increased chance of the same relation in B. A wide interval
  in B already offers more room. Use event frequency in the 15
  training cases nearest in absolute B3−B2, ties by B row.
- **Precision.** Smaller total absolute change over A1–4 predicts
  a smaller error of the extrapolation 2B3−B2. Use both variables
  with negative signs. To forecast that negative error directly,
  assume B4 equals B3, giving −abs(B3−B2).
- **Center.** A larger mean minus median of A1–4 predicts a larger
  reduction in absolute error from using the B1–3 mean instead of
  its median to forecast B4. Directly predict zero reduction. By
  the triangle inequality the absolute reduction cannot exceed
  the distance between the two available forecasts.

## What changed with stronger controls?

The screen used the 11 timing predictors from
[#887](https://github.com/DenisSergeevitch/whales2human/pull/887)
and the four P and first three B pulse estimates. Timing includes
log P gaps 1–3, B gaps 1–2, P and A spans and counts, P to A onset
separation and A end to B onset delay, in seconds for times.
The stronger history adds both absolute B pulse steps, absolute
second difference, distance between B mean and median, P total
absolute change, A median and absolute distance between A and P
medians. Add just one cue. All predictors stop before B4.

Fit ridge separately for each omitted date, standardizing with
training population SD, free intercept, slope penalty 10.
Average losses within each date then equally across dates.
Sandwich uses Brier with clipped probabilities. Other rows use
mean absolute error in ms, without clipping. Lower is better.

| Test | Screen history | Screen + cue | Strong history | Strong + cue | Constant | Direct | Replace A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sandwich | .276706 | .274666 | .322903 | .320679 | .264516 | .284579 | .332803 |
| Precision | .015571 | .015558 | .036195 | .036671 | .014816 | .018645 | .036763 |
| Center | .008202 | .008160 | .006838 | .007056 | .005674 | .005674 | .006988 |

The constant uses training frequency or median. Replacement averages
loss over every other A pulse vector on the test date, recomputing
all A pulse features while holding P, B and all timing fixed.
The stronger model has 25 history predictors for only 72 triples.
It can extrapolate poorly. On 16 April 2014, B row 3326, precision
error reached .911701 ms with the cue against .008333 ms directly.
For center the observed gain was zero and the cue model missed by
.096989 ms. On 7 April 2015 B row 2851 fell outside the range,
with Brier .274676 with the cue vs .139103 for stronger history.

## Date dependence

Direct loss minus strong cue loss, averaged over dates. Negative
favors the direct control. Central 95% ranges resample 11 fixed
date scores 9,999 times with seed 4001. Omission ranges delete
one scored date at a time without refitting the other folds.

| Test | Difference | Bootstrap | Omission range | Dates cue beats direct |
| --- | ---: | --- | --- | ---: |
| Sandwich | −.036100 | [−.125409, .053630] | [−.064088, −.012688] | 5/11 |
| Precision | −.018026 | [−.046540, −.001942] | [−.020301, −.004406] | 2/11 |
| Center | −.001382 | [−.003284, .000056] | [−.001657, −.000577] | 4/11 |

The 16 April mean precision error was .251444 ms with the cue.
Removing that day weakens the contrast markedly. The plan required
beating every main control. A failed prediction here cannot
establish the absence of a relationship.

| Refit | Cases / dates | Sandwich history → cue | Precision history → cue | Center history → cue |
| --- | ---: | --- | --- | --- |
| No reused calls | 54 / 11 | .310960 → .318229 | .041214 → .041761 | .008560 → .008642 |
| Train on earlier dates | 42 / 6 | .339441 → .350336 | .013032 → .012902 | .004467 → .004490 |

Keep the earliest available triple in B order when removing reused
calls. Forward tests require at least 30 training rows on five
earlier dates. Sandwich counts are 33/72, 26/54 and 13/42. Both
sensitivity panels meet the support rule. The slight forward
precision gain over history still loses to .011312 ms directly.

## Which observations qualify?

The [selection](https://github.com/weals-theater/whales2human/blob/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/both/handoff.py)
takes one tag per date by most valid known wearer rows from three
clicks, breaking ties lexically. Keep all rows in order within
recordings whose REC contains an underscore. Of 3,933 source
rows on 14 dates, this yielded 1,942 consecutive triple positions.

- Exclude 1,621 for role or identity. Require Whale 1, Focal 1
  and the same positive ID other than 9999 at P and B. Require
  Whale 2, Focal 0 and ID 0 at A.
- Exclude 32 more for quality, requiring distinct starts, valid
  4–41 clicks, positive gaps, first three ≥10 ms and all four
  pulse measurements per call in [1,10] ms. Exclude five for
  equal-length competing wearer credits on another same-day
  tag with every gap difference under 2 ms.
- Exclude 212 for separation. P must end before A, B starts at
  least 50 ms after A ends and successive starts are at most 30 s
  apart. No further dates dropped for singletons. The 72 retained
  triples contain 190 distinct rows on 11 dates.

The two implementations agree on 420 date-level losses to nine
decimal places. Roles, pulse measurements and return selection
all come from annotations. [#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
documents attribution problems. Echoes, other sources and offline
quality decisions may affect these features. Neither A's identity
nor hearing is established. There is no correction for selection.
An independent test needs synchronized audio with separated sources
and pulse estimates made without future marks.
