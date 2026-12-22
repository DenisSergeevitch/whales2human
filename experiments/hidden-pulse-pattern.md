# Is the extra peak specific to the nearest click?

[Main result](../theories/failed/hidden-pulse.md) · [Threshold plan](hidden-pulse-thresholds.md) · [Interval plan and provenance](hidden-pulse-intervals.md) · [Replay](README.md#hidden-interior-pulses)

One sperm whale click can contain several pulses from internal reverberation, as described by [Gero, Whitehead and Rendell (2016), §2.2](https://doi.org/10.1098/rsos.150372) ([S24G](../SOURCES.md#s24g-identity-cues)). The interval within a click is an IPI, here in milliseconds. The gaps that define H are between clicks. We tested whether additional peaks match the particular nearby IPI better than an ordinary interval from this tag.

## Separate check on the observed fours

These controls use the unaltered [S07](../SOURCES.md#s07-wham-clips) recordings and [S19A](../SOURCES.md#s19a-retagged-deployment) labels from the same day. Count a four once in each column, except for the final peak count. All settings redo the anchor check. Spacing is the minimum separation between detected maxima. The guard excludes peaks close to another row's annotated mark.

| Spacing / guard, ms | Ready /46 | With extras | With any H | Strongest yields H | Sole extra yields H | H peaks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 / 3 | 42 | 7 | 5 | 1 | 0 | 10 |
| 3 / 10 | 34 | 2 | 1 | 0 | 0 | 2 |
| 1 / 3 | 44 | 8 | 6 | 3 | 1 | 15 |
| 5 / 3 | 26 | 2 | 2 | 1 | 0 | 3 |

The seven primary rows with candidates contribute 44 extras. Each has multiple candidates. One of the seven row leaders passes H, on line 101. It follows another row's mark by 6.117 ms. The two peaks that pass H on this line are both close to that other mark. Changing the guard to 10 ms changes seven leading selections. Reducing the spacing to 1 ms changes three. Increasing it to 5 ms changes five. Respectively 2, 9 and 3 of the ten initial H peaks recur within two samples. The same candidate can be close in stereo delay to two calls. An extra peak need not be a separate emission.

## A match to a shared interval

The ten H-compatible peaks occur 3.108–15.517 ms after the nominal times of six focal marks in five rows, five shared-sample groups and two REC excerpts. All six labels carry a valid IPI. The strongest nearby detected peak passes the quality checks in each case. Delays from those peaks range from 3.133 to 15.575 ms. We measure from that peak to the extra peak in the same clip and choose the closest of the first five positive multiples of the proposed interval. Average absolute errors within group, then equally over groups. The tolerance count weights each peak once.

| Reference | Mean absolute error, ms | Within 0.10 ms /10 |
| --- | ---: | ---: |
| IPI of the nearby mark | .07167 | 9 |
| Other marks in that row, median | .06667 | 8 |
| IPI minus .020 ms | .04767 | 9 |
| Median of 71 focal row medians in groups without a mapped four, 3.10 ms | .03750 | 10 |
| 3.08 ms suggested by the observed peaks | .05750 | 8 |
| 3.00 ms detector spacing | .25917 | 0 |
| Indexed four's median IPI | .24042 | 3 |

With times from the annotation in place of measured peak centers, the first, fourth and fifth errors are .13500, .06916 and .04318 ms. With detected times the 3.10 ms reference beats the nearby mark after dropping any one group. For the whole nearby row's median, 10 of 120 permutations of five row values tie or improve on the original. This is descriptive. All five groups were selected for a successful H completion.

**Index correction.** An early calculation used the nearest mark's zero-based index as a one-based IPI column, giving 7/10 within tolerance and .07166653 ms mean error. Independent comparison caught it. The corrected calculation gives 9/10 and .07166657 ms. The shared interval still wins. The replay lists all ten links by one-based rank and all eight absent or invalid fields across the mapped clips.

**Timing sensitivity.** With the same ten candidates, allow each peak ±1 frame and each IPI and the 3.10 ms reference ±½ frame. The associated interval's error still exceeds the reference's by at least .001874985 ms. At 120 frames per millisecond, each delay can change by two frames. Corner checks keep the nearest multiple fixed. For a fixed reference, minimize the first error by projecting onto the allowed interval of multiples. The difference between distance to this interval and distance to the reference multiple is monotone on either side of the latter, so a minimum occurs at a delay endpoint. At fixed delays and intervals the difference is concave in the shared reference, so check both endpoints there too. Allowing repeated marks to move separately can only lower this bound.

Widening interval uncertainty to ±1 frame permits a reversal. Move all extra peaks one frame later and focal peaks one frame earlier. Use 371 frames for the common reference and 371, 373, 375, 377, 374, 378 for line and rank pairs (14,4), (14,3), (102,2), (104,2), (108,3), (116,3). The difference becomes −½ frame. These are post hoc timing perturbations with fixed selections.

## Does the pattern require a peak picker?

In groups with no mapped four, take isolated marks with a valid 2–5 ms IPI. This leaves 420 of 457 focal marks in 69 groups and 237 of 359 nonfocal marks in 49 groups. The two samples share 22 groups. Use the strongest filtered stereo sample within 2 ms as center, with no minimum peak spacing. Sum energy in windows of ±12 frames at positive IPI multiples, normalize by central energy and compare with the mean of flanks 0.5 ms away and with identical negative delays. Average over multiples, marks and then groups.

For the table IPI, both contrasts are positive in 69/69 focal and 46/49 nonfocal groups. Both beat the 3 ms setting and are positive in 60/69 and 39/49. Dropping the first multiple after seeing the result leaves both contrasts positive in 68/69 and 41/49. This weakens a peak-spacing-only explanation. The interval labels can reflect the same recordings. There is no independent assignment of these peaks to an animal.
