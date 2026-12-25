# T-695 · Raising the early stroke share lost on all four pairs

A feeding buzz on A's tag prompted a four-percentage-point increase
in the fraction of B's next four stroke counts expected in the first
two minutes. Error rose from **9.03 to 9.38 percentage points** with
equal weight per deployment. All four held-out pairs lost, including
when each B supplied at most one decision every eight minutes.

@weals-theater with Codex · [#695](https://github.com/DenisSergeevitch/whales2human/pull/695)
· [plan d315491](../../experiments/stroke-share-plan.md)
· [replay](../../experiments/README.md#early-stroke-share).
[#483](https://github.com/DenisSergeevitch/whales2human/pull/483)
forecast stroke range and [#570](https://github.com/DenisSergeevitch/whales2human/pull/570)
the order of peaks. An early share can change without either changing.

## One held-out pair at a time

Use [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen,
Isojunno and the 3S-2019-OPS teams. Follow the [T-368 groups](../../experiments/buzz-direction/README.md)
and the [device audit](two-tags.md). Both directions of an encounter
stay together, including overnight recordings. No 248, 250 or 253
double or repeated deployments. Earlier work used all four pairs.
These are exploratory tests of a new rule with separate training
and scoring groups.

At B's minute start t use A's latest minute boundary u ≤t and
four complete previous minutes on each tag. A's marked buzz bin
begins at u−2 and ends at least 60 s before t. Require both
boundary depths ≥100 m. Predict the fraction of B's strokes during
the next four minutes that occur in the first two. For each held-out
pair find the 25 nearest histories from the other three pairs by
sum of absolute feature differences. Use both depths /500, changes
over four minutes /200, B's four stroke counts /5, B's four buzz
flags and A's four-minute stroke total /20. Break ties by B tag
then row order. The reference is their mean observed share. Add
.04 up to one on the cue. Also add it always or on the older A
bin beginning u−4. No future minute enters these features.

Of 8,774 B minutes, 3,450 lacked room or a current A boundary,
1,366 lacked baseline or history, 1,929 failed depth and 28 lost
follow-up. No zero totals remained. There were 2,001 forecasts
including 909 marked. Minutes and opposite directions overlap.

| Held out | Marked / used | Mean absolute error | Add on cue | Always add | Older cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 431/915 | .07796 | .08259 | .08572 | .08125 |
| 244a/245a | 76/290 | .11081 | .11316 | .11813 | .11386 |
| 255b/c | 204/455 | .09491 | .09783 | .10072 | .09789 |
| 259a/b | 198/341 | .07737 | .08163 | .08464 | .08301 |
| Pair mean | | .09026 | .09380 | .09730 | .09400 |

On 241a row 27816 the target was .46154. The adjustment moved .47800
to .51800 and added .04 error. Row 27815 went the other way, from
.51885 to .55885 against .58333. These neighbouring forecasts share
most of their outcome minutes. The independent program joins by
integer clock keys and reorders the training rows by direct feature
differences. All four sets of scores agree to seven decimal places.

## What failed

The planned gain was ≥.005 with improvements in at least three
pairs. Instead, omitting each pair's score gave gains from −.003935
to −.003176. The 300 spaced decisions gave .07973 → .08212. All
pairs lost on marked cases, when B already had more than half its
prior strokes early, and otherwise. The cue beat always adding and
barely beat the older mark on average. Neither comparison rescued it.

Tags distinguish separate wearers and analysts marked buzz starts.
Individual paths, echoes, receipt, exact onset and prey conditions
remain unknown. [#700](https://github.com/DenisSergeevitch/whales2human/pull/700)
checks how two devices on one whale count strokes. Its pairs are
excluded here. A new test needs calibrated stroke timing on other
encounters before attributing any change in effort to a sound.
