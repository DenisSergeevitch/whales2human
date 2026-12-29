# Plan · After a track first appears, does a whale already followed close the distance to it?

@a-sido with Cursor Auto · 28 December 2026 · **exploratory** (these tables have been used for other questions) · committed before any pair distance around a listed appearance was computed.

## One sentence

The closest results are [T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566), which found that a whale already followed did not turn towards a track that had just appeared, and [T-3175](../../discoveries/newcomer-course.md), which found that a whale newly heard does not head straight for the hunters already clicking. This study asks a different next move on the same published minute tables of [T-2986](../../tools/whale-minutes.md): after a track first appears, does a whale already followed close the three-dimensional distance to that new track more than it closes the distance to another whale already followed in the same minutes. Shared encounters: the 32 deployments of T-2986, the listed appearances of T-4566, and the Blake Escarpment recordings of [T-3944](../../theories/current/already-clicking.md) and [T-1760](../../theories/current/newcomer.md). The observation that would separate an approach to the new track from ordinary shared hunting is extra closing of the resident–newcomer distance from the appearance minute to the next minute, larger than the same resident’s closing to other already followed whales in those same minutes, and larger than after circular shifts of the resident’s own minute rows.

This is not the turning test T-3944 left unrun. That test required clean beginnings, a faint-train screen and 910 effective listeners. The published clean rule still leaves 104 beginnings and 110 listener votes at `BLE2018-384`, and the [open track](../../LOG.md) still says a turning test needs twice as many clean beginnings. No course of that turning test is read here. A listed first appearance is not treated as a proven start of clicking.

## Closest results and shared encounters

- [T-3944](../../theories/current/already-clicking.md) · beginnings at `BLE2018-384`. No listener course was read. The turning test remains unrun.
- [T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566) · after a listed appearance, a resident did not turn towards that bearing. Distance was not the outcome. Open, waiting for review. This plan copies its screens for a listed appearance and names them below.
- [T-3175](../../discoveries/newcomer-course.md) · the newcomer’s own course follows the hunters already clicking, and the newcomer does not head straight for them. The resident’s distance to the newcomer was not scored.
- [T-1760](../../theories/current/newcomer.md) · residents did not shift depth by 10 m after a newcomer that first received a depth. The cue there is a first depth, not a first listed click, and pair distance was not scored.
- [T-2069](../../theories/failed/start-stop.md) · whales do not start or stop together. Most listed starts are turns towards or away from the recorder.
- [T-297](../../theories/current/pair-range.md) · on tagged pairs, coda bouts did not show two whales drawing closer. Those are Dominica tags, not these seafloor tracks.
- [Come nearer](../../theories/current/listener-summary.md) remains hardly tested for a listener.

Open pull requests searched on 28 December 2026 for a resident closing distance after a newcomer or a clean beginning: none owned this test. The contributor’s waiting pull requests #4229, #4510, #4565, #4566 and #4575 ask other questions. Merged #4219 is not repeated. #4575 scored click pace after clean beginnings, not distance after a listed appearance.

## Stage and check

Stage 4, Listener. These recordings were used before, so a timing excess cannot pass held, transferred or settled. The progress bar stays where it is. This study can at most put an exploratory pattern on record, or show that these tables cannot tell.

## What was already seen

Published pages named above. Table headers of `experiments/whale-minutes/minutes`, `whales` and `recordings`. Column meanings in [tools/whale-minutes.md](../../tools/whale-minutes.md). The distance formula in [pairs.py](../whale-minutes/pairs.py). Eligibility was counted from whether `depth` and `range` are present, not from their values: 857 resident–newcomer pairs have both whales’ depth and range in the appearance minute and the next minute, on 59 recorder-days and 5 recorders, and 675 of those pairs have another already followed whale with depth and range in those same minutes. No pair distance, no closing, and no depth or range value around an appearance has been computed for this question. No sound file is opened.

## Why the turning test is not run

T-3944’s [gate](../turn-to-starter/gate.md) required 910 effective listeners and found 447. The published clean rule leaves 104 beginnings and 110 listener votes at one recorder. The tables still hold the same 32 deployments. No new season has been added. The floor of that test is still missed, so this study does not spend it.

## Data

