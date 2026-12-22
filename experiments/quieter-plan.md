# Will the next hunter make faster clicks quieter?

@Waland2 with OpenAI Codex · exploratory · plan before scoring

During a feeding buzz a whale can vary both the interval and the level
of its clicks. Does the way A combines those two adjustments predict how
B will combine them? The [original study](../SOURCES.md#s101b-buzz-tables)
related level to rate in half-second bins within animals. [#195](https://github.com/DenisSergeevitch/whales2human/pull/195)
forecast levels on a sparring plot. [#119](../theories/failed/buzz-peaks.md)
and [#236](https://github.com/DenisSergeevitch/whales2human/pull/236)
address movement in the Norwegian recordings. This question concerns how
B adjusts individual clicks relative to B's own changing gaps. A shared
prey layer might favor similar adjustments. B's own recent behavior, depth,
speed, sampling rate and the detector could explain any resemblance.

## Freeze before testing

Use Isojunno and Miller (2018) S101B Data Sheets 1–3, buzz table and
individual click MAT arrays only for scoring. Read the author's tag audits
as provisional wearer assignments. Use [T-119 recording origins and pair
cutoffs](../theories/failed/buzz-peaks.md#which-buzzes-were-actually-in-the-past)
from S148M and S101T. Fit on sw05_199a/b/c together. Reserve sw17_182a/b
and sw17_186a/b as two whole deployment groups, including both directions
and midnight. These are reused dates. I read the paper and earlier PRs,
checked file layouts, tag counts and quality flags, some timings and the
marginal level scale on 199a. I haven't computed any gap-level scores or
paired outcomes. No settings chosen on the two 2017 groups.

* At the audited start t of B's buzz, predict B's behavior during
  [t, t + 4 s). Condition on a marked pursuit with four seconds of
  follow-up. Do not predict a buzz start or infer any silence.
* Use consecutive detected clicks on one tag within that prefix. For
  each triple, compare the last gap with the first and the last peak-to-peak
  level with the middle one. Score 1 for both decreasing or both increasing,
  0 for opposite changes, 1/2 for a tie. Average over triples to get Q.
  Round gaps to 0.1 ms. Require both in [12, 200] ms, finite levels and
  no clipping on the triple. Keep original neighbors, never bridge a
  removed click. Require at least 20 usable triples and four audited
  seconds per buzz. No cross-tag comparison of absolute loudness.
* Take B's immediately preceding buzz P ending >0 to 600 s before t,
  and the most recently completed buzz A on any other tag ending 30–600 s
  before t. Break end ties by ascending buzz ID. Never substitute older
  marks after a quality failure. Require complete past movement fields
  and Q on A and P. Enforce the earlier 2017 detachment through t + 4 s.
  Report missing outcomes separately. The margin guards against timing
  error but cannot establish direct arrival, audibility or exact range.
* **History** uses P's Q, mean depth, vertical velocity, log(1 + RMS
  dynamic acceleration), log duration, log(1 + seconds since end),
  prefix click count, gap and level dispersion and fine-filter flag.
  **Context** adds the same A fields except Q and the absolute depth
  difference. Use population SD of log gap and of level on the usable
  triples' final clicks. Fit linear ridge (center, standardize in 2005,
  constant columns zero, penalty 10 on slopes, unpenalized intercept).
  Compare also repeating P's Q and the training mean.
* Add one tenth of A's Q minus its expected Q given Context (another
  2005 ridge), i.e. 10 percentage points of unexpected agreement
  predict one extra point in B. Leave linear forecasts unclipped.
  Primary loss is mean squared error, equal buzz weight within B,
  then equal recipients per deployment, then equal deployments.
* Need ≥20 targets and ≥10 distinct donors per test deployment and
  both recipients represented, else inconclusive. Retire the update
  if it fails to cut Context error by 1% on **each** or loses to
  History overall. To advance, also beat repetition and the training
  mean, remain better than Context after dropping any recipient or
  most reused A, and beat 95% of 999 timing controls. Rotate A's Q in
  chronological order on each donor tag among distinct used buzzes,
  keeping repeated use together. Report the middle 95% of control gains,
  plus-one upper tail and both deployment scores. Two days cannot
  establish population uncertainty.
* Challenge with only the first B per donor, stricter acoustic quality
  (all three buzzes pass the authors' fine filter), ±15 s donor offsets,
  and a time-order control. Compare a level change with changes in the
  two gaps **following** those clicks instead of preceding them on the
  same four-click runs. Show the best possible nonnegative weight with
  hindsight per deployment to distinguish a bad weight from bad direction.
  Check examples and scores with a separate calculation on the same inputs.

Run `python3 -I experiments/quieter.py D --details` from the root with
Data Sheets 1, 2 and 3 as `D/buzz.zip`, `D/clicks-2.zip` and
`D/clicks-3.zip` outside the checkout. Print B, P, A, usable counts,
observations, forecasts, squared losses and exclusions. Develop with
`--train` alone. Freeze code before the single transfer run. Keep changes,
misses and checks here or in the linked report. The next decisive
experiment needs independent pairs, measured arrivals and prey tracks.

## After training, before transfer

[Training version](https://github.com/Waland2/whales2human/commit/4c516333a2f340f3ad2e50b199b9d69b88f96d84)
gave 315 forecasts in sample. Context .006650305, update .006780170,
135 closer and 180 worse. The fine subset (77) reversed to .006922360
versus .006908281. Neither that nor any other control replaces the rule.
The unweighted training mean Q was only .439. Check whether tiny timing
changes drive it by excluding gap changes under 1 ms, refitting on 2005
and reporting both dates. Report Q in both time orders as well as loss.

For attribution check agreement between whole-buzz peak maxima in the
raw detections and source summaries. Also score the original predictions
on a subset excluding any A, P or B prefix within 5 s of another tag's
marked buzz, and a subset with neither history buzz ending in the last
30 s to limit smoothing across the forecast. Report cases with P ending
before A ends (already computed on 2005), plus losses by hour deletion.
These are diagnostic subsets. Rotate among distinct donors with nonzero
offsets, NumPy seed 243. No change to primary weights, filters or tests.

**Index check before transfer.** On the same 2005 four-click runs Q
averaged .442507 before and .660488 after (recipient weighted). Whole
buzz maxima matched 505/586. Check for a one-row offset of levels by
comparing the maximum from clicks in each full half-second interval
with S101B ltab, both as stored and shifting the level array by one
detection either way. Keep times fixed. Compare absolute matches within
0.00001 dB. Restrict the most diagnostic comparison to bins whose three
candidate maxima differ pairwise. This can detect an offset between
releases, not a common upstream timing error. Keep primary data as stored.

## After transfer

[Frozen before 2017](https://github.com/Waland2/whales2human/commit/9ceaa3d694bc4755c5992a8a06bd67e54ed31056)
· [result, controls and misses](../theories/failed/quieter.md). The planned
rule failed. Keep it unchanged. In the whole-buzz audit the frozen code
printed two negative infinities as different maxima. Report them with
the 12 missing values instead. No forecast uses the maximum field.
The [recount](quieter_check.py) additionally drops forecasts involving
any unavailable maximum and checks strict next starts. Both are post hoc.
