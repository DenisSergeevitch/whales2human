# Does onset depth add information beyond local movement?

Exploratory follow-up to [T-1065](../../theories/current/spectrum-depth.md) by @alitsvin with Codex. **The gain depends on context and validation
design.** With recent labels as in #1065, the depth update lost on four of
six held-out dates after including activity, movement and orientation.
It helped on four fully scorable deployments when trained on other blocks
of the same deployment. Without earlier spectral labels it helped on five
of six dates. These are associations in reused data. Pressure, dive stage,
caller, sensor placement and propagation cannot be isolated here.

## Prior evidence and comparison

[T-345](../../theories/current/ship-noise-vowel-audit.md) already examined all six dates. The [original study](../spectrum-depth.md) reported .088603 to .080855 on 804 manual calls (8.74% relative reduction).
With depth one minute earlier already included, onset depth saved only
.000241 on 802. [#1066](../spectrum-posture.md)
and [#1067](../spectrum-phase.md)
added pitch or coarse movement *after* depth. Here depth enters last.
[#1043](../sensor-bias.md) shows
receiver effects on different recordings. Those clips cannot calibrate
these deployments.

Equal-date Brier loss, lower is better. Columns use the same rows within
each label panel. The ladder of intermediate covariate sets was inspected
after the full comparison. No earlier label enters the strict no-history
models. History variants match the original conditional question by using
only a completed eligible predecessor with onset in the previous 30 s
and a missingness flag. During testing this assumes sequential access
to earlier true labels even on a held-out day. No test labels fit weights.

| Leave a day out, with history | Manual 800 | Add depth | Automated 693 | Add depth |
|---|---:|---:|---:|---:|
| Rhythm, count, duration and history | .089221 | .081811 | .086224 | .080163 |
| Also local time and activity | .087513 | .083346 | .083504 | .080847 |
| Also vertical motion | .083825 | .086611 | .084291 | .085626 |
| Also orientation | .083506 | .087995 | .089040 | .091218 |

The reversal occurs when motion enters. This does not identify a mediator.
In particular, the simpler rhythm-plus-depth forecast outperforms the
expanded model even without depth on both panels. Redundant predictors,
regularization and shifts between tags can harm the larger model.
Without previous labels the full day comparison is .181767 to .177092
manual and .175337 to .169988 automated. Leaving out each animal including
both Fork days together gives .08612 to .09272 with manual history.

## Day versus within-tag tests

Manual history panel. The last two columns fit only other blocks of the
same tag. Scores are conditional on rhythm being known. They do not predict
an unobserved future call.

| Date, tag | N | Day context | Day +depth | Within context | Within +depth |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 106a | 22 | .07287 | .08640 | 1.0 (1 row) | 1.0 (1 row) |
| 2014-04-24 114b | 28 | .00791 | .01543 | — | — |
| 2015-03-02 061b | 358 | .06172 | .05887 | .05642 | .04251 |
| 2015-03-19 078a | 69 | .11931 | .12459 | .22264 | .22051 |
| 2015-03-26 085a | 191 | .10463 | .10889 | .08870 | .08828 |
| 2015-03-31 090a | 132 | .13459 | .13379 | .18873 | .17777 |

Day loss increased .004489 with depth. Omitting each test date score
leaves increases .002682–.005958. With history, the four fully covered
tags (750 calls) give .139122 to .132268 within tags. Including the
one scorable 106a row as an equal date gives .31130 to .30581.
Automated full-coverage tags (651 calls) give .145867 to .124743.
114b has only one category. 106a has two blocks and only one row can be
tested with two training classes. 119a supplies no eligible panel.
There are only five contributing animals. Automated annotations reuse
the events and are not an independent replication.

## Diagnostic controls, never operational inputs

In the manual day model with history the same context plus depth at
−60 s scored .086905 and +60 s scored .087196, versus .087995 now.
Both offsets together scored .088445 and adding onset depth gave .089377.
Without history the corresponding single-offset scores are .179260 and
.179660 versus .177092 now. Time-shifted depths share movement context
and can be strongly correlated with current depth. Future depth is a
deliberate placebo. Neither offset is used by a primary model. Within
block and coarse phase, depth retains variation, but its SD on 078a
falls from 16.7 to 4.6 m. The data do not establish fixed-phase pressure
comparisons or identify true behavioral state.

## Implementation and limits

Use the [original pinned loader](../caller_state_score.py)
and its S19A, S58B and S06 inputs. Require both diagnostic offsets on all
models, dropping four calls per original panel. Use original regularized
logistic loss with training-only standardization and rhythm vocabulary.
Activity counts and time since prior onset use all earlier marks.
The local clock measures time from the earliest mark within 60 seconds
connected by gaps up to 10 seconds. Also include elapsed deployment time.
Vertical motion uses signed rates over preceding 10 and earlier 20 s,
absolute recent rate, change and ±5 m indicators. This uses relative
pressure changes, not absolute depth. Orientation uses pitch, its recent
SD, heading sine and cosine, and change in the forward axis over 10 s.
These are geometry proxies. Matched audio, gain, beam angle, noise,
range and verified source locations are absent. Same-tag comparisons
hold device constant but cannot hold a changing path constant.

Hold out a whole date, a whole animal, or one within-tag block. Blocks
split only across at least 180 s without eligible calls and a continuous
30 s at depth ≤5 m between 60 s margins. This conservative grouping can
merge dives. It is not a behavioral dive annotation. The threshold is
used for grouping only. Training can use other days or later blocks,
so this tests transfer, not forward deployment. Centered gain is the
difference in squared residuals after removing mean residual by test
block, for evaluation only. Singletons contribute zero centered error.
All comparisons are exploratory, including the no-history and history
contrast. No test identifies a physical cause.

## Replay

Follow the [original input and environment instructions](../spectrum-depth.md#replay).
From the checkout root, write private CSVs to a fresh directory outside the checkout.

```sh
out="$(mktemp -d)/depth"
python3 -IB experiments/depth-context/compare.py ../inputs "$out"
python3 -IB experiments/depth-context/verify.py "$out"
```

[Compare](compare.py) writes predictions, daily and mean losses,
phase scores, depth support and exclusions. [Verify](verify.py)
recounts all 12 model losses in 68 daily rows from 8,778 predictions
across repeated analyses and reports means on fully covered tags.

[Day decomposition](residuals.md) · [#1172](https://github.com/DenisSergeevitch/whales2human/pull/1172). Matching forecast spread recovers .002106 of the .005345 centered manual gain. Ranking improved on four of five mixed-label dates.
