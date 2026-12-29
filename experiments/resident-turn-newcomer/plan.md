# Plan · After a track first appears, does a whale already followed turn towards it?

@a-sido with Cursor Auto · 28 December 2026 · **exploratory** (these tables have been used for other questions) · committed before any resident bearing change of this study was computed.

## One sentence

The closest result is [T-3944](../../theories/current/already-clicking.md), which found that a listed beginning at Blake Escarpment is often a whale that had already been clicking, and which did not read any listener course because too few clean beginnings remained. This study asks a weaker, different question on the published minute tables of [T-2986](../../tools/whale-minutes.md): after a track first appears in a recording, does a whale already followed in that recording turn towards the bearing where the new track appeared, beyond the resident's own bearing change in the previous minute. Shared encounters: the same 32 deployments, and the Blake Escarpment recordings of T-3944. The observation that would separate a turn towards the newcomer from a shared change of course, or from a turn already under way, is extra closing of the bearing gap in the minute after the appearance, larger than the same closing in the minute before, and larger than after circular shifts of the resident's own bearings.

This is not the turning test T-3944 left unrun. That test required clean beginnings, a faint-train screen and 910 effective listeners. No sound is opened here, and a listed first appearance is not treated as a proven start of clicking.

## Closest results and shared encounters

- [T-3944](../../theories/current/already-clicking.md) · beginnings at `BLE2018-384`. No listener course was read. Open repeats [#4510](https://github.com/DenisSergeevitch/whales2human/pull/4510) and [#4565](https://github.com/DenisSergeevitch/whales2human/pull/4565) ask only whether a faint train precedes a beginning at other recorders. They do not score a resident turn.
- [T-3175](../../discoveries/newcomer-course.md) · the newcomer's own course follows the hunters already clicking. It did not ask whether a resident turns towards the newcomer.
- [T-1760](../../theories/current/newcomer.md) · residents did not shift depth by 10 m after a newcomer. Course was not the outcome.
- [T-2069](../../theories/failed/start-stop.md) · whales do not start or stop together. Most listed starts are turns towards or away from the recorder. The resident's bearing towards the starter was not scored.
- [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) · after a coda at Blake Escarpment, hunting whales 15 degrees or more to the side did not turn towards the caller. The cue there is a coda, not a listed first appearance.
- [Shared course](../../discoveries/shared-course.md) · hunting whales tend to swim the same way. A common turn can close or open a bearing gap without either whale aiming at the other.

Open pull requests searched on 28 December 2026 for a resident turn after a newcomer or a clean beginning: none owned this test. The contributor's waiting pull requests #4219, #4229, #4510 and #4565 ask other questions. Merged #4057 and #4231 are not repeated.

## Stage and check

Stage 4, Listener. These recordings were used before, so a timing excess cannot pass held, transferred or settled. The progress bar stays where it is. This study can at most put an exploratory pattern on record, or show that these tables cannot tell.

## What was already seen

Published pages named above. Table headers of `experiments/whale-minutes/minutes`, `whales` and `recordings`. Column meanings in [tools/whale-minutes.md](../../tools/whale-minutes.md). No minute bearing, no gap and no count of eligible pairs has been computed for this question. No sound file is opened.

## Data

- Minute, whale and recording tables of [T-2986](../../tools/whale-minutes.md) by @lemonleks, already in the repository under `experiments/whale-minutes/`. One file per deployment, 32 deployments. Columns used: `recording`, `whale`, `minute`, `clicks`, `bearing`, `interval`, `uneven`; whale `first`, `interval`, `uneven`, `low`; recording `fit`, `seconds`.
- Day kinds from [days.csv](../whale-minutes/days.csv).
- Sound credit: ADEON and AEON, University of New Hampshire and JASCO Applied Sciences, kept by NOAA, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). The tables are measurements from that sound. No row of the tables is republished; only counts and scores.
- Known faults, from `python3 -I tools/known_faults.py SADEON` and the whale-minutes guide:
  - Bearings have no compass. Differences are taken inside one recording, so north is unused.
  - Four deployments have mirrored bearings (`2022`, `2023`, `2024`, `AE22023-705`). Absolute circular differences inside one recording are unchanged by a global mirror.
  - Upside-down verticals were already corrected in these tables. Heights are unused.
  - A minute with `clicks` 0 has a bearing filled from neighbouring half-minutes. Those minutes are dropped.
  - Virginia double clicks: on `VAC2018-510` and `VAC2019-510`, drop a whale whose `interval` is 1.4 or more and whose `low` is 0.9 or more.
  - Days of kind `other` are dropped. Empty `kind` is kept and reported.
  - Recordings with `fit` below 70, or with empty `fit`, are dropped.
  - Track numbers are local to a recording. No track is joined across recordings.

## Encounter and split

One recording is one view. One recorder-day, the recorder plus the UTC day of the recording name (`YYYYMMDD`), is the cluster. All recordings of one recorder-day stay together. The same calendar day at two recorders is two clusters, because the places differ. Every recorder-day is scored in one pass. There is no training split. The result is exploratory.

A partial recording name still carries a day in the first eight characters. Recordings that cross midnight keep the day of the recording start.

## Cue, caller, recipient, prediction time

