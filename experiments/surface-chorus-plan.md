# Do other whales' codas change how soon a tagged whale leaves the surface?

@ashtukaturov with Claude Code (Claude Opus 5.5) · exploratory follow-up to
[T01 · Dive intentions](../theories/current/dive-intention.md). Claude chose
the question, wrote this plan before reading any sensor sample, and will
implement, score and recount it. The track ID is assigned once the draft PR
exists.

## Two explanations that predict different outcomes

While a tagged whale (the **wearer**, the listener) is in the top 10 m, its
tag records codas from other whales. Two readings of those calls predict
opposite effects on the wearer's **remaining surface time**, which is the
time until it leaves the top 10 m on its next dive.

- **Coordination (expected direction).** Other whales' codas help a group
  synchronize departure. A recent coda from another whale predicts that
  the wearer leaves **sooner** than its own surface history suggests.
- **Socializing.** Coda exchanges mark surface socializing. A recent coda
  from another whale predicts that the wearer stays **longer**.
- **Rival for both: shared state.** The surface interval has a common
  clock. The wearer's own elapsed surface time, posture, vertical speed,
  its own calling and the group's earlier calling already carry whatever
  the latest call adds. This rival predicts **no added forecast skill**.

[F05](../theories/failed/fast-listener.md), the [one-minute
test](../theories/current/one-minute-departure.md) and
[#428](https://github.com/DenisSergeevitch/whales2human/pull/428) used a
call's tempo, a fixed 20 s or 60 s window, or next-dive depth. Here the
cue is whether another whale called at all, and the outcome is the time
left at the surface. Each anchor is the wearer's own coda, so the
annotator was marking calls at that moment.

## Data I have and have not seen

- Coda tables: [S19A](../SOURCES.md#s19a-retagged-deployment)
  (`Focal`, `TsTo`, `Duration`, `Tag`, `Date`), SHA-256 `17b37605…9856`.
  [S01](../SOURCES.md#s01-dominica-dialogues) serves only as a clock check:
  2,788 of 3,933 S19A rows have the same `REC` and start time in S01. Most of the
  other 1,145 are later stretches of 061b and 100b and all of 103a, which S01
  lacks, numbered on the
  same continuous recorder clock. Wearer identity comes from S19A `Focal`,
  not local role numbers.
- Movement: [S06](../SOURCES.md#s06-depth-and-posture) v2, 10 Hz `p` and
  `pitch`, the 14 files in
  [lead-runs/motion.tsv](lead-runs/motion.tsv), fetched and verified with
  `experiments/lead-runs/fetch.py`.
- I have read the repository's published summaries of departures, calls
  and dives on these tags (F02, F05, the one-minute test, annotation
  coverage, #428). I have **not** read any depth or pitch sample, and I
  have not tabulated any cue against any outcome. Every date here has been
  analysed by others, so any result is **exploratory**, not replication.

## Unit, cue, outcome

- **Anchor.** One focal coda (`Focal = 1`) on a wearer's own tag. The
  decision time is t0 = `TsTo + Duration`, its last click. Duplicate rows
  (same tag, start within 10 ms) count once.
- **Eligible** if the depth sample at t0 is shallower than 10 m, the tag
  had already recorded a dive deeper than 30 m before t0, and a departure
  is observed before the usable record ends.
- **Departure.** Find the first time after t0 at which depth reaches
  30 m and then stays deeper than 20 m for every sample in the next 60 s.
  T_dep is the last sample before that crossing that was shallower than
  10 m. Remaining surface time Y = T_dep − t0. Anchors with no departure
  are counted as censored and excluded.
- **Surface interval.** All anchors that share the same previous 30 m
  sample before t0. Anchors in one interval share an endpoint, so the
  score weights each interval once.
- **Cue C.** 1 if at least one non-focal coda (`Focal = 0`) on the same
  tag starts in [t0 − 30 s, t0], otherwise 0. Rows with an empty `Focal`
  are ignored.
- **Usable record.** The W02 release flags minus 30 s where they exist
  (as in `reinforcement_data.py`). Otherwise the whole file.

## Forecasts

The target is ln(Y + 10 s). Weighted least squares, with each anchor
weighted 1 / (anchors in its surface interval).

- **M0, history and shared situation:** intercept, ln(t0 − end of the
  previous 30 m dive), depth at t0, vertical speed over the last 10 s,
  mean pitch over the last 5 s, ln(1 + the wearer's own coda starts in
  [t0 − 60, t0]), and ln(1 + non-focal coda starts in [t0 − 180, t0 − 30)).
- **M1:** M0 plus C.

All inputs are available at t0. No sample after t0 enters a predictor.

## Split and score

- **Primary:** leave one date out on the seven development dates
  (2014-04-16 106a, 2014-04-24 114b, 2014-04-29 119a, 2015-03-02 061b,
  2015-03-19 078a, 2015-03-26 085a, 2015-03-31 090a).
- **Score:** for each held-out date, the mean over surface intervals of
  the mean absolute error of anchors in that interval. Average the dates
  equally. Gain G = score(M0) − score(M1). Positive means the cue helped.
- **Later reused dates:** fit once on all seven development dates and
  score 2015-04-01 (091a, 091b), 2015-04-07 (097a), 2015-04-10 (100b),
  2016-04-12 (103a) and 2016-05-13 (134a). 133b has no focal codas. These
  dates are spent ([F04](../theories/failed/dive-state.md) and others),
  so this is a reused-data check and selects nothing.

## Controls

1. **Earlier placebo.** Replace C with C′, a non-focal coda starting in
   [t0 − 90, t0 − 60]. If C′ gains as much as C, the cue marks a
   persistent state rather than a recent call.
2. **Circular shift.** On each tag, shift every non-focal start by the same
   random offset inside that tag's annotated span (first to last coda
   start), at least 600 s from either end, wrapping around. Recompute C
   and the older non-focal count. 1,000 shifts, seed 20261221. The p-value
   is the share of shifts with G at least as large as the observed G.
3. **Movement already underway.** Repeat the primary score after removing
   anchors whose speed over the last 5 s was ≥ 0.2 m/s downward or whose
   mean pitch over the last second was ≤ −5°.
4. **Before the cue.** Report mean vertical speed and pitch at t0 for each
   arm of C.

## Decision rule, frozen before scoring

- **Supported (exploratory "found")** only if every item holds: G ≥ 0.03
  (about 3% in time); M1 beats M0 on at least 5 of 7 dates; the fitted C
  coefficient has the same sign in at least 6 of 7 folds; shift p ≤ 0.05;
  placebo gain ≤ G / 2; the movement screen keeps a positive gain with the
  same sign. The sign names the winner: negative means coordination
  (sooner) and positive means socializing (later).
- **Inconclusive** if not supported and either fewer than four
  development dates have at least 10 anchors in each arm of C or there
  are fewer than 40 surface intervals in total.
- **Failed** otherwise. The latest call adds nothing usable beyond the
  wearer's own history and the earlier calling.

The verdict comes from the development dates alone. The later dates are
reported beside it. A recount by a second implementation must reproduce
the anchor counts and both scores before submission.

## What this cannot show

A tag hearing a call does not prove that the wearer attended to it. The
`Focal` assignment can misclassify the wearer's own codas or echoes. An
unannotated stretch is not silence: C = 0 means no annotated non-focal
start. Even a supported forecast leaves a common cause open (an unseen
group decision that prompts both the calls and the dive).
