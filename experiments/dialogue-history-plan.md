# Do three earlier codas improve the forecast of the next voice's opening?

[T02](../theories/current/shared-rhythm.md) · @ildarshidullin-png · 2026-12-20 · exploratory

A coda is a series of clicks. Given the first marked click of B after A,
I expect the **ordered last three openings of A** to predict how B's
series unfolds better than just the last opening of A. A persistent pace
or repertoire could explain an apparent match. Keep B's history and
local activity in both models, then ask whether A's older *order*
matters beyond the average of those two openings.

This extends the sequence question of [Assayag et al.](../SOURCES.md#s19a-retagged-deployment)
and [paired openings](../theories/current/paired-opening.md). Compare
[#92](https://github.com/DenisSergeevitch/whales2human/pull/92) on who
and when, [#114](https://github.com/DenisSergeevitch/whales2human/pull/114)
on reconstruction with later context and
[#135](https://github.com/DenisSergeevitch/whales2human/pull/135) on
changes of type. I have seen related results, role counts and some of
these recordings in earlier work. No scores for this test yet.

## Freeze the observations

- Use [S01](../SOURCES.md#s01-dominica-dialogues) development dates
  only, one tag each (106a 114b 119b 061b 078a 085a 090a). Hold out
  each date in turn. No spent dates. Then train on all seven to score
  [S19A](../SOURCES.md#s19a-retagged-deployment) sw103a only and
  [S04](../SOURCES.md#s04-may-recordings) May 20 and 23 separately.
  Use the [27 sheets](README.md#other-recordings) and #11 exclusions
  (nonbinary sheets, 140b_27, 143a_8). B is the wearer, A one
  specific other local Whale label (S04 pools others). Use Focal for
  S19A. No cross-REC or cross-sheet histories. As a separate
  stress test use [S05](../SOURCES.md#s05-birth-encounter) once, any
  B, roles by SegmentWhale within Recording. One birth date.
- One chance per B start. Require the immediately preceding start
  from A 1.05 to 10 seconds earlier and the last three A and last
  B starts all within the preceding 60 seconds. No tied starts
  among these five or nonpositive internal gaps. Use only counts
  of **additional** clicks by 250, 500, 750 and 1000 ms from
  each first click, including the boundary. Predict B's four counts
  at its first click. No type labels or later context. Require
  at least two marked clicks per series. Score annotations only.
- Validation after the fact, never features. Exclude windows with
  another row's click within 2 ms of any of the five opening trains'
  clicks through 1 s. Exclude disputed wearer credits among the five
  (same day, different tag marked focal, equal length, all gaps
  within 2 ms, at least three clicks). Check for delayed copies by
  dropping windows where any A and B of the five have their first
  two gaps matching within 2 ms. Also check a 500 ms margin after
  A's count window. No inference of hearing, silence or stable identity.

## Models and decision

For each training set, standardize each input column by its population
mean and SD (constant SD set to one). Fit four ridge regressions with
an intercept, minimizing summed squared error plus 10 times the sum
of squared slopes. No clipping. All models see B's last four-count
vector, seconds since each of the four history starts and number of
starts in the preceding 10 seconds. Compare on identical cases.

1. Own history and timing alone, then **latest** adds the latest A vector.
2. **Mean** adds to latest the average of A's two earlier vectors.
3. **Ordered** adds to mean the middle minus oldest vector.
4. Predict again with the two older openings swapped at test time,
   holding their start times and the ordered fit fixed. Also repeat
   B's last vector directly.

Primary gain = latest minus ordered mean squared error per coordinate.
Average cases within each date then dates equally within each set.
Print cases, exclusions, per-date errors, wins/ties/losses, leave-one-
test-date-out range and row-level predictions/errors with `--details`.
Check refitting without the largest training date per fold, and
filter test cases for each acoustic guard separately.

Require ≥50 cases across ≥4 development dates and ≥10 across ≥2
transfer dates for their respective verdicts. Nonpositive primary
gain in either supported set fails the prediction there. Candidate
only if both supported, ≥2% relative reduction in each, better than
all alternatives including swapped and mean, and positive gain after
each deletion, refit and guard in each set. Otherwise inconclusive.
These are practical screens, no population significance claim. S05
cannot change the verdict. Verify selections and scores independently.

Run `python3 -I experiments/dialogue_history.py "$D"` then repeat
with `--transfer` for the extra dates and stress test. Use the
[launch checksums](inputs.sha256) for S01, S04 and S05, the S19A CSV
and hash in the ledger at the root of `D`, NumPy and xlrd. Freeze
the scorer before opening the transfer results. Keep failures.
