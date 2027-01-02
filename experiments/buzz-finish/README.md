# T-339 · When the next buzz starts before the first ends

**On the published clocks for 2 September 2019, the entire first buzz of the target minute
fits inside the other tag's buzz.** At the start of the minute on
244a, the last complete minute on 245a had ended 6.2 seconds earlier.
The single buzz it marked ran from 7.399 seconds before the forecast
to 34.091 seconds after. The buzz on 244a began at +21.341 and ended
at +29.641 seconds. It started **12.750 s before the other buzz ended**.
Even with five seconds of relative error the lead is at least 7.750 s.
A fifteen-second error could reverse that order.

This is one of 973 pairs of minutes with marks on both tags. The
[T-339 forecast](../../theories/failed/buzz-copy.md) asks about a
**start**, so using that marked minute was legitimate on the published
clocks. Using the full duration as if known then would be premature.

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit
on reused records · [plan](plan.md) committed as `7de8da1af4` before
local scoring and independent recount. Both preceded the
[#4313](https://github.com/DenisSergeevitch/whales2human/pull/4313) draft. I checked the end of the buzz on 244a afterwards.
See the [movement and hunting guide](../../theories/current/listener-summary.md)

## Two different deadlines

At the start of each B minute, compare B's chance of starting a
feeding buzz after a start on A's last complete minute with its chance
after no marked A start. Keep the two previous B marks, its depth class
and its vertical trend fixed within each direction. With
[repaired marks](../buzz-marks/README.md), B started in 973/3,183
versus 2,157/8,612 minutes. Adjusting for that history as in T-339
gives **+2.324 percentage points**.

For each double positive compare the latest end among A buzzes
starting in the selected minute with both the forecast time and the
first B start. Hold the original denominators, histories and control
outcomes fixed. If a double positive fails a deadline, give it zero
credit for a B start. In a stratum with n1 marked A minutes and n0
unmarked, that costs n0/(n1+n0) in the weighted numerator. This is
a worst-case deduction for a particular interpretation of the excess.
It is not a forecast made with knowledge of the future.

| First overlap | Directed targets | Both marked | A still running at forecast | B started before last A end | Adjusted excess, points | After discounting those B starts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 4,467 | 120 | 5 | 2 | +1.143 | +0.858 |
| 2017-07-01 | 559 | 11 | 0 | 0 | −0.745 | −0.745 |
| 2017-07-05 | 536 | 15 | 4 | 0 | −0.601 | −0.601 |
| 2019-08-29 | 1,981 | 244 | 0 | 0 | +9.211 | +9.211 |
| 2019-09-02 | 602 | 44 | 4 | 1 | +0.213 | −0.520 |
| 2019-09-12 | 3,171 | 400 | 31 | 5 | −2.902 | −3.292 |
| 2019-09-16 | 479 | 139 | 0 | 0 | +21.013 | +21.013 |
| **Pooled** | **11,795** | **973** | **44** | **8** | **+2.324** | **+2.075** |

In 36 of those 44 pairs, **the last A buzz ended between the two deadlines**. Removing credit
for all 44 leaves +0.905 points. Of the eight that ran past B's first
start, six had an earlier A buzz that had already ended. Discounting
only the two where no A buzz in that minute had ended leaves +2.265.
One is the example above. The other crosses separate experiments.

Here are all eight. Row numbers count from one within each original
mtab, not R row names. A minus sign means B started before A finished.

| A → B | A row | B row | First B start minus last A end, s | Earlier A end available before B? |
| --- | ---: | ---: | ---: | --- |
| 199a → 199c | 2009 | 4117 | −0.100 | yes |
| 199a → 199c | 2012 | 4120 | −1.300 | yes |
| 245a → 244a | 6286 | 5655 | −12.750 | no |
| 254a → 255c | 13943 | 15369 | −3.690 | yes |
| 255c → 254a | 15307 | 13883 | −0.910 | no |
| 255c → 254a | 15596 | 14172 | −0.300 | yes |
| 255d → 255c | 15835 | 15375 | −4.490 | yes |
| 255d → 255c | 15955 | 15495 | −0.400 | yes |

## How much could the order matter?

Keep the selected minutes fixed. For relative error up to D, a
margin below −D is certainly early and one at most D could be early
or tied. Deduct all possible cases for the lower end of the range,
only certain ones for the upper. The cases need not all reverse under
a single shift per recorder. These are outer bounds on this accounting
exercise, neither fitted clock corrections nor confidence intervals.

| D | Early at B start, count | Remaining points | Early at forecast, count | Remaining points | Early even against first A end, count | Remaining points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 s | 8 | +2.075 | 44 | +0.905 | 2 | +2.265 |
| 5 s | 1–14 | +1.884 to +2.279 | 16–74 | +0.098 to +1.882 | 1–8 | +2.074 to +2.279 |
| 15 s | 0–37 | +1.139 to +2.324 | 2–141 | −2.053 to +2.225 | 0–24 | +1.546 to +2.324 |

At ±15 s even the *minute boundary* could be later than forecast in
2,429/11,795 targets (1,860 at ±5 s). The ranges above do not
guarantee that the same cue would be available live. They address
the published pairings, without snapping the clocks together.

At the first B start, even discounting all 37 cannot erase the pooled
excess. **Without 29 August that conclusion no longer holds**. Across
the seven omissions the nominal discounted result ranges from +0.303
to +4.162 points. Only omitting 29 August takes the ±15 s lower end
below zero (−0.865 to +0.614). That day's 244 double positives have
no order ambiguity even at ±15 s. The [parent's dive synchrony
check](../../theories/failed/buzz-copy.md#after-scoring-two-whales-diving-in-step)
offers a different reason the day carries so much weight.

| Alternative | Targets | Both marked | Early at B start | Points before → after nominal deduction |
| --- | ---: | ---: | ---: | ---: |
| Original flags | 11,795 | 881 | 8 | +2.647 → +2.393 |
| Exclude affected dives | 11,058 | 881 | 8 | +2.715 → +2.445 |
| Exclude 254a in either role | 10,037 | 806 | 5 | +3.674 → +3.482 |
| Also stratify on A depth, omit 255d | 11,090 | 821 | 6 | +1.822 → +1.587 |
| Use A one minute earlier | 11,788 | 952 | 0 | +1.301 → +1.301 |

The earlier minute retains a positive association without any overlap.
It can still capture the same feeding bout. Removing 254a excludes
a [different experiment](../../theories/failed/norway-pair-separation.md).
The apparent reversal on 2 September depends on one target. No new
significance test, copy-rate bound or change to T-339's verdict follows.

## Coverage and replay

[The plan](plan.md) lists all tag groups, clocks, hashes and eligibility
rules. Of 26,036 directed candidates, the successive losses are 50 for
short history, 1,200 unknown B marks or depths, 9,887 absent A rows,
189 unknown A marks and 2,915 outside baseline. The 11,795 retained
pairs use 8,006 distinct B minutes. All dates qualified. Considered
separately after eligible histories and current depth, follow-up lost
7 marked and 10 unmarked A cases. Missing marks cannot imply silence.

[Isojunno and the field teams](../../SOURCES.md#s148m-norwegian-minute-records)
and [Wensveen et al. and 3S-2019-OPS](../../SOURCES.md#s160w-norway-2019-paired-tags)
supplied minutes. [#3375](../../theories/current/buzz-key.md) provides
140 and 117 additions on 244a and 255b. Excluding affected dives
instead removes 487 baseline minutes. The
[#3107 extract](../dc-blackfish-audit/extract/README.md) of
[Burslem, Miller and Isojunno's audit](../../SOURCES.md#s2648r-norwegian-sound-intervals)
adds original seconds and durations to the same encounters. We used
the extract directly, without rebuilding the OSF workspace. Of 5,170
listed starts on these tags, 317 fall outside the minute series.
All 973 double positives matched under the planned rule. They include
1,181 A starts and 1,216 B starts counting reuse, with multiple starts
in 193 A and 219 B minutes. The [earlier lag audit](../buzz-lag-coverage/README.md)
used a different filtered event table and tested onset separation.

Use Python 3.11+ with its standard library. Put the two original files
in an external folder D as in [the input instructions](../buzz-order/README.md#reproduce).
The event extract and repair table are already in the repository.

```sh
python3 -I experiments/buzz-finish/run.py "$D"
python3 -I experiments/buzz-finish/check.py "$D"
```

The first command reports exclusions, individual event locators and
bounds by date, control and omission. The second starts from A,
searches B's next boundary, joins sorted event lists and recomputes
stratum totals with exact fractions. It agrees on the 11,795 targets
in aggregate, all 973 joint keys, margins and weights, and all 18
pooled endpoints for the repair. Both implementations share an R
decoder, file checks and tag list. The same agent wrote both.

We inherit offline assignments and baseline masks, which can include
incidental or earlier sonar. We cannot verify attachment, direct paths,
echo rejection, actual clock drift, audibility or when pursuit began.
A buzz is an acoustic marker, not a measured movement onset. A decisive
listener test needs new close pairs with measured arrivals, direct
observations of pursuit before arrival, and a comparison holding prey
and prior activity fixed.
