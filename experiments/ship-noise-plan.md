# Plan: does ship noise loosen the timing between two callers?

Written before running the scorer in this branch. Status: **exploratory**.
I had already run a pilot on the same tables, described under
[Data already examined](#data-already-examined). The rule below differs from
the pilot in its unit, its tag choice and its null, but it cannot confirm
anything on these dates.

Owner @gulldan. Agent: Claude (plan, scorer and records).

## Question

Codas in a bout overlap more often than chance and follow one another after
a short pause less often than chance (see [T-129](../theories/current/role-free.md)
for the overlap count). Two explanations predict different things when a
ship passes.

- **Hearing.** Each whale times its codas against what it hears from the
  other. Ship noise masks the other whale, so both departures from chance
  should shrink.
- **Shared state.** The callers follow a common context or their own
  rhythms. Masking the other whale changes nothing once each whale's own
  call rate and coda duration are kept fixed.

The masking variable comes from outside the animals. That is the reason to
try it.

- **Acoustic distinction.** The ship-noise label `URN` (1 noise, 0 quiet)
  that Diamant et al. attached to focal codas ([S82R](../SOURCES.md#s82r-recording-identifiers),
  `codasp_w_urn.csv`). `-1` and missing are unlabelled.
- **Callers.** Local `Whale` labels in the retagged table
  ([S19A](../SOURCES.md#s19a-retagged-deployment)). They are labels, not
  identified animals, and [T-297](../theories/current/pair-range.md) showed
  that timing cannot confirm them.
- **Behaviour.** For every pair of consecutive coda starts in a bout, by
  different labels: **overlap** if the later coda starts before the earlier
  one ends, **turn** if it starts 0–2 s after the earlier one ends.
- **Unit.** A bout: consecutive codas of one tag and one `REC` whose starts
  are at most 60 s apart. Dates are the independent groups.
- **Expected direction under hearing.** In noise the overlap excess is
  smaller and the turn deficit is smaller (closer to zero).

## Who qualifies

1. Join S19A to the noise table on `codaNUM2018 == codanum`. Require equal
   `Duration` within 1 ms on every joined row, otherwise stop.
2. One tag per date, the tag with the most labelled codas (0 or 1), ties to
   more rows: sw061b, sw078a, sw085a, sw090a, sw091b, sw097a, sw100b,
   sw103a, sw106a, sw114b, sw115b, sw119a, sw134a. sw133a has only `-1`
   labels and sw133b none. The other tags are possible second views of the
   same exchanges and are not used.
3. A bout qualifies with at least 6 codas and at least 2 `Whale` labels.
4. A bout is **quiet** if all its labelled codas are 0, **noise** if all are
   1. Bouts with both labels or with no labelled coda are counted and left
   out. Non-focal codas inherit the bout label. This assumes the ship is
   audible to every caller in the bout.

## Score

For each bout draw 500 surrogates (seed 82). In a surrogate each label keeps
its first start, the order of its own start-to-start intervals is permuted
and its coda durations are permuted among its own codas. This keeps each
whale's rate, rhythm distribution and durations and removes timing between
whales. Expected counts are surrogate means.

For a condition, `excess = (observed − expected) / consecutive pairs`,
pooled over its bouts, separately for overlaps and turns.

- `D_overlap = excess_overlap(noise) − excess_overlap(quiet)`, hearing
  predicts below zero.
- `D_turn = excess_turn(noise) − excess_turn(quiet)`, hearing predicts above
  zero.

**Null for the labels.** Ship passes come in runs, so neighbouring bouts are
not independent. Within each date, keep the bouts in time order and rotate
the sequence of labels by every non-zero offset. Draw one rotation per date,
9,999 times. One-sided tail in the predicted direction, with the observed
value counted once.

**Uncertainty.** Date bootstrap (9,999 draws) of both differences. Per-date
differences for dates with both conditions. Leave-one-date-out range.

## Decision

- **Supported (exploratory)** if either tail is ≤ 0.025 (two scores) and
  that difference keeps its sign after leaving out each date in turn.
- **Against** if either difference lies in the opposite direction with an
  opposite tail ≤ 0.025.
- **Inconclusive** otherwise, or when fewer than 5 dates have both
  conditions or either condition has fewer than 150 consecutive pairs.

## Guards and what this cannot exclude

- **Coverage.** Noise may hide the other whale from the annotator, not from
  the whale. Report the share of non-focal codas, labels per bout and codas
  per bout in each condition. A drop in noise would explain a weaker
  pattern without any change in behaviour.
- **Own calling.** Diamant et al. report shorter codas in noise. The
  surrogates keep durations and rates, so this alone moves neither excess.
  Report mean duration and mean start-to-start interval by condition.
- **Credits.** If two labels in a bout are one source, its "overlaps" and
  "turns" are not exchanges. The comparison between conditions assumes the
  same credit error rate in both.
- **Selection of tags** used the count of labelled codas, not outcomes.
- **Sensitivity, reported and not used for the verdict.** All tags instead
  of one per date. Turn window 0–1 s and 0–3 s. Bout gap 30 s and 120 s.

## Data already examined

Pilot on the same two tables before this plan, with `REC` as the unit, all
tags, and labels shuffled within date: 58 quiet and 36 noise recordings.
Overlap rate 0.296 quiet, 0.238 noise. Turn excess −0.145 quiet, −0.080
noise, difference +0.065 (shuffle p 0.088). Overlap excess +0.084 quiet,
+0.066 noise, difference −0.018 (p 0.356). I also saw that labels come in 1
to 14 runs per tag and that `REC` `sw061b00` covers 838 rows over about
three hours, which is why the unit here is a gap-defined bout and the label
null is a rotation.

## Command

```sh
python3 -I experiments/ship_noise.py "$D/retagged/codas.csv" "$D/S82R/codasp_w_urn.csv" --details
```

Standard library only. The script checks both SHA-256 values before reading.

## Added after scoring, 2026-12-21

The plan above is unchanged. After the run I fetched the open pull
requests and found three that bear on it.
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124) and
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104) already
measure the turn deficit and overlap excess with an interval null and
bout-level rotations, so the two scores here are theirs applied to a new
contrast. [#345](https://github.com/DenisSergeevitch/whales2human/pull/345)
shows that the noise label is strongly tied to depth and vertical speed.
The guards above do not cover that rival. The [result](../theories/current/ship-noise.md#what-weakens-it)
names it as the main limitation.

## Change after review

Added 2026-12-21 after the first result and the [automated review](https://github.com/DenisSergeevitch/whales2human/pull/477#discussion_r4997928662). The text above is unchanged. The label rotation now draws every offset, zero included, because the non-zero rule above understates the tail. The script prints both versions and the verdict uses the corrected one. Caller labels are sorted before the seeded surrogates so that a rerun prints the same numbers. See [Changes after review](../theories/current/ship-noise.md#changes-after-review).
