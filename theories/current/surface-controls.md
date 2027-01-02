# T01 · Can an earlier dive cycle explain the 6–12 minute lead?

2 January 2027 · @maximlafe with Codex · [#5740](https://github.com/DenisSergeevitch/whales2human/pull/5740) · Exploratory · [Replay](#replay)

**The Gulf lead survives one earlier comparison per encounter. Whether a coda adds information beyond the group's dive cycle remains open.** On the 73 encounters of [T-4386](../../discoveries/down-after-a-call.md), 49 had an earlier moment at about the same time since a rising echo. In those 49 there were 14 fitted departures after the call and four after the closest match. Requiring similar earlier activity left 27 encounters, below the planned 40. Requiring an echo close to the surface left nine. One microphone cannot tell whether a departing animal made the coda, heard it or even dived. These are counts of curves.

The [movement guide](listener-summary.md), [forecast limits](listener-map.md) and [rise alignment test](rise-alignment.md) describe why prior movement, coverage and timing need separate checks. Here a rise is an upward echo fragment anywhere in the group. It supplies neither the listener's own depth history nor an observed arrival at the surface.

## How many comparisons are possible?

[T-3886](postcoda-departures.md) checked earlier times and similar time since a rising echo separately. We asked for both. In each encounter count starts more than six and at most twelve minutes after the selected coda. A comparison starts at least 16 minutes before the coda so that even the last candidate's four-minute curve can finish by the call. Require a rising fragment centered at least 30 seconds before each moment. Match elapsed times within three minutes. A missing rise gives no phase. A shift may include other calls. The finder chooses among competing curves over the whole recording, so this is a retrospective comparison.

[First plan](https://github.com/maximlafe/whales2human/blob/7530885cbc7d99ace8730f6a84cd2bd5f9d6a84c/experiments/surface-controls/PLAN.md) · [Tables and encounter examples](../../experiments/surface-controls/results.txt)

| Source and original grid | Complete anchors | With a measured rise | Earlier matches | Starts after calls | Sum of earlier means |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Gulf reread](../../experiments/gulf-mended/README.md), delay ≤120 ms | 87 | 34 | 8 | 0 | 1.17 |
| [Pacific reread](deep-callers.md), all rising pieces | 35 of 44 | 23 | 8 | 0 | 0.67 |
| [Two oceans](postcoda-departures.md), all rising pieces | 16 | 8 | 2 | 1 | 0 |

All three fell short. Of 240 age alternatives in the last panel, 30 shared half the target window and 13 pointed to the very same measured time of rise. Only hawaii_k_28/10 and wat_bp_02/29 passed both restrictions. The former had one departure against zero on both earlier shifts, the latter zero throughout.

In the Pacific, allowing two missing ages as a match left four starts after calls versus 0.81 across the earlier means in 20 encounters. **All four came from the 12 encounters with unknown phase.** Here the comparison could address timing but could never exclude a shared breathing cycle. Requiring similar activity in this missing group left one start in eight encounters.

## A fuller list changes the Gulf comparison

[Extension frozen after the first result](https://github.com/maximlafe/whales2human/blob/e5ca7e3fe4a001f40772ac85e856987002fd8080/experiments/surface-controls/EXTENSION.md) · [Flow including excluded cases](../../experiments/surface-controls/finer.txt)

The Gulf export in the first table kept only rising fragments at delay ≤120 ms. T-4386 released every echo fragment, including those much farther from a presumed surface return. We rebuilt age from their centers and repeated the same comparison on a five-second grid. In the 87 known Gulf encounters the finer grid alone recovered one match (8 to 9). Admitting all rises brought the number to 54, with 11 starts against 3.10. In the Pacific 11 qualified, with one against 1.66. Of 86 shared known Gulf call keys every target count and short-delay age agrees. With all rising pieces 58 ages change, including previously missing ones. On dep03_s1 the remaining keys have the same file prefix and differ by 0.135 s on 19 July 2019. Both have zero starts and missing short-delay age. We kept each export intact. No paired panel counts twice as evidence.

On T-4386's separate 73 Gulf encounters, nine lack any measured prior rise, six lack an early enough preceding rise, nine lack a timing match and 49 qualify. Fourteen of 15 starts remain. The full-list extension cleared its numerical screen. The excess over earlier means stayed positive after dropping any one deployment (+4.32 to +8.75). **What counts as a rise matters.** With the short-delay rule only nine qualify, one start against 1.26. Different selections prevent attributing the difference to the delay of an individual echo.

## Give the call a fixed weight

[Check specified after the extension](https://github.com/maximlafe/whales2human/blob/3c71138687607aa92388104bd00ea60421583fb0/experiments/surface-controls/PAIRS.md) · [All date comparisons](../../experiments/surface-controls/pairs.txt)

Drawing one time uniformly including the call gives it weight 1/(1 + number of alternatives). On the 73, changing grid spacing from 180 to 5 seconds kept the same 49 encounters and 14 starts but moved the exact upper tail from .0327 to .00062. The shift distribution changes and many adjacent shifts reuse the same departure. We therefore also gave each encounter one target and one comparison. For uncertainty we added differences by UTC call date and gave the whole date a common random sign. The last column is the exact fraction of sign choices at least as favorable as observed. It describes a symmetry assumption. Time trends could break that symmetry.

| T-4386 separate Gulf panel | Matched | Dates with nonzero difference / dates | Starts | Comparison | Date tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mean of eligible shifts | 49 | 20 / 43 | 14 | 6.63 | .0541 |
| One closest in age | 49 | 13 / 43 | 14 | 4 | .0299 |
| One closest with similar activity | 27 | 8 / 24 | 12 | 1 | .0039 |
| One closest, exclude dates shared with known Gulf | 35 | 11 / 31 | 9 | 4 | .1133 |
| One closest, exclude previously opened material | 26 | 6 / 25 | 5 | 2 | .2656 |
| One closest, both exclusions | 16 | 4 / 15 | 2 | 2 | .6875 |

[All 49 selected shifts and counts](../../experiments/surface-controls/pairs.txt) follow the summary in the transcript. A dash means no activity match. For the 14 against four comparison ten UTC dates favored the call and three favored the earlier shift. The other 30 dates tied. Two encounters on 23 December 2018 contributed +3 together, and encounter 40 on 30 April 2019 contributed +2. In the other direction, encounters 21, 28 and 35 each had zero starts at the call and one at the earlier comparison (−1,015, −1,110 and −1,160 seconds respectively). None of these three had an activity match. This selection matters when reading the larger difference below.

Activity uses the published forecast from the prior number and direction of echo fragments, within a factor of 1.5. Eight dates carry the entire 12 against one difference. Five encounters qualify with both exclusions and similar activity, one against zero. Opening for an earlier study does not imply anyone saw these outcomes. The exclusions also change the sites, dates available and amount of information. Neither small subset establishes absence.

The added robustness criterion failed on coverage. This leaves T-4386's planned detection result and [T-4387's direction forecast](../../experiments/gulf-phase/README.md) unchanged. The two outcomes differ. **Next test** on fresh synchronized paired tags with independent caller assignment, record the listener's surface arrival by pressure. Before scoring, require at least 40 encounters with a comparable prior phase and activity, check support by day, and compare the listener's later descent against its own state with and without the caller's signal. No listener milestone here.

## Replay

From the checkout root with Python 3.12 and sha256sum run

```sh
sh experiments/surface-controls/replay.sh
```

[Input hashes](../../experiments/surface-controls/input.sha256) and [extension hashes](../../experiments/surface-controls/group.sha256) pin 21 published tables at f5146091e3. [First pass](../../experiments/surface-controls/score.py), [finer grid](../../experiments/surface-controls/finer.py), [pairs](../../experiments/surface-controls/pairs.py) and [SQL check](../../experiments/surface-controls/check.py) should all print OK. [Check transcript](../../experiments/surface-controls/check.txt). The check independently reconstructs T-4386 grid membership, ages, starts and choices, packs count polynomials into integers and checks sign tails by subset sums. It shares the released detections. No raw recording or blind label was rechecked.

Credit @Tenischev for [T-2886](../failed/after-a-call.md), the rereads and T-4386, @rskvazh for T-3886, and the original crews. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) from BOEM, Cornell and WHOI, NOAA Fisheries [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) and [T-3886's Atlantic and Pacific sources](../../theories/current/postcoda-departures.md) including NEFSC and SIO. Published aggregate tables only, no redistribution of audio.
