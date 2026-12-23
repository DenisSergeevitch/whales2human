# T-1171 plan · Do whales that forage side by side keep time with each other?

@lemonleks with omp (Claude Opus 5.6) · [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171) · 22 December 2026 · frozen before any two whales were compared at the same time on the three scored days

## Question

Foraging sperm whales click about twice a second, and each hears the others. Does one whale's clicking change when another clicks next? Five earlier tests asked this and ended without an answer, because too few cases remained: [#55](https://github.com/DenisSergeevitch/whales2human/pull/55), [#74](https://github.com/DenisSergeevitch/whales2human/pull/74) and [#433](https://github.com/DenisSergeevitch/whales2human/pull/433) on this Hawaiian archive, [#1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) and [#1064](https://github.com/DenisSergeevitch/whales2human/pull/1064) in Norway.

Here a towed array follows up to 16 whales at once, each by its direction alone. No labels, pulse intervals or loudness decide who clicked.

- **Beat.** Does the moment of A's click shift B's next click? Keeping out of each other's way and falling in step would both show here.
- **Follow.** When A has just sped up or slowed down, does B do the same in the next 10 s?
- **Converge.** Does B drift toward A's pace?

## Data

NOAA PIFSC's towed-array recordings of 2017 ([S08](../SOURCES.md#s08-hawaiian-array)), the four encounters that passed closest to the ship. [`beat_clicks.py`](beat_clicks.py) finds the clicks with [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090)'s detector, unchanged, and gives each a time and a delay between the two ends of the array, which is its direction. Clicks with more than 30% of their energy above 12 kHz are dropped as another species.

| Encounter (first minute, UTC) | NOAA detections | Minutes | Clicks | Use |
| --- | --- | ---: | ---: | --- |
| 31 July 2017, 23:08 | 121, 123 | 235 | 54,143 | developing the method |
| **16 July 2017, 03:30** | 53 | 117 | 64,605 | scored |
| **18 September 2017, 19:06** | 287, 291 | 270 | 87,228 | scored |
| **28 October 2017, 17:38** | 264, 266 | 277 | 165,133 | scored |

**Known before freezing.** Everything about 31 July, including all statistics below. From the three scored days: click tables, tracks, and the statistics of pairs of whales **2 to 10 minutes apart**, with and without planted effects. F01, #55, #74 and #1090 used a few of these minutes for other questions. **Not computed:** any statistic of two whales at the same time on a scored day.

## One whale, one track

Clicks are chained by delay alone, never by timing. A track holds a delay d (ms) and its rate v, with a constant-velocity Kalman filter: scatter r = 0.02 ms, process noise q = 0.08 ms/s^1.5. A click at time t with delay z may join a track whose last click is at most 12 s old if |z − predicted d| is below the smaller of 4√(p + r²) and 0.25 ms, where p is the variance of the predicted d. It joins the track with the smallest ratio of miss to limit, or starts a new one (v = 0, both variances r² in their units). Tracks of fewer than 18 clicks are dropped. A click at most 30 ms after the track's previous one is a repeat and is dropped.

- **Regular intervals.** An interval is regular if it is within 25% of the median of the 11 intervals around it, and that median is between 0.3 and 2 s. Only these are used, so missed clicks do not count as changes.
- **Pairs.** Two tracks A and B are compared only while their directions differ by at least **0.5 ms**, twice the widest gate. Otherwise a missed click of B could be replaced by A's, which would look like coupling. Pairs in which ten of twelve intervals of A repeat B's within 1.5 ms, at any lag up to 25 clicks, are echoes and left out.

## Beat

At each click k of B between two regular intervals, the *change* is ln(interval after / interval before). In each window of 60 s with at least 15 changes, they are centred on their median, divided by their robust spread u (1.4826 × the median absolute deviation, which must exceed 0.4%), and clipped at ±4.

- **Phase.** Where in A's click cycle B's click falls, if it falls within a regular interval of A. Clicks of B are left out if they, or either neighbour, come within 15 ms of a click of A at the array.
- **Score.** With at least 15 changes left, X holds the centred cosine and sine of the phase and e the changes. The score is |X′e|². Without coupling its expected value is Σᵢⱼ (XX′)ᵢⱼ ρ(|kᵢ − kⱼ|), where ρ is the encounter's mean product of two changes of one whale up to 6 clicks apart, and 0 beyond.
- **Size.** The squared amplitude of the push from one whale, in ms² (u in ms is u times B's median interval): 2 Σ (score − expected)/u² ÷ Σ ‖XX′‖²/u⁴ over all pairs and windows.

The sound needs an unknown time from A to B. That only rotates the phase, which leaves the score unchanged, as long as it stays about constant within a minute.

## Pace

In bins of 10 s, a whale's pace is the log of its median regular interval, if at least five start in the bin. The outcome is B's next change of pace, from one bin to the next. Changes beyond ±0.3 are left out as missed clicks. All columns are centred by encounter.

- **Follow:** slope on A's last change, given B's own last change and pace.
- **Converge:** slope on A's pace, given the same two.

## Comparison

Every statistic is compared with 999 data sets in which each A is moved in time by 2 to 10 minutes, in whole bins, either way, by a random amount for each encounter. Each whale keeps its own rhythm; only the togetherness is lost. The p-value is the share of moved data sets at least as large (beat) or at least as far from their mean (follow, converge), with 1 added to both counts. Three questions, so the limit is **p ≤ 0.0167** for each.

## Reading, frozen

| Result | Reading |
| --- | --- |
| p ≤ 0.0167, and no encounter points the other way by 1 SD or more | **found** |
| p > 0.0167, and the largest effect left at 95% is at most 3 ms (beat), 0.05 of A's change (follow) or 0.03 of A's pace (converge) | **too small to forecast** |
| anything else | **undetermined** |

- **If beat is found**, it counts only after a control: two different minutes added together must not show it, so that the detector cannot be the cause.
- **If follow or converge is found**, it shows that paces move together. It cannot show listening, because whales that share a depth or a prey layer would do the same.

## What the test can detect

Planted effects on the three scored days, in pairs 2 to 10 minutes apart (`--power 100`). Every whale heard acts on B.

| Planted effect | Found at p ≤ 0.0167 |
| --- | --- |
| Beat: B's interval up to 2, 2.5, 3 or 4 ms longer, by A's phase | 33%, 64%, **79%**, 100% |
| Follow: 0.02, 0.03, 0.04 or 0.06 of A's last change | 18%, 60%, **94%**, 98% |
| Converge: 0.01, 0.02 or 0.03 of the difference in pace | 23%, **86%**, 100% |

A natural interval on these days is about 550 ms and changes by 22 to 36 ms from one to the next. The beat's precision comes mostly from 16 July, whose whales were the steadiest.

## Reported, never in the reading

- Beat with only the whale nearest in direction.
- **Together:** slope of B's next change on A's change over the *same* 10 s.
- Forecast gain: squared error saved by A's last change and pace, with slopes fitted on the other two encounters.
- Each encounter alone, and the development day.

## Limits known in advance

- Directions differ, but distances are unknown. Some whales heard by the array may be kilometres from each other.
- A track is one direction, not a name. A whale that is lost and found again counts as two tracks.
- The array hears a whale well only while it points roughly toward the ship.
- An answer that depends on the exact moment A's click arrives, but not on its phase, is diluted by the first harmonic.
- One archive, one season, three encounters.
