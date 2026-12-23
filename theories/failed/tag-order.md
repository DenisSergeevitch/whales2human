# T-751 · Does the relatively louder tag receive the click relatively earlier?

**Retire this rule on the two May windows.** Opening loudness ranked
the third click's relative delay correctly in 62 of 114 comparisons.
Repeating the opening delay order got 113 right. These are comparisons
among 22 trains on one day. We cannot tell which whale heard a click.

@SergeyRolich with OpenAI Codex · [#751](https://github.com/DenisSergeevitch/whales2human/pull/751)
· [T02](../current/shared-rhythm.md)
· [first plan](https://github.com/SergeyRolich/whales2human/blob/2d1a79cfb2025283a0205dcf28edc08d6f276c3c/experiments/tag-order-plan.md)
· [follow-up decision](../../experiments/tag-order-audit.md)
· [reproduce](../../experiments/README.md#t-751--relative-loudness-and-arrival-order)

## Why check this before assigning a listener?

If a nearby source is stronger at tag a than tag b, a shift toward
a in relative energy should go with a shift toward earlier reception
there. Compare two trains in one clip pair. Fixed clock offsets
cancel when subtracting their b minus a delays. Fixed gains cancel
when ranking their a/b energy ratios. Beam direction, changing range
or gain, clock drift, clipping and a later reflection can defeat this.
Even correct relative ordering cannot locate a caller on its own.

Exploratory reuse of [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings),
Dominica, 20 May 2018. No new release with independent caller
localization and verified first paths on recipient tags was identified.
[#538](https://github.com/DenisSergeevitch/whales2human/pull/538)
tested spectral balance against credits and
[#395](https://github.com/DenisSergeevitch/whales2human/pull/395)
tested role labels against arrival differences. Here the prediction
uses neither caller credits nor a fitted clock.

Use [#202's paired views](sensor-shape.md) of the same events.
Seven sheets give 177 rows and 987 marks. One row is too short.
Of 176 rows, 44 form 22 unique cross-tag pairs with equal length
and gaps within 2 ms. All starts fit within 15 ms of the other
links' median offset per window, zero after ±1 s shifts. The other
132 rows yield no such link. We use the three overlapping b clips
specifically for second views. The 22 links include nine credited
to both wearers, two to neither, and eleven to one. No training,
split or independent date. These are local alignments.

Sum squared raw samples over ±2 ms around each of the first two
marks, combine and divide a by b. Compare each pair of trains in
a window. Predict larger b minus a delay at click three for the
larger ratio. Measure arrival at the first sample reaching 20% of
local absolute peak within ±2 ms. Baseline ranks the mean delay of
clicks one and two. All 132 tag windows were available. No ties.
Selection on full gaps favors lag continuity and could inflate the
baseline. No pair had both openings completed before both third
windows. The main score is a retrospective ordering test.

| a/b clips | Trains | Loudness | Repeat delay | Mean rotated | Omit one train, loudness |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15/19 | 9 | 24/36 | 36/36 | 47.2% | 57.1–75.0% |
| 16/21 | 13 | 38/78 | 77/78 | 50.4% | 39.4–53.0% |

Rotate energy ratios in sheet a order through every nonzero shift.
Best shifts reached 61.1% and 61.5%. Equal-window accuracy was
57.7% vs 99.4%. Neither cleared 70% for energy, the second missed
even its mean rotation. Removing either window retains the loss.
Pair counts share rows. The omission ranges measure influence,
with no between-date uncertainty estimate possible.

## Trying to rescue the prediction

| Change | 15/19 loudness vs repeat | 16/21 loudness vs repeat |
| --- | --- | --- |
| Only opposite exclusive wearer credits | 2 vs 4 of 4 | 4 vs 10 of 10 |
| All six peaks per train below .999 | 4 vs 6 of 6 | 8 vs 27 of 28 |
| Third delay difference above 2 ms in magnitude | 17 vs 19 of 19 | 20 vs 27 of 27 |

Even if each of four third arrivals moves by 0.5 ms, the last
subset retains its target order. This is a sensitivity assumption.
In a16, rows 17 and 24 (b21 rows 13 and 20), relative energies
1.420 and 0.056 predicted a larger delay for row 17. Its delay
was **183 samples smaller** (3.05 ms). Neither train crossed the
clipping screen. Row 17 was credited to both wearers. The sole
baseline miss, a16 rows 17 and 18, differed by just seven samples.

Using the strongest third peak as the target instead gave loudness
28/36 and 47/78. At none of 44 third marks did the 2 ms window
centered 5 ms earlier exceed the energy of the centered 2 ms window.
That check misses weak earlier paths. A first threshold crossing
is no guarantee of a direct arrival.

## Could a known earlier reference help?

After scoring, take the earliest linked train as a known reference
(a/b rows 2/2 and 11/7). Use its third mark offset to align clocks
and its measured third delay as the comparison. At 20 ms after each
later a second mark, require mutually unique openings within 15 ms
on both marks and gaps agreeing within 2 ms. Hide later marks until
pairing. Compare the new energy ratio with the reference ratio or
the new mean opening delay with the reference third delay.

Of 16 and 13 later a openings, six and one lacked matches. No
ambiguous, missing or early thirds remained. Eight of ten and
12 of 12 matches also passed #202. The extra a15 rows 12 and 17
may be mismatches. Keep both. Loudness got 8/10 and 12/12, delay
10/10 and 12/12. **All 22 targets were above the reference.**
Always choosing that side scored perfectly in hindsight. Reference
selection and inspection of these examples prevent confirmation.

An independent integer-sample calculation from row locators matched
all 114 primary delay differences and both scores. It shares the
source marks. Next, test alternating independently localized callers
with calibrated clocks and direct arrivals isolated from reflections
on the recipient's waveform. Check both orders across new dates before
forecasting an actual listener's next click.