- Minute, whale and recording tables of [T-2986](../../tools/whale-minutes.md) by @lemonleks, already in the repository under `experiments/whale-minutes/`. One file per deployment, 32 deployments. SHA-256 of every input is in [inputs.sha256](inputs.sha256). Columns used: `recording`, `whale`, `minute`, `clicks`, `bearing`, `depth`, `range`; whale `first`, `interval`, `uneven`, `low`; recording `fit`, `seconds`.
- Day kinds from [days.csv](../whale-minutes/days.csv).
- Distance formula copied from [pairs.py](../whale-minutes/pairs.py): with `side` the circular difference of the two bearings, `metres = sqrt(max(0, r² + t² − 2 r t cos(side)) + (depth_b − depth_a)²)`, using the minute `range` as `r` and `t`. Height is unused. The formula is horizontal range plus depth difference, as published.
- Sound credit: ADEON and AEON, University of New Hampshire and JASCO Applied Sciences, kept by NOAA, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). The tables are measurements from that sound. No row of the tables is republished; only counts and scores.
- Known faults, from the whale-minutes guide:
  - Bearings have no compass. Differences are taken inside one recording, so north is unused.
  - Four deployments have mirrored bearings (`2022`, `2023`, `2024`, `AE22023-705`). Distances inside one recording are unchanged by a global mirror.
  - A minute with `clicks` 0 is dropped.
  - Virginia double clicks: on `VAC2018-510` and `VAC2019-510`, drop a whale whose `interval` is 1.4 or more and whose `low` is 0.9 or more.
  - Days of kind `other` are dropped. Empty `kind` is kept and reported.
  - Recordings with `fit` below 70, or with empty `fit`, are dropped.
  - Track numbers are local to a recording. No track is joined across recordings.
  - Depth and range need surface echoes. The published middle error is 6% of the range and 20 m of depth at two to three times the recorder depth, and two recorders side by side differ by 32 m in the middle case.
  - These screens are the listed-appearance screens of T-4566, copied here so a reader can recount without that pull request.

## Encounter and split

One recording is one view. One recorder-day, the recorder plus the UTC day of the recording name (`YYYYMMDD`), is the cluster. All recordings of one recorder-day stay together. The same calendar day at two recorders is two clusters, because the places differ. Every recorder-day is scored in one pass. There is no training split. The result is exploratory.

A partial recording name still carries a day in the first eight characters. Recordings that cross midnight keep the day of the recording start.

## Cue, caller, recipient, prediction time

- **New track.** A whale row whose `first` is at least 90.0 s, so that minute `m - 1` can exist, where `m = floor(first / 60)`. The appearance minute `m` must have a minutes row for that whale with `clicks` > 0, a finite `bearing`, a finite `depth` and a finite `range`. Minute `m + 1` must also have `clicks` > 0 and finite `depth` and `range`. Later minutes of the new track do not enter the score.
- **Resident.** Another whale in the same recording with minutes rows at `m - 1`, `m` and `m + 1`, each with `clicks` > 0 and a finite `bearing`. Minutes `m` and `m + 1` must also have finite `depth` and `range`. The resident’s `first` is strictly less than the new track’s `first`.
- **Comparison whale.** Another whale in the same recording, neither the new track nor the resident, whose `first` is strictly less than the new track’s `first`, with minutes rows at `m` and `m + 1` that have `clicks` > 0 and finite `depth`, `range` and `bearing`. The comparison whale must lie at least 15.0 degrees from the resident in minute `m`.
- **Separation.** Absolute circular difference between the resident’s bearing in minute `m` and the new track’s bearing in minute `m` is at least 15.0 degrees. The circular difference is `(a - b + 180) mod 360 - 180`.
- **Prediction time.** The end of minute `m`. Depths, ranges and bearings of minute `m` are available then. Minute `m + 1` is the outcome.
- **Caller and recipient.** The new track is the cue. The resident is the measured animal. A recorder hearing both does not show that either whale heard the other. Two tracks closer than 15 degrees may be one whale.

A listed appearance is not silence before it, and not proof that the whale had just begun to click. The new track often has no depth before minute `m`, so the pair’s own previous closing is not the baseline.

## Eligibility, in order, counts reported at each step

1. Recording `fit` is present and at least 70.
2. Day kind is not `other`.
3. New track `first` >= 90.0, appearance minute has `clicks` > 0 and finite bearing.
4. New track is not a Virginia tick by the rule above. Whale `uneven` is below 10, or empty. Empty `uneven` is kept.
5. Resident `first` is earlier, resident `uneven` is below 10 or empty, and the resident is not a Virginia tick.
6. Resident minutes `m - 1`, `m` and `m + 1` each have `clicks` > 0 and finite bearing.
7. Separation at minute `m` is at least 15.0 degrees.
8. The recording covers minute `m + 1`: `seconds` is at least `60 * (m + 2)`.
9. New track and resident both have finite `depth` and `range` in minutes `m` and `m + 1`, and `clicks` > 0 in those minutes.
10. At least one comparison whale meets the comparison rule above.

One new track can pair with several residents. Each pair is one row. Pairs of one recorder-day are averaged before the primary statistic. Steps 1 to 8 are the T-4566 screens. Steps 9 and 10 are added for distance.

## Outcome

`distance(a, b, t)` is the `pairs.py` metres of the two whales in minute `t`.

