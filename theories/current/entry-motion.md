# T-37 · Does a recent entry predict quieter movement?

**Inconclusive.** Knowing that another voice had just entered improved
a two-second motion forecast by 2.8% on 12 April 2016. Removing one
recording erased the gain. Across seven earlier dates it **raised**
mean squared error by 1.6%. Only three earlier dates had enough cases
in both groups. We needed four.

## The prediction

When a tag wearer B starts a click series, another voice A may already
have started one. If the last such entry was within one second, does
the tag move less than expected over the next two seconds? Compare
with entries one to four seconds earlier. The rival is that both
animals are already in a quiet phase, in which a faint entry may also
be easier to mark.

The [wearer's dive](../../discoveries/dive.md) and
[listener test](https://github.com/DenisSergeevitch/whales2human/pull/1)
motivated checking movement before the cue. [#18](https://github.com/DenisSergeevitch/whales2human/pull/18)
looked at increased movement after a fast opening. In
[#19](https://github.com/DenisSergeevitch/whales2human/pull/19), the
same April deployment gave the largest improvement in **vocal**
return timing. We knew that result before choosing this test.

- At B's first marked click, predict the log RMS length of successive
  differences in the three acceleration channels. Use 20 differences
  starting at the next 10 Hz sample. Rotation, attachment and vibration
  can all affect this measure. It is not a count of fluke strokes.
- Both ridge models know prior motion over three windows, depth,
  pitch, changes in depth and pitch, A and B activity counts and time
  since B's last marked start. Only one gets the one-second indicator.
  Fit and standardize on other dates. Score squared error on log
  movement, averaging by date. Lower is better.
- Use one tag per date in [S01](../../SOURCES.md#s01-dominica-dialogues)
  and its [S06](../../SOURCES.md#s06-depth-and-posture) motion record.
  Hold out each of the seven launch development dates. Transfer once
  from all seven to [S19A](../../SOURCES.md#s19a-retagged-deployment)
  sw103a with its own S06 record. This extra date is absent from S01.
  Treat all as used. Earlier movement studies, prior vocal results
  and only one transfer day make this exploratory.
- B is local role 1 or Focal 1. A pools non-wearers in the same REC.
  We assume TsTo in seconds from tag start and sample zero at that
  origin. We cannot independently calibrate the clocks or establish
  direct arrival, identity, hearing or when either animal began to
  prepare. No unmarked interval is classified as silent.

See the [plan before scoring](https://github.com/vezmenov/whales2human/blob/7410687bc548c2c984449d4de6ce0d80abc4b65e/experiments/entry-motion-plan.md),
[changes and controls](../../experiments/entry-motion-plan.md) and
[replay](../../experiments/README.md#entry-and-movement).

## What happened

| Date | Tag | Fresh | Older | History | Add freshness | Wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 2 | 7 | .14427 | .15508 | 4 |
| 2014-04-24 | 114b | 0 | 12 | .41982 | .41488 | 9 |
| 2014-04-29 | 119b | 2 | 4 | .29427 | .30178 | 2 |
| 2015-03-02 | 061b | 130 | 109 | .29550 | .29568 | 113 |
| 2015-03-19 | 078a | 14 | 18 | .18239 | .18780 | 13 |
| 2015-03-26 | 085a | 37 | 51 | .28969 | .28771 | 46 |
| 2015-03-31 | 090b | 9 | 4 | .24936 | .26174 | 4 |
| **Development** | | **194** | **205** | **.26790** | **.27209** | **191** |
| **2016-04-12 transfer** | 103a | **10** | **5** | **.25373** | **.24664** | **8** |

The 2014-04-24 set has no fresh examples. Refitting slopes on the
other days changes predictions even for older entries. It gives no
within-day contrast. Omitting each test date in turn left development
savings between −.00572 and −.00283. The standardized coefficient
on all development data was −.02897. Removing March 2 from training
changed its sign and turned the transfer gain into a loss of .00032.

On transfer, mean savings were .00311 for fresh and .01504 for older
entries. The largest saving (.09187) was **an older entry**. In
`sw103a002_11740`, row 3189 followed row 3188 by 3.7792 s. Observed
log movement was −3.664 and the forecasts were −4.679 and −4.633.
Removing this REC's five opportunities turned +.00708 into −.00030.
Dropping any of the other six RECs left +.00655 to +.01077. At
row 3122, A had started .3519 s earlier. B moved *more* than either
forecast implied (−4.068 vs −4.398 and −4.421), costing .01553 extra.

## Can this survive an attempt to disprove it?

The planned within-recording rotations, including refits, gave add-one
upper tails .881 in development and .033 in transfer. But only two
transfer recordings contain both labels. **With training fixed, two
of ten possible rotations** did at least as well as the actual labels.
The two tests answer different questions. Neither establishes
generalization to another day.

| Control | Development saving | Transfer saving |
| --- | ---: | ---: |
| Original | −.00419 | +.00708 |
| Predict earlier motion, ending four seconds before B | +.02983 | −.01958 |
| Shift sensor windows one second earlier | +.01078 | −.02082 |
| Shift sensor windows one second later | −.00066 | −.00927 |
| Exclude possible dual credits and refit | −.00511 | +.00680 |
| Also exclude A leads ≤100 ms | −.00647 | +.00857 |

The cue can be associated with *past* movement, and both clock shifts
reverse the transfer benefit. These are diagnostics. They cannot say
which alignment is correct. The planned 1% improvement in both sets,
consistent deletion test, rotation and support requirements were missed.

## Coverage and assignment

| Set | REC | Series | Clicks | B starts | No marked A in window | Competing marks | Sensor limit | Too close to prior forecast | Used |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 101 | 2,453 | 13,891 | 860 | 425 | 24 | 6 | 6 | 399 |
| Transfer | 14 | 134 | 659 | 47 | 30 | 2 | 0 | 0 | 15 |

These are successive exclusions. Screen competing marks within 2 ms
using only arrivals through B. Space forecasts by ≥2.2 s. Apply launch
release flags where available. Seven transfer and 41 development
recordings contribute. Neighboring starts share history.

For interpretation use the assignment check excluding possible dual
wearer credits. S01 rows 2378, 2382 and 2384 on 090b match wearer
rows 2092, 2096 and 2098 on 090a in length and every interval within
2 ms. One also has a short lead, so the combined screen removed 34
short leads and two further rows. No nearby same-tag A copy met the
pattern rule. This retrospective screen uses full series only to
check the primary result. An independent scan with decimal timestamps,
component-wise differences and augmented least squares recovered the
three pairs, all 414 primary opportunities, outcomes and forecasts
within 1e−9 of printed values.

A decisive follow-up needs several new encounters with synchronized
audio, independent caller attribution, tag motion and a measure of
background noise before both entries. Keep the past-motion control
and test the fixed lead window against the same history model.
