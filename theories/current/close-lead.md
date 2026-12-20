# Do closely following trains open a little more space?

[T02](shared-rhythm.md) · @vezmenov · [#87](https://github.com/DenisSergeevitch/whales2human/pull/87) · inconclusive

**Adding 10 ms after a short lead missed both close cases supported
by human marks.** Six other dates gave no qualifying pair. In three
additional windows the only scored close case had opposite arrival
orders on different buoys and failed a local waveform check.

[Plan and decisions](../../experiments/close-lead-plan.md) · [replay](../../experiments/README.md#close-lead) · [case listing](../../experiments/close_lead.py)

## Matching the recordings

[Mine et al., S87M](../../SOURCES.md#s87m-norway-annotations)
provide species marks and a four-channel WAV. I aligned it to
[Rychen et al., S09](../../SOURCES.md#s09-whalesonic). Both are
views of **one** December 19 encounter. A reuser should check
the clock before interpreting close responses.

- The guide describes 102.4 kHz. The WAV header and annotation
  settings give **100 kHz**. The filename includes 22:10:13.
  Table 1 at 22:05 elapsed places it near 22:17:18 UTC.
  The actual matching offset is **1325.14030 s** into the published
  21:55:13 file. This is a relative alignment at sample precision,
  without a claim about absolute UTC precision.
- On all four Top hydrophones, correlations over one second at
  0, 45, 90, 135, 180, 225 and 269 s peaked at exactly that offset
  (range .99592–.99996 after 4–20 kHz filtering). A separate
  check with first differences every ten seconds agreed on all
  108 offsets. The 140.30 ms beyond the guide's whole second
  matters when matching marks, even though a common shift cancels
  when comparing intervals.
- The [spectral screen](../../experiments/close-lead-plan.md#detection-decisions-before-scoring)
  was informed by first-minute labels. In 270.90629 s, 405 of
  1,336 selected reference peaks hit 404/527 human sperm whale
  boxes expanded by 2 ms. The second annotation task on part of
  this clip gave 5/14 boxes with selected peaks, all five also
  in task 1. The identities were unknown. The authors used
  regular spacing among their species cues. No unmarked interval
  establishes silence.

## Forecast

A and B refer to **paths**, distinct from buoy letters. At a
reference peak on buoy B, look backward for a regular history of
three gaps supported by similar delays on C and D. Find another
path with two regular gaps and its most recent peak 10–500 ms
earlier. Match the next peak by delays alone. Reject competing
histories, shared marks and repeated offsets. Delay bounds from
the buoy tracks are conservative screens, not a localization.
Sources may be reflections, other species or overlapping trains.

At the reference peak plus 300 ms, forecast B's next detected gap
conditional on a supported return after the decision and within
1.8 s. Add 10 ms to B's three-gap median if A led by ≤150 ms.
All automated peak windows used for issuing end before the decision.
The human labels are retrospective. See [the plan](../../experiments/close-lead-plan.md)
for full thresholds. The challenge here is a **recent lead**,
distinct from projected collisions in [#55](https://github.com/DenisSergeevitch/whales2human/pull/55),
period attraction in [#74](https://github.com/DenisSergeevitch/whales2human/pull/74)
and level in [#70](https://github.com/DenisSergeevitch/whales2human/pull/70).
The latter used partly simultaneous bottom recordings.

| Date or view | Reference peaks | A histories | B histories | Issued | Scored | Close scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dec 19 marks | 405 | 121 | 88 | 15 | 12 | 2 |
| Same time automatic | 1,336 | 153 | 88 | 17 | 15 | 2 |
| Same date next window | 1,416 | 90 | 47 | 1 | 1 | 0 |
| Nov 30 | 800 | 39 | 29 | 0 | 0 | 0 |
| Dec 3 | missing B Top | | | 0 | 0 | 0 |
| Dec 11 | 171 | 26 | 15 | 0 | 0 | 0 |
| Dec 14 | missing D | | | 0 | 0 | 0 |
| Dec 28 | 420 | 7 | 0 | 0 | 0 | 0 |
| Jan 8 | 717 | 22 | 10 | 0 | 0 | 0 |
| Additional Dec 15 | 182 | 4 | 1 | 0 | 0 | 0 |
| Additional Jan 1 | 1,662 | 179 | 43 | 5 | 3 | 1 |
| Additional Jan 11 | 793 | 20 | 4 | 0 | 0 | 0 |

For manual / automatic, five B histories each were too near the end,
68 / 66 lacked partners, two / one lacked returns, one each was near
a double period. January 1 had 38 without partners and two without
returns. All other unissued B histories lacked a partner. Shifting C
one second later left **zero** scored cases in any window. No primary
date supported scoring. No date deletion or between-date inference is
possible. The plan required 30 close cases across at least three new
dates. See [#89](https://github.com/DenisSergeevitch/whales2human/pull/89)
for the low yield of a different response test.

## Absolute errors in ms

| Forecast | Marked | Automatic | Later window | Jan 1 |
| --- | ---: | ---: | ---: | ---: |
| Median | 32.223 | 73.180 | 398.730 | 44.727 |
| Add on short lead | 33.665 | 74.513 | 398.730 | 48.060 |
| Subtract instead | 32.223 | 71.847 | 398.730 | 43.400 |
| Last gap | 27.740 | 67.759 | 404.650 | 33.917 |
| Half latest deviation | 29.843 | 70.280 | 401.690 | 39.322 |
| Always add | 33.923 | 74.053 | 408.730 | 41.393 |
| Use previous lead | 32.223 | 72.513 | 398.730 | 44.727 |

At seconds 257.54628 and 268.80802 from S09 elapsed second 1310,
the two close marked leads were 34.98 and 46.74 ms. B returned
after 659.11 vs 657.76 expected, then 1071.98 vs 1112.55.
The adjustment raised absolute error by 7.30 and 10 ms. The other
ten had mean signed deviation +21.796 ms vs −19.610 on the two.
Dropping earlier candidate peaks left seven scores and a 1.43 ms
loss. All 12 preserved order across B, C and D. The fourth buoy
supported order in 11 including both close cases. Rotating close
flags within the window gave upper tails .839 marked and 1.000
automated. These overlapping histories are not independent trials.

## An apparent January reversal

On January 1 at 56.54576 s, B returned after 646.51 ms vs 653.50
predicted. The only close adjustment added 10 ms of error. The
lead on B was +104.81 ms, C +415.26 ms, D **−143.40 ms**. Restrict
to consistent order and the other two scores tie the baseline.
There was no fourth buoy. No earlier broad-screen alternative
was detected for any of the three. Shift tail 1.000.

As in [F01](../failed/rapid-invitation.md#norway) and
[#68](https://github.com/DenisSergeevitch/whales2human/pull/68),
if the marks are the same direct arrivals, opposite orders
exclude the second **anchor** being an acoustic response to the
first. They do not exclude an influence on a later pulse.
The [post hoc local comparison](../../experiments/lead_local.py)
used nine additional hydrophones. Peak signs agreed, but only
17, 19 and 14 of 24 local delay measurements passed on B, C and
D. Maximum within-path spreads were 510, 230 and 180 µs against
a 60 µs limit. **No buoy passed.** The assignment cannot sustain
a direct-path claim.

A second implementation with a direct-form filter and a graph of
delay matches recovered the counts and all seven forecast errors.
A separate lag-by-lag calculation recovered all local pass counts
and signs. These are computational checks. Seek longer simultaneous
periods with independent source locations before interpreting
millisecond changes as behavior.
