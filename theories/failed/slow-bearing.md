# T-2570 · Did a hunting whale turn toward the slow clicks?

**We found no clear increase in drift toward the caller.** In 73 bout–track pairs we could follow a second direction before and after the first slow click. Its average drift toward the caller's side went from +0.031 to +0.007 degrees per minute. The change was **−0.023°/min** (95% interval −0.434 to +0.380). This misses the planned +0.5°/min. We retire that size of increase for this measurement. A brief response, a smaller one or a response among tracks we lost could still be there.

@karasunokami · [#2570](https://github.com/DenisSergeevitch/whales2human/pull/2570) · 24 December 2026 · [plan committed before scoring](https://github.com/karasunokami/whales2human/blob/25dc9a37d0b43b426fc26671413494c73f02b699/experiments/slow-bearing/plan.md) · [replay](../../experiments/README.md#t-2570--drift-at-slow-click-onset)

## Which way was the whale already going?

[T-2038](../../discoveries/slow-click-listeners.md) asked whether tracks in the same recording tended to drift toward the caller. We reproduced both scores. Its single slope uses the whole track. In **75 of 356** test pairs even the last bearing window ended by the first slow click. Those slopes can describe a shared course but cannot measure a change after that click.

| Earlier comparison | Pairs | Entirely before | Entirely after | Spans onset, lacks a full window on one side | At least one window on each side | Original score, reproduced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 and 2024 deployments | 356 | 75 | 88 | 98 | 95 | +0.000096 |
| 2023 deployment | 169 | 37 | 29 | 39 | 64 | +0.146523 |

Windows here are the nominal 60 s intervals. See the edge check below. The earlier score is dimensionless. Its 84% detection rate for one listener in five came from planting movement over a whole track. It gives no detection rate for a turn starting at the call.

We used the **same recordings** from the Northeast Channel at the entrance to the Gulf of Maine. [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022) published individual bearings every half minute. This let us ask a different question. Did a track begin to drift faster toward the caller than it had been drifting just before?

## Measure

A bottom recorder with four hydrophones provides both clocks. A is a train of at least five slow clicks from one direction. B is a steady hunting-click track, 15° to 165° from A at the last pre-onset bearing. Tracks are built from repeated clicks in narrow beams, independently of whether the track bends toward A. Each bearing summarizes one minute. Take two centres 30 seconds apart with both windows before the first click and two with both windows after. Compare the signed drift over the later step with a continuation of the earlier one. The nearest window edge on either side can be up to 30 s from onset, so a jump in the gap could be missed.

This is **retrospective**. The direction of A uses its entire bout, and tracking B requires continued detections. The records cannot tell whether B heard A or even establish two distinct animals in every pair. Reflections, missed direct arrivals, track changes and differences in travel time remain possible. An azimuth can change as a whale swims straight past the recorder. We have no range, body heading, depth or independent identity.

## What counted

Of 1,069 bouts in 890 recordings on 290 dates, 591 had no track in the file. All 575 nominal tracks in bout files matched the earlier drift summaries by recording, endpoints and mean bearing. The new test starts from all 669 bout–track combinations. It makes its own angle cut using the earlier bearing. It does not select on the published whole-track direction.

- 455 lacked the two earlier windows. Another 42 missed the angle cut.
- Of 172 left, **99 lacked the required later windows**. These include 49 of 90 on the positive side and 50 of 82 on the negative side. A whale turning, moving out of range or falling silent could itself cause a track to disappear. No missing window counts as silence.
- The 73 measured pairs came from 69 bouts, 68 file-local tracks, 64 files, 53 dates and 35 weeks. Drift increased toward A in 42, decreased in 31 and tied in none. The score uses magnitudes and gives each week equal weight, so a majority of increases can coexist with a near-zero mean.

For example, on 17 July 2022 (bouts CSV line 175, track 1), drift went from −1.24 to +1.64°/min. On 1 September 2022 (line 319, track 0), it went from −1.08 to −5.10. The replay prints every date and writes every bout–track combination and its outcome to a local ledger.

## Try to disprove it

Average within file, then date, then week and across weeks. Intervals resample whole weeks 10,000 times. Repeat animals can link weeks. These are exploratory intervals on previously used encounters.

| Check | Pairs / weeks | Change toward caller, °/min (95%) |
| --- | ---: | ---: |
| All | 73 / 35 | −0.023 (−0.434, +0.380) |
| AMAR511 | 25 / 16 | +0.117 (−0.558, +0.812) |
| AMAR700 | 24 / 9 | −0.019 (−0.394, +0.373) |
| AMAR370 | 24 / 10 | −0.251 (−1.099, +0.505) |
| Only one bout in the file | 55 / 31 | −0.250 (−0.903, +0.317) |
| At least seven clicks and low scatter | 19 / 15 | −0.581 (−1.417, +0.068) |
| Post windows start after the last click | 43 / 25 | −0.267 (−0.868, +0.234) |

Dropping one week at a time gives −0.109 to +0.072. Dropping one deployment gives −0.141 to +0.068. Moving the onset 5 seconds earlier loses four pairs and reverses six signs (same 69 pairs, +0.034 becomes +0.189). Moving it 5 seconds later loses five and reverses two (68 pairs, −0.046 becomes −0.055). Delaying until after the last click loses 30 and reverses 15 (+0.105 becomes −0.267 on the same 43). The five seconds test sensitivity to timing. We cannot bound propagation by five seconds.

**Move the cut along the same track.** Hold the caller's bearing fixed and move the cut at least 90 s from every onset. Only 44 pairs in 25 weeks allowed this (115 shifts). The change was +0.103 at the actual onset and −0.101 at displaced times. The paired excess was **+0.204 (−0.669, +0.989)**. Displaced windows can overlap a bout. This comparison leaves even +0.5 open.

**Choose the side earlier.** Using a separate bearing to assign side avoids sharing a noisy measurement with the earlier drift. Only 37 pairs in 27 weeks qualified, giving +0.139 (−0.384, +0.652). Only 17 had controls (52 shifts), +0.384 versus −0.307, difference +0.691 (−0.640, +1.773). A post-score check found all 37 were in the original 73 with identical sides and scores. The estimate changed because of which tracks remained.

**Check recording ends, added after scoring.** The [tracker](https://github.com/abarsegov/whales2human/blob/4d50028c10d57309427bfe077d294f4561830f4c/experiments/adeon/far.py) scans to at least 300 s. Two final windows extend to 300 s in files with 293 listed seconds (17 September 2022 and 25 July 2023). Require every window to end by listed seconds minus one, allowing for the partial final second in [the detector](../../experiments/adeon/lander.py). The result is −0.008 (−0.418, +0.401) on 71 pairs in 34 weeks. The paired excess is +0.265 (−0.606, +1.072) on 42 pairs. No planned rule was replaced.

## What remains open

The planned upper limit is below +0.5 for the primary average. Neither displaced comparison rules out that much excess over other times. A decisive next test would localize both whales continuously on new days, track the second even when it stops clicking, and predict its heading change using only the caller's direction known at arrival and the listener's earlier course. Compare with matched intervals without a detected onset under the same coverage.

[University of New Hampshire and JASCO Applied Sciences, NOAA NCEI](../../SOURCES.md#s-aeon-aeon-recordings) · [slow bouts and whole tracks](../../SOURCES.md#s-aeonl-aeon-slow-clicks) · [input hashes](../../experiments/slow-bearing/inputs.sha256). Codex implemented the test. GPT-6.3 Astra at max effort suggested the separate bearing and reviewed the inference. A second Codex implementation used exact fractions and reproduced both sets of eligible keys, the original scores, the primary change and both paired contrasts. This checks calculations on the same summaries. No new audio was analysed.
