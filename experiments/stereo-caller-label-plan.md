# Plan · A stereo direction label for callers, and two timing effects rescored with it

Owner: @egbred. Agent: Claude Opus 5.5 wrote this plan and will write the
scorer and a separate check, then score once. Track ID `[NEW]` until a PR
number exists. **Exploratory** (see "What was already seen").

Follows the [tag audio audit (#748)](https://github.com/DenisSergeevitch/whales2human/pull/748).
It found that the table's caller (`Focal`) labels track loudness, so
agreement with them cannot validate identity. Builds on stereo delay
checks by @abarsegov ([#465 comment](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904556802)),
@weals-theater ([#552](https://github.com/DenisSergeevitch/whales2human/pull/552))
and @Waland2 ([#787](https://github.com/DenisSergeevitch/whales2human/pull/787)).
Each of those used integer-sample delays on a few pairs or as a steadiness cue.

## Question

The strongest listener-like timing results in the repo could be
artefacts of caller labels: one whale's codas annotated as two voices.

- [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
  (@Takexito): the wearer starts a coda in the second after another
  voice's first click about 2.5× as often as its own cycle predicts.
  2015-03-02 (sw061b) holds 135 of its 262 cue events.
- [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)
  (@Takexito): the mirror case, other voices starting in the second
  after a wearer onset. The excess sits mostly in codas carrying the
  wearer's pulse interval. The PR names "wearer codas labelled as
  another voice" as a rival that is not excluded.

**Can the direction of arrival on the tag's two hydrophones tell whether
the two codas of a key pair come from two different whales, without
loudness and without annotators? Does each raw excess survive when only
two-source pairs count?**

This measures who made a sound, not who heard it.

## Physics and literature

- A sound reaches the two tag hydrophones with a delay `τ = d·cos θ / c`.
  Here d is the spacing and θ the angle to the hydrophone axis. One
  receiver pair gives one cone angle, not a bearing.
- The wearer's own clicks come from a nearly fixed direction relative to
  the tag. Other whales come from directions that change as they move.
- DTAGs used this to separate the tagged whale from others. In
  [Shaffer et al. 2013](https://doi.org/10.1121/1.4776177) (JASA 133:1770), the two
  hydrophones were 2.5 cm apart, with AoA = sin⁻¹(τc/d), after Johnson
  et al. 2006. That paper also uses the tagged beaked whale's AoA as an
  indicator of head turning, so the wearer's angle is not strictly constant.
- For sperm whale codas, [Oliveira et al. 2016](https://doi.org/10.1121/1.4949478)
  assigned a coda to the tagged whale when its AoA matched the AoA of the
  tagged whale's usual clicks shortly before or after. They kept an
  "uncertain" class and showed step changes when the tag moved on the whale.
- The S07 clips are coda crops (coda ± 0.5 s). They contain no usual
  clicks, so the published wearer anchor is not available. This plan
  therefore uses a **relational** label: two codas a second apart that
  arrive from clearly different directions cannot be one whale.
- No published hydrophone spacing was found for the DSWP DTAG-3. At
  120 kHz one sample is 8.33 µs. With 2.5 cm the physical range is
  about ±17 µs (±2 samples), so sub-sample delays are required.

## What was already seen (feasibility, before this plan)

Phase 1 was run outcome-blind. No hazard, ratio or expected count for
any timing effect was computed, but some delay differences were seen.

- **Coverage.** Using an approximate re-implementation of the event
  definitions, I counted key events whose target coda lies in the
  stereo block. On all of sw061b this gives 137 key events for #737
  (135 published), 113 for #548 (112 in #552) and 83 for #465 (82
  published).
  - In the stereo block (S19A lines 2–219): **#737 has 37**, **#548 has 18**
    and **#465 has 6** (@abarsegov found the same 6).
  - #516 and #738 have no stereo audio (S04 is mono 60 kHz). The sw140a/b
    overlap holds at most 2 #516-like cue starts.
- **Measurability.** Label-free, on all 218 clips:
  - **Two implementations.** The median |M1 − M2| is 0.16 µs.
  - **Within-coda spread.** The median MAD of click delays within a
    coda is 0.26 µs.
  - **Same-source split halves.** Odd versus even clicks of a coda
    (≥ 6 clicks, n 50) give a median difference of 0.13 µs and a 95th
    percentile of 0.59 µs.
  - **Distinct-source pairs.** These are 54 pairs of annotated trains that
    overlap in time; one whale cannot make two simultaneous trains.
    Their median |Δ| is 13.2 µs; 53 of 54 exceed the same-source 95th
    percentile, and AUC = 0.984.
  - None of the 54 is a constant-offset copy (echo screen). Two
    double annotations were excluded.
- **What I saw that touches the outcomes.**
  - The list of those 54 overlapping pairs with their |Δ| was printed, and
    it includes key pairs of both effects.
  - All 54 pairs had opposite table roles.
  - Per-REC delay summaries by table `Focal` flag were printed.
  - I looked at the coda-by-coda delays of REC `sw061b001_124` and
    `sw061b001_7071`.
  - The delays of the wearer-labelled codas jump between RECs and
    sometimes within one, by up to about 12 µs in 3 s in `_7071`.
  - Hence: **exploratory**, a sensitivity analysis on reused recordings.

## Data

- [S07](../SOURCES.md#s07-wham-clips) WhAM/DSWP clips 1204–1422 at
  `a2e5d6d` (CC BY 4.0), 120 kHz stereo. Clip 1390 has no row.
- [S19A](../SOURCES.md#s19a-retagged-deployment) lines 2–219, which
  are all rows of the ten `sw061b001_*` RECs on sw061b (2 March 2015).
- **Join**, as in #748 and R2's review:
  - order lines 2–219 by first appearance of `REC`, then `Whale`
    (numeric), then line;
  - assign clips 1204–1422 in order, skipping 1390;
  - assert `len − 1 s = Duration` within 2 samples. This is our
    inference; the release has no per-file metadata.
- [S01](../SOURCES.md#s01-dominica-dialogues) is not needed; the subset
  is one tag on one date.

## Measurement (fixed)

- **Clicks.** Each annotated click is at 0.5 s + cumulative `ICI` in
  its own clip. Locate it as the largest |ch1|+|ch2| sample of a 2–45 kHz,
  4th-order Butterworth, zero-phase band within ±2 ms.
- **Acceptance.** A click is accepted only if all four hold:
  1. No click of another S19A train on the tag is predicted within ±3 ms.
  2. No raw sample within ±0.5 ms reaches 0.999 full scale.
  3. The peak is at least 10× the clip's median absolute filtered level
     on both channels.
  4. The normalized peak correlation is ≥ 0.7, with the maximum not at
     the search edge.
- **Delay, M1.** Cross-correlation of 1 ms Hann windows (±0.5 ms),
  zero-padded ×32 (sinc interpolation), maximum within ±40 µs.
- **Delay, M2** (check script only). `resample_poly` ×8 of a 2 ms
  window, time-domain dot products, parabolic vertex.
- **Coda delay.** The median of its accepted clicks. The coda is
  **measured** if it has ≥ 3 accepted clicks.

## The label

For two measured codas X and Y, take Δ = |delay X − delay Y|:

- **two sources** if Δ > 4.0 µs (about half a sample, ≥ 6× the
  same-source 95th percentile);
- **same direction** if Δ ≤ 2.0 µs;
- **unresolved** if 2.0 < Δ ≤ 4.0 µs;
- **unmeasured** if either coda is not measured.

"Two sources" is the informative class. "Same direction" does not mean
the same whale: two whales on the same cone, or a tag slip, also give it.
This label uses no level, no `Focal` flag and no table IPI.

## Effects rescored (on the stereo subset only)

My own definitions, matched to the published ones as above. Times are
`TsTo` plus cumulative ICIs; a row is complete if `nClicks` ≤ 40 and all
gaps are present. The 30 s activity clusters are those of #548 and #737.

- **J737 (#737).**
  - Target: a wearer row B whose previous wearer row A on the tag is complete.
  - B must start after A ends, within 60 s, in the same cluster.
  - Cue: an other-voice row with its first click in (S_B − 1 s, S_B].
- **J548 (#548).**
  - Target: an other-voice row B whose previous row of the same voice
    (Tag, REC, Whale) is complete, with the same constraints.
  - Cue: a wearer row onset in (S_B − 1 s, S_B].
- **#465** (6 key events) and **#516/#738** (no stereo audio) are not
  scored. They are reported as evidence gaps.

### Statistics

- **Observed counts.** O_t is the number of targets with ≥ 1 cue (table
  roles). O_s is the number of targets with ≥ 1 cue whose pair with the
  target is "two sources".
- **Expected counts.** Within each activity cluster, rotate all
  cue-role rows circularly, each carrying its own delay and measurement
  status, by one uniform offset over the cluster span. Targets stay fixed.
  - E_t and E_s are means over 999 seeded draws (seed 20261221).
  - p_s = (1 + #draws with count ≥ O_s) / 1000.
- **Ratios.** R_t = O_t / E_t and R_s = O_s / E_s. The retained share of
  the excess is ρ = (R_s − 1) / (R_t − 1).
- These are rotation O/E counts, **not** the published hazard models: no
  own-cycle baseline. They answer one question: does the raw excess in
  this subset need pairs that may be one whale?

### Pair audit (descriptive, beside the rescoring)

For every key target, classify the pair (latest cue, target) as two
sources, same direction, unresolved or unmeasured. Controls are all
(cue-role, target) pairs whose cue onset lies in (S_B − 10 s, S_B − 1 s],
the same roles outside the key window. Report the class shares for key
pairs and control pairs. Under the artefact reading, key pairs are
same-direction far more often than control pairs.

## Decision rule (frozen)

For each effect:

1. **Coverage.** Fewer than 20 key targets with a classified pair (not
   unmeasured): **evidence gap**. Report the counts and stop.
2. **Informative subset.** If R_t < 1.2, the subset has no excess to
   rescore: **uninformative**.
3. **Survives the stereo label:** ρ ≥ 0.5 and p_s ≤ 0.05.
4. **Explained by possible same-source pairs:** (ρ ≤ 0.25 or R_s ≤ 1)
   and p_s > 0.05.
5. **Otherwise inconclusive.**
6. **Guard.**
   - Leave each REC out, with 199 draws, and report ρ.
   - If "survives" holds but ρ < 0.25 without the REC with the most key
     targets, downgrade to **inconclusive**.
   - Report every key pair by S19A line.

## Controls and checks (reported, not used to change the verdict)

- **Delay shuffle.** Permute coda delays among the measured codas of each
  REC, keeping times and roles. Recompute O_s and E_s (199 shuffles, 199
  draws each) to show what an uninformative label would do.
- **Thresholds.** Two-source cut-offs of 3.0 and 6.0 µs, and unresolved
  pairs counted as two sources.
- **Double annotations.** Pairs sharing ≥ 2 clicks within 1 ms are
  reported separately (they are one coda).
- **Echoes.** A train that is a constant-offset copy (spread ≤ 1.5 ms,
  |offset| < 50 ms, ≥ 3 clicks) is flagged.

## Second implementation

`stereo_caller_label_check.py` is written separately from the scorer:

- its own parser and join;
- M2 delays;
- the rotation expectation evaluated exactly on a 5 ms offset grid
  instead of random draws.

It must reproduce O_t and O_s exactly, E within 2% and every pair class,
or list the pairs where M1 and M2 straddle a threshold. Self-tests on
synthetic data come before any real run:

- a planted two-source joining effect must survive;
- a planted same-source split artefact must be "explained";
- a shuffled-time null must not survive.

## Strongest rivals and limits

- **Same-direction pairs need not be one whale.** The label can show two
  whales; it cannot show one.
- **A tag slip or a sudden posture change** within a second could make
  one whale look like two. This is rare on the 1 s scale, but such jumps
  exist on the 3 s scale (`_7071`).
- **Subset.** About 2 hours of one tag on one date. It covers about 14%
  of #737's cue events (37 of 262) and about 7% of #548's (18 of 275). A
  result here does not transfer to the other 13 dates.
- **Not the published hazard models.** The rotation O/E cannot exclude
  the own-cycle rival that those models handle.
