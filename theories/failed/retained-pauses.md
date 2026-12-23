# An onset advantage did not transfer to complete May windows

T-866 · [#933](https://github.com/DenisSergeevitch/whales2human/pull/933)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory.

[Plan](../../experiments/retained-pauses-plan.md) ·
[Why two fits disagreed](../../experiments/retained-pauses-separation.md) ·
[Run and check](../../experiments/README.md#retained-pauses).

Does knowing when a nonfocal series began help predict the next marked
start by the tag wearer, compared with tracking the clicks marked so far?
In [#925](https://github.com/DenisSergeevitch/whales2human/pull/925)
onset age led by .02406 bits per gap on seven reused dates. Both that
comparison and [@maxoon-netizen's #866](https://github.com/DenisSergeevitch/whales2human/pull/866)
required a subsequent wearer start within 30 seconds.

Here we required 30 seconds of recording even if a return occurred
immediately. **Onset age lost by .02417 bits per window** on the
two May dates. The exact loss depends on the solver. Two fast returns
fell where training had none. Giving the models identical scores for
that first half second still left a loss of .00791. The evidence cannot
attribute the failure to keeping long pauses.

## What was predicted

Fit once on seven development dates of Assayag et al. and DSWP
[S19A](../../SOURCES.md#s19a-retagged-deployment), 13 tags, 991 gaps
and 17,417 quarter seconds. Use the [same training code](../../SOURCES.md#s933c-timing-code)
and conditioning, with no May fitting. Test on Gubnitsky et al.
[S04](../../SOURCES.md#s04-may-recordings), 20 and 23 May 2018.
These dates are separate from training but extensively studied here.
Unlike [#794](https://github.com/DenisSergeevitch/whales2human/pull/794)
and [#864](https://github.com/DenisSergeevitch/whales2human/pull/864)
we start at a **given end** and transfer the earlier coefficients.
Use the same May predictions to compare all windows with just those
known to have another start.

B means a series credited to the wearer, A pools the other local
credits. Starting at B's last click, predict a new B start in
each upcoming quarter second, including the left edge. Stop at its
first occupied bin or 120 bins. Update A from marks strictly before
the clock. Sum Bernoulli log scores in bits per window. A positive
difference favors Start. Give dates equal weight.

- M0 uses elapsed time, B count and duration, prior gap or missing
  flag and recent B rate. M1 adds 30 s A rate and absence.
- Add one of three clocks to M1. Start tracks the most recent A
  onset. Prefix uses any A activity within 250 ms and time since
  the latest provisional end after that much pause. A row can
  become active again. Click tracks the latest pooled A click.
- We grant row grouping, roles and the prior B end. We have no
  identified partner, source separation, propagation correction,
  independent arrival, movement or verified hearing. A shared cause
  or a bout already in progress remains possible.

## What counted

Check 27 pairs of launch files. Exclude eight sheets with incomplete
or mixed labels and disputed sw140b 27 and sw143a 8. The launch set
already omits b19/21/26 with overlapping views. In 17 files with
399 rows there were 228 B credits. Drop sw140b 25 row 52 because
B54 starts before it ends. Drop another 25 and 28 anchors by date
for short follow-up. One file (sw143a 1) contributes no full window.

| May | Complete | New B | No new B (files) | Bins scored | Horizon past last mark |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 | 105 | 101 | 4 (3) | 2,343 | 10 |
| 23 | 69 | 65 | 4 (4) | 2,017 | 8 |

Of 18 horizons extending past the last mark of either role, 16 paths
stopped early with a hit. Of eight windows without a B return, six had
another B start 44.90–136.86 s later. The two without any subsequent
B were sw140a 2 row 28 and sw143a 7 row 55. File length does not
establish complete annotation or silence
([#890](https://github.com/DenisSergeevitch/whales2human/pull/890)).

## The frozen test failed

The count requirements held. The joint rule required Start to beat
Prefix by at least .02 bits on average, beat it and M0 and M1 on
each date, and exceed the 95th percentile of shifted controls.

| Start minus | 20 May | 23 May |
| --- | ---: | ---: |
| M0 | +.007902 | −.011969 |
| M1 | +.162045 | −.032369 |
| Prefix | +.001454 | −.049792 |
| Click | +.051589 | −.057344 |
| Prefix, per 1,000 scored bins | +.06515 | −1.70334 |

Prefix had the best mean log score (−5.91248 vs −5.93665 Start and
−5.93462 M0). For Start minus Prefix the event and waiting terms per
window were +.02719 and −.02574 on 20 May, −.03473 and −.01507 on
23 May. Shift all A onsets together in each file by 25–75% of its
length, wrapping starts and preserving each train. Keep B fixed.
109 of 199 such controls matched or beat the observation (95th
percentile +.02810). Shifts disturb local activity and file edges.
These two dates cannot establish population precision.

| Subset against Prefix | 20 May | 23 May |
| --- | ---: | ---: |
| Returns alone | −.007811 | −.080601 |
| No return alone | +.235397 | +.450859 |
| Return contribution per full window | −.007514 | −.075929 |
| No return contribution per full window | +.008968 | +.026137 |

Dropping one contributing file at a time gave −.05736 to +.15444 on
20 May and −.06297 to +.02076 on 23 May. Removing sw143a 7 alone
changed the second date's winner. The largest individual loss across
that date came in sw143a 2 row 4 (−1.498 bits). The largest loss on
20 May was sw140b 25 row 62 (−1.831 bits).

## Two fast starts expose an empty training interval

The first calculation suggests that keeping nonreturns changed the
winner on 20 May. A separate Newton fit instead gave +.024997 for
returns and +.033001 for all windows that day. It gave −.049742 on
23 May, mean −.008371. Both fits failed the rule. We preserved
[the original scorer and a diagnostic plan](https://github.com/weals-theater/whales2human/commit/3ff54989a97606b7cb55658131e30c1b6308e3f8)
before running the following checks.

Development events by elapsed band were 0, 4, 25, 655, 231 and 76
in 1,982, 1,982, 3,914, 5,606, 2,357 and 1,576 bins. The shortest gap
was .8478 s. The first intercept is unpenalized. Lowering it improves
the likelihood at every finite value because every first-band training
outcome is zero. Different stopping rules assign different tiny
probabilities. In the limit both models give zero probability to a
hit, leaving their log score difference undefined. Neither the
development nor the seven reused dates of #925 had such a hit
(0/1,982 and 0/512). Tiny waiting probabilities can still differ.

Both May hits in this band were in the second bin of sw140b 25.
The gaps are measured from the previous B end at 60 kHz.

| B rows | Clicks | Previous gap (samples) | Gap (samples, ms) | Following gap (samples) |
| --- | --- | ---: | ---: | ---: |
| 13→15 | 6→9 | 50,223 | 22,745, 379.08 | 145,782 |
| 62→63 | 6→6 | 66,368 | 24,061, 401.02 | 178,801 |

These labels might also reflect segmentation. No relabeling. The
original first intercepts for Start and Prefix were −17.266 and
−16.155. The two hits together cost Start 3.41443 bits, or .03252
per 20 May window. Early waits added only .00000023 per window
(.00000019 on 23 May). Two exploratory checks kept every window.

1. Tie first-band contributions and retain every later prediction.
   Start minus Prefix becomes +.033972 and −.049792. Returns alone
   give +.025995 and −.080601.
2. Add half a hit and half a wait at the first baseline intercept
   with standardized features zero. Keep scales and slope penalties.
   The first intercepts become −8.553 and −8.572. Start minus Prefix
   becomes +.032372 and −.049720, mean **−.008674**. Returns alone
   give +.024370 and −.080446, nonreturns +.234425 and +.449586.
   Again 109/199 shifts are at least as high (95th percentile +.04362).
   Click leads this fit overall (−5.79843 vs −5.81756 Start).

Neither check retains the apparent change of winner from including
nonreturns. No biological rate is implied by the half-count.

## Coverage and attribution checks

Each cell gives 20 May then 23 May. Scores are Start minus Prefix.
All extra checks are descriptive.

| Selection | Windows (hits) | Original | Half-count |
| --- | --- | --- | --- |
| Omit sw140a 15 and 16 | 88 (86), 69 (65) | −.00333, −.04979 | +.03356, −.04972 |
| Full 8 s | 128 (109), 89 (71) | −.00363, −.06881 | +.02180, −.06872 |
| Up to 30 s, all whole bins | 130 (118), 97 (86) | +.00794, −.03957 | +.03295, −.03953 |
| Short windows alone | 25 (17), 28 (21) | +.03516, −.01437 | +.03536, −.01441 |

After dropping the two files with disputed cross-tag credits, both
20 May nonreturns came from one file, below the support requirement.
Fifteen short paths without a mark are censored before 30 s. They
do not count as full nonreturns.

Independent Codex calculations rebuilt the sheet clocks, training
features and Newton fit from the inputs. Before stabilization, absolute
path scores differed by 9.75–18.70 bits on the two rapid returns and
by at most .00805 elsewhere. With the half-count, all 174 keys, events
and lengths agreed and all five scores agreed to within 5.1e−9 bits
per path. A separate shift implementation using the parent training
features checked all 199 contrasts under each fit. This checks the
arithmetic on the same recordings. The next test needs continuously
reviewed new encounters, known sources and training support for rapid
returns before interpreting even a successful timing forecast.