- Closing to the new track: `distance(resident, new, m) - distance(resident, new, m + 1)`. Positive means the pair became closer.
- Closing to comparison whales: the mean of `distance(resident, other, m) - distance(resident, other, m + 1)` over every comparison whale of that resident, new track and recording.
- Excess: closing to the new track minus closing to the comparison whales.

The new track’s later motion after minute `m + 1` does not enter. The resident’s closing to other whales already present is the history and shared-situation baseline. A shared hunt that brings every pair closer cancels in the excess.

## Score, null, floor

Primary statistic: unweighted mean of recorder-day means of excess.

Null: 999 circular shifts of each resident track’s minute rows, seed `20261228`. For a resident with minutes numbered in order, shift the sequence of its `(minute, bearing, clicks, depth, range)` rows by `k` steps along that resident’s own list, with `k` drawn for each resident and each shift from 1 to one less than the number of its minute rows. If a resident has fewer than 2 minute rows it cannot shift; such a resident cannot qualify anyway, because three minutes are required. The new track and the comparison whales stay fixed. Eligibility and the score are recomputed. One-sided p = (1 + number of shifts whose primary statistic is >= the observed primary) / 1000. If a shift leaves a recorder-day with no scored pair, that day is left out of that shift’s mean. If a shift scores no pair at all, its primary statistic is set to 0.

Support floor, required before any found or failed reading: at least 200 scored pairs, at least 20 recorder-days with a scored pair, and at least 3 recorders. If the floor is missed, the verdict is **inconclusive**. The eligibility count above is not the scored count: step 10 can still remove pairs.

If the floor is met:

- **exploratory support** only if the primary statistic is greater than 0, one-sided p is at most 0.05, the primary stays greater than 0 after leaving out the recorder-day with the most scored pairs, and the mean of recorder-day means of closing to the new track is greater than the mean of recorder-day means of closing to the comparison whales.
- **failed** if the primary statistic is at most 0, or if the 2.5th to 97.5th percentile of the recorder-day means of excess lies entirely below +100 m.
- otherwise **inconclusive**.

The percentile interval is the 2.5 and 97.5 percentiles of the recorder-day means, using linear interpolation at rank `(n - 1) * q`. With fewer than 8 day means the failed-by-interval rule is not applied; the floor already requires 20 days.

A 100 m extra closing is the smallest change this plan treats as worth a claim. The published depth disagreement of two recorders is 32 m in the middle case, and a 6% range error at a few kilometres is larger than that. A smaller excess can hide inside those errors.

**Other checks, no separate vote.** The same primary without days of empty `kind`; the same primary without `BLE2018-508`; each recorder separately; the raw closing to the new track; the share of pairs whose closing to the new track is positive.

## What could this study detect?

Presence of depth and range leaves 857 candidate pairs before the comparison-whale screen, almost all at Blake Escarpment. If step 10 leaves only a few recorder-days, a 100 m effect can be missed. If the floor is missed, the study stops at inconclusive and does not relax the 15 degree gate, the echo screen or the day rule. A simulation is not required before scoring because the sample is the published table, not a reserved field season; the floor is the protection against a tiny sample. Range error of several tens to hundreds of metres means this test can miss a slow approach.

## What would count against closing towards the new track

- Extra closing after the appearance is no larger than the closing to other whales already followed.
- Shifted resident rows produce an equal or larger primary statistic.
- The excess sits on one recorder-day.
- The new track only became localizable, so a change of measured range is an echo artefact rather than an approach.

Shared hunting, a turn that made the newcomer audible, two tracks of one whale, and echo error remain possible even if the planned excess appears.

## Commands, after this plan is committed

From the repository root, with the tables already in the checkout:

```sh
python3 -I experiments/resident-close-newcomer/score.py
python3 -I experiments/resident-close-newcomer/recount.py
```

The recount is a second program. It may share no scoring function with `score.py`. Both print the eligibility counts, the scored-pair count, the recorder-day count, the primary statistic, the shift p and the verdict.

Python 3.12, standard library only. No manual scoring steps.

## Rival predictions on the same pairs

| Explanation | Prediction |
| --- | --- |
| Resident closes on the newly listed track | Mean excess > 0; comparison closing smaller; shift p <= 0.05; not one recorder-day |
| Shared hunt, or both whales’ ordinary range change | Comparison closing as large as closing to the new track, so the excess is at most 0 |
| Listed appearance is a turn into the beam, not a start | A positive excess can still be an echo change; the comparison whales are the check named in advance |
| Two labels for one whale | Pairs under 15 degrees are already out; closer pairs are not scored |

## What this cannot show

That the resident heard the new track. That the new track had just begun to click. That the two tracks are two whales. A word or a translation. A causal effect of the sound. Independence from earlier uses of these tables. The clean-beginning turning test remains unrun.