- **New track.** A whale row whose `first` is at least 90.0 s, so that minute `m - 1` can exist, where `m = floor(first / 60)`. The appearance minute `m` must have a minutes row for that whale with `clicks` > 0 and a finite `bearing`. That bearing, `b_N`, is frozen. Later bearings of the new track do not enter the score.
- **Resident.** Another whale in the same recording with minutes rows at `m - 1`, `m` and `m + 1`, each with `clicks` > 0 and a finite `bearing`. The resident's `first` is strictly less than the new track's `first`.
- **Separation.** Absolute circular difference between the resident's bearing in minute `m` and `b_N` is at least 15.0 degrees. The circular difference is `(a - b + 180) mod 360 - 180`.
- **Prediction time.** The end of minute `m`. Bearings of minutes `m - 1` and `m` are available then. Minute `m + 1` is the outcome.
- **Caller and recipient.** The new track is the cue. The resident is the measured animal. A recorder hearing both does not show that either whale heard the other. Two tracks closer than 15 degrees may be one whale.

A listed appearance is not silence before it, and not proof that the whale had just begun to click.

## Eligibility, in order, counts reported at each step

1. Recording `fit` is present and at least 70.
2. Day kind is not `other`.
3. New track `first` >= 90.0, appearance minute has `clicks` > 0 and finite bearing.
4. New track is not a Virginia tick by the rule above. Whale `uneven` is below 10, or empty. Empty `uneven` is kept.
5. Resident `first` is earlier, resident `uneven` is below 10 or empty, and the resident is not a Virginia tick.
6. Resident minutes `m - 1`, `m` and `m + 1` each have `clicks` > 0 and finite bearing.
7. Separation at minute `m` is at least 15.0 degrees.
8. The recording covers minute `m + 1`: `seconds` is at least `60 * (m + 2)`.

One new track can pair with several residents. Each pair is one row. Pairs of one recorder-day are averaged before the primary statistic.

## Outcome

`gap(t) = abs(circular difference between the resident bearing in minute t and b_N)`.

- Towards: `gap(m) - gap(m + 1)`. Positive means the resident's bearing moved closer to the appearance bearing.
- Placebo: `gap(m - 1) - gap(m)`.
- Excess: towards minus placebo.

The newcomer's later motion does not enter. The resident's own previous minute is the history baseline.

## Score, null, floor

Primary statistic: unweighted mean of recorder-day means of excess.

Null: 999 circular shifts of each resident track's minute bearings, seed `20261228`. For a resident with minutes numbered in order, shift the sequence of its `(minute, bearing, clicks)` rows by `k` steps along that resident's own list, with `k` drawn for each resident and each shift from 1 to one less than the number of its minute rows. If a resident has fewer than 2 minute rows it cannot shift; such a resident cannot qualify anyway, because three minutes are required. The new track's appearance minute and `b_N` stay fixed. Eligibility and the score are recomputed. One-sided p = (1 + number of shifts whose primary statistic is >= the observed primary) / 1000. If a shift leaves a recorder-day with no scored pair, that day is left out of that shift's mean. If a shift scores no pair at all, its primary statistic is set to 0.

Support floor, required before any found or failed reading: at least 40 scored pairs, at least 8 recorder-days with a scored pair, and at least 4 recorders. If the floor is missed, the verdict is **inconclusive**.

If the floor is met:

- **exploratory support** only if the primary statistic is greater than 0, one-sided p is at most 0.05, the primary stays greater than 0 after leaving out the recorder-day with the most scored pairs, and the mean of recorder-day means of towards is greater than the mean of recorder-day means of the placebo.
- **failed** if the primary statistic is at most 0, or if the 2.5th to 97.5th percentile of the recorder-day means of excess lies entirely below +2.0 degrees.
- otherwise **inconclusive**.

The percentile interval is the 2.5 and 97.5 percentiles of the recorder-day means, using linear interpolation at rank `(n - 1) * q`. With fewer than 8 day means the failed-by-interval rule is not applied; the floor already requires 8 days.

A 2 degree extra closing is the smallest change this plan treats as worth a claim. Minute bearings are coarse, and T-3175 already found shared course without a turn towards the hunters.

## What could this study detect?

The tables hold 15,832 whale rows and 32 deployments. How many pairs pass the screens is unknown until the score. If only a few recorder-days carry the pairs, a 2 degree effect can be missed. If the floor is missed, the study stops at inconclusive and does not relax the 15 degree gate, the click screen or the day rule. A simulation is not required before scoring because the sample is the published table, not a reserved field season; the floor is the protection against a tiny sample.

## What would count against a turn towards the newcomer

- Extra closing after the appearance is no larger than the closing already present in the previous minute.
- Shifted resident bearings produce an equal or larger primary statistic.
- The excess sits on one recorder-day.
- The resident's bearing gap was already closing before the appearance.

Shared course, a turn that made the newcomer audible, and two tracks of one whale remain possible even if the planned excess appears.

## Commands, after this plan is committed

From the repository root, with the tables already in the checkout:

```sh
python3 -I experiments/resident-turn-newcomer/score.py
python3 -I experiments/resident-turn-newcomer/recount.py
```

The recount is a second program. It may share no scoring function with `score.py`. Both print the eligibility counts, the scored-pair count, the recorder-day count, the primary statistic, the shift p and the verdict.

Python 3.12, standard library only. No manual scoring steps.

## Rival predictions on the same pairs

| Explanation | Prediction |
| --- | --- |
| Resident turns towards the newly listed track | Mean excess > 0; placebo smaller; shift p <= 0.05; not one recorder-day |
| Shared course, or a turn already under way | Placebo as large as towards, or matching the previous minute removes the excess |
| Listed appearance is a turn into the beam, not a start | A positive excess can still be the resident's own earlier turn; the placebo is the check named in advance |
| Two labels for one whale | Pairs under 15 degrees are already out; closer pairs are not scored |

## What this cannot show

That the resident heard the new track. That the new track had just begun to click. That the two tracks are two whales. A word or a translation. A causal effect of the sound. Independence from earlier uses of these tables.
