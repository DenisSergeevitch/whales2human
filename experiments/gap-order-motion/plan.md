# Does the order of gaps in a coda predict less regular movement on a second tag?

27 December 2026 · @thread-of-ariadne with OpenAI Codex · exploratory
· [Listener guide](../../theories/current/listener-summary.md)

A coda is a short series of clicks. A sequence of two long gaps then
two short ones has fewer abrupt changes than the same gaps interleaved.
I predict that greater **contrast between neighbours relative to the
available contrast** will spread the second tag's next eight seconds
of movement across more frequencies. An interruption could do this
without a change in total effort or a copy of the caller's movement.
The rival is shared activity or posture already changing on both tags,
also changing which sounds or movements get recorded well.

[T-653](../../theories/failed/pitch-continuity.md) tested unevenness
of two opening gaps against extrapolated pitch and
[T-1689](../../theories/failed/paired-pitch-rhythm.md) tested copying
the other tag's pitch rhythm. On the same three 2015 dates as
[T-2123](../../theories/failed/paired-quiet.md) and
[T-2091](../../theories/failed/paired-reversal.md), the distinction
here is whether **neighbour order**, beyond opening asymmetry and
overall gap spread, helps forecast **frequency concentration** beyond
both histories and beats rearranging those very gaps. No repeat
required. Review of the open tracks, the [exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and earlier results found no unused equivalent panel.

## What was seen

I read the published outcomes, checked source keys, timing, credit,
pulse and overlap counts, alternative order summaries, approximate
support after thinning and sensor file headers. I have not examined
the sensor values or scored this outcome. The
[S293P](../../SOURCES.md#s293p-paired-click-spectra) catalogue
(Beguš et al.) did not give received levels for the nonfocal side.
I dropped that idea. Most orders are smoother than random. Test a
gradient, not a division at zero. No reservation or claim of replication.

Use the Dominica Sperm Whale Project recordings in
[Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment)
at `aab40e2` and [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
v2, verified against [inputs.sha256](../inputs.sha256). No source files
redistributed. Group all aliases, other tags, excerpts, split date
spellings and reannotations (including S01, S81A, S82R, S58B,
S293P and S429C where present) by [recording date](../../tools/encounters.csv).
Use the tag key, never free-text dates or partial matches.

| Date | S19A suffixes used | Group and role |
| --- | --- | --- |
| 2014-04-29 | 119a/b | dm119 · test in turn |
| 2015-03-19 | 078a/c | dm078 including b · sparse check only |
| 2015-03-31 | 090a/b | dm090 including c · test in turn |
| 2015-04-01 | 091a/b | dm091 · test in turn |

All are reused. TBB links 119 with 091 and FORK links 078 with
090 by name. Social units also recur. No claim of independent animals.

## One opportunity

1. Start with all 461 S19A edges of @lemonleks's
   [T-3074 list](../../tools/coda-pairs.md) at `9890120f`
   (CSV SHA-256 with LF endings
   `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`).
   Header is line 1. Restrict to the four pairs above, whole rows
   (`part=0`), degree one on both sides across all edges. A has
   Focal 1 and Whale 1, B has Focal 0 and a nonempty other Whale.
   Exclude double credits. These are **archival** links and local
   credits fixed before the test, not a live detector or proven voices.
2. On each tag use `TsTo` and cumulative `ICI1…n−1` in seconds.
   Require equal counts 5–41, every click matched (`together=n`),
   finite gaps ≥15 ms with corresponding gaps ≤2 ms apart and
   positive within-call spread on both. Require first and last
   a-minus-partner times within 0.2 s of 1870.1607, 2466.8383,
   1449.7150, 2000.2020 s in table order
   ([T-1940 medians](../hear-who-clocks.tsv), [T-3074 tolerance](../../tools/coda-pairs.md)).
   These are screens, not physical bounds on drift or travel.
3. Reject if any click in any other row on the same tag across all
   excerpts lies within 2 ms of a marked click there. Apply the veto to both views.
   Require the two median pulse spacings to agree within 0.1 ms
   ([T-3074](../../tools/coda-pairs.md)). Take the median of
   `IPI1…n` in [1,8] ms, at least three valid values per view.
   Use 1e−10 tolerance on inclusive time and pulse thresholds.
   Two similar pulse patterns help link a sound, not assign its maker.
4. Predict at B's **last local mark + 1 s**, independently of any
   clock fit. Sample zero is time zero. Use `ceil(10t)` as the first
   sample at or after t. Use the same rule at all cutoffs. The delay
   is a buffer, not a bound. Direct paths, masking, clipping, auditory
   reception, exact action onset and filter latency are unknown. This
   tests an anonymous paired recording even if attribution fails.
5. For S06 use `sw14_` for 119 and `sw15_` otherwise, suffix and
   `prh10.mat`. Verify `fs=10`. Require nominal coverage from 34 s
   before first through 10 s after last on both tags. Keep inside
   [wear times](../../tools/s06.py) [0,end) in seconds, ends a/b
   (a/c for 078) of 33440/31580, 35570/36143, 36851/32480,
   31520/29540. Exclude windows touching the 091a skip at 6432 s
   (both local series skip it) or reaching 16346 s on 078c. Exclude
   those touching pressure faults plus a second on either side,
   conservatively [0,2.2] on all, also [1020.2,1022.3] and
   [2818.8,2820.8] on 119b, [3998.1,4000.1] on 078a.
   No bridging or angles. Assume attachment only within these bounds.
6. In increasing order of exact issue time then B line, keep the first
   per B tag and the next at least 8 s after the last kept, repeatedly.
   Do this before looking at sensor values. No replacement. Count any
   missing or nonfinite inputs and follow-up separately by date and cue
   (below −0.4 versus the rest for accounting only). No inference of
   silence from the lists.

## Prediction and score

* Cue C on A = mean absolute difference of successive gaps divided
  by mean absolute difference over all unordered pairs of gaps, minus
  one. The denominator is the expectation for shuffled order. Larger
  means more abrupt transitions, even below zero.
* Outcome H is normalized spectral entropy of the next 80 raw
  three-axis acceleration (`A`) samples on B. In each axis subtract
  its window mean and multiply by the periodic Hann window
  `(1−cos(2πj/80))/2` at j=0…79. For Fourier bins 1…16
  (0.125…2 Hz, no padding) sum squared magnitudes over axes. Divide
  by total band power, then take `−sum(p log p)/log(16)`, ignoring
  zero shares. No power means missing. This is invariant to fixed
  rotations and reflections, including either reading of 119b's
  [mirror](../../discoveries/compass-repair.md). It can reflect tag
  wobble or noise. It is not a stroke count.
* For B use its two preceding disjoint 80-sample windows ending
  exclusively at issue. For A end them 1 s **before its first mark**.
  Per window use H, natural log of mean squared norm after subtracting
  axis means (before taper), and mean depth `p`. Add on each tag
  `log(1+count)` of all listed starts and separately of Focal 1
  starts in [first−60 s, first). No REC reset. Also use absolute
  difference in latest mean depths. For the proposed common state
  alternative include A's click count, mean gap, population SD divided
  by mean gap, mean pairwise absolute difference divided by mean gap,
  first and last gaps divided by mean gap separately, and
  `|g1−g2|/(g1+g2)` as in T-653.
* Compare this joint baseline to the same model plus C. Also show
  persistence of latest B H and a B-only fit using B's eight features.
  Hold out each of 119, 090, 091 in turn, training on the other two.
  Give each training date equal total weight and its rows equal shares,
  weights summing to one. Use training weighted means and population
  SDs, zero columns with SD ≤1e−10, clip standardized predictors at
  ±3 in both sets. Minimize weighted mean squared error plus 0.25
  times the sum of squared slopes, with free intercept. This fixed
  ridge penalty limits unstable fits to few dates. If the C slope
  is nonpositive, predict the joint baseline (also show unrestricted
  fit and signs). Clip predicted H to [0,1]. Score the same complete
  windows in both arms. Primary gain is one minus the ratio of
  **equal-date mean squared errors**, cue over joint. Report by date,
  wins/ties/losses (squared loss tolerance 1e−12), individual
  errors and biggest miss. Score 078 separately from all three dates.
  No tuning.

## Ways this could fail

Refit each control with the same folds and scoring unless specified.
Keep the chosen rows unless explicitly restricted. Do not thin again.
Omit 078 from every control. Unknown coverage or a failed control
cannot support the candidate.

* Compare 999 rearrangements of A's gaps within each call, changing
  only C, keeping all real baseline inputs fixed. Use NumPy
  `default_rng(27032026)`, one permutation per row in ascending
  B-line order within each draw, excluding 078. Also rotate C one place forward
  (each row gets the next, wrapping) in time order within directed tag
  pair and joint S19A Bout labels, leaving singletons fixed. Count
  changes. These are decoys, not exchangeability or significance claims.
* Run a backward diagnostic. Predict H in [first−9, first−1) on B.
  End both tags' sensor histories 9 s before their own first mark and
  their 60 s start counts there too. Keep the future acoustic inputs
  deliberately. Also shift B's issue and histories ±0.5 s, and
  substitute C measured on B. Report changes of win/loss. Check
  prefix invariance with future marks removed and an extra start
  exactly at each cutoff, and with sensor samples at and after
  cutoff replaced, conditioning on the fixed archival links.
* Check stricter credit on retained rows. On each tag take the median
  of all earlier Focal 1 coda pulse medians with at least three such
  rows ending strictly before first−1 s. Require both present and
  **both** current medians strictly closer to A's reference than B's.
  Report inconclusive roles separately. Check also excluding any
  other local mark between first and last inclusive on either view.
  Credits may track level and reference pulses reuse credits
  ([T-1940](../../theories/current/cross-view-callers.md),
  [T-747](../../theories/current/pair-voice.md)). Neither screen
  verifies identity. Drop each date in turn, refitting on one and
  scoring the other both ways. Also split 119+091 versus 090 both
  ways to separate recurring wearer names and units.
* Require at least 5 complete primary rows on each main date,
  finite fits and positive baseline error. Otherwise inconclusive.
  Retire this directional model if primary gain ≤0 (including
  complete fallback) or fewer than two held-out dates improve.
  To retain even as a candidate require ≥5% gain, improvement on
  every main date, lower pooled equal-date loss than B-only and
  persistence, greater gain than the backward and local decoys
  and at least 950 shuffled gains strictly beaten. Require positive
  gain under both clock shifts, the B reading, each restriction
  (at least two rows per main date), every omission and the
  separated-unit split. Other outcomes stay inconclusive. Failed
  attribution always limits interpretation to tag records.

## What could this study detect?

A 5% reduction in squared loss is about 2.5% in typical RMS error,
a practical floor for adding a predictor. This exploratory comparison
can reject a proposed forecast on the available dates. It cannot
exclude a listener effect of any magnitude in the population. Even
three independent fair date signs could all improve with probability
1/8, or 1/4 without the largest date. Shared animals and overlapping
training make those optimistic illustrations, not p-values. Use the
date range and full omission range for sensitivity. No untouched
batch, power claim, progress check or inference from a null response.

Replay from root with `python -I experiments/gap-order-motion/score.py D`
where D holds the pinned paths above. Require a second calculation
from source rows and sensor samples, including errors and exclusions.
A decisive extension needs new paired dates with independently assigned
emitters, synchronized audio at B and validated movement measurements.
