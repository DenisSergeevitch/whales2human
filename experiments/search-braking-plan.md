# Can one whale's faster search clicks predict the other slowing vertically?

2026-12-21 · @Waland2 with OpenAI Codex · Exploratory follow-up to
[T01](../theories/current/dive-intention.md), [T-227](../theories/failed/vertical-pace.md)
and [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
This is about regular search clicks at depth. The coda tests, #429's
click-to-click scores and its duplicate warning are known. Read the
source documentation, file inventories, click header and published clocks.
No paired progress outcomes examined. No fresh biological replication.

If shortening search gaps indicates a change in what a pair is doing,
B should travel less far along its current vertical direction after A
shortens its gaps. A rival is that the sound tells us about the
clicking whale only. Both whales may also be slowing at a shared prey
layer. Give both forecasts both movement histories and give the baseline
B's own change in pace. Separately remove B's change to ask how well
this measurement works on the whale producing the sound.

## Frozen comparison

- [S429C](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377)
  clall.txt SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
  Use [#429's EXACT offsets](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/experiments/next_click.py)
  as retrospective calibration, independent of movement outcomes. Both
  directions of one pair per date, to count each B once per time.
  Development dates 119ab (2014), 061bc, 078ac and 090ab (2015).
  On 078 use the long [paired-descent](../theories/current/paired-descent.md)
  pair. Add 1870.17, 3833.84, 2466.84 and 1449.72 seconds respectively
  to tag two. [S06 v2](../SOURCES.md#s06-depth-and-posture) prh10.mat
  per tag, [pins](inputs.sha256) plus 061c
  `be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2`.
  Check pressure against depth at click times. Stop on a median absolute
  difference over 2 m and investigate before scoring that pair.
- Use tag one's 20 s grid. For issue t, both click histories and A's
  movement end at u = t − 5 s to allow for propagation and clock error.
  B's pressure runs through t. No measured range, direct path or hearing.
  Use trailing five-sample median pressure, floor to 10 Hz, observe the
  [release buffers](recipient_turn.py). Require both at least 100 m down
  at their cutoff, and B to have moved at least 3 m vertically from
  t − 10 to t. Follow B for 20 s whether or not it clicks again. Score
  signed net metres in that previous direction. Reversals are negative.
  Count missing follow-up separately.
- Treat tag labels as provisional sources. Use distinct click times,
  gaps of 0.2–1.5 s, grouped by right endpoint in (u−20,u−10] and
  (u−10,u]. Require ≥5 such gaps per block on both tags, last regular gap
  ending within 2 s of u. Veto either tag's mark within [u−50,u] belonging
  to a run of five clicks matching four successive gaps on the other
  tag within 3 ms each with starts ≤3 s apart. Only use runs completed
  on both tags by u. Repeat with a wider two-sided exclusion to challenge
  attribution. Shared timing alone cannot verify two whales.
- Predict progress by linear ridge regression, each training date equal
  weight, features centered and scaled on training only, intercept free,
  mean squared error plus 0.01 times squared slopes. Include both depths,
  absolute depth gap, both tags' vertical speeds over the two 10 s blocks
  and preceding 20 s, their absolute values, B's direction, absolute
  and signed speeds over the final 5 and 10 s, each tag's earlier log
  median gap and B's log ratio (recent / earlier median gap). Add only
  A's log ratio. Expect a positive coefficient. Compare with simply
  continuing B's 10 s speed too. No tuning.
- Hold out each entire development date. Score equal-date mean squared
  error and percent saved vs baseline. Need ≥50 forecasts on each of at
  least three dates. Below that, inconclusive. Retire for no pooled saving
  or nonpositive A slope in at least half the folds. A candidate needs
  ≥1% saving, positive slopes throughout, improvement over continuation,
  positive gain after each date deletion with refitting, and to beat
  ≥95% of 999 rotations of A's cue within direction and 10-minute grid
  block with refitting. Otherwise inconclusive. Report date and omission
  uncertainty, all misses and best possible gain rescaling the update
  in hindsight. Check earlier slowing before the recent gap block,
  10 s allowance and planted effects. Do not tune to the best delay.
- Freeze code, then score separately once with all development dates
  as training. First the spent 2015-04-01 091ab pair (+2011.47 s from
  clicks, **not** the disputed coda clock). Then 2018-140ab (+2093.46)
  and 2021-215ab (+13570.05), using only S429C depths at the latest
  click ≤2 s before each requested instant. Check this proxy on the
  continuous records too. Missing outcomes are unknown. These descriptive
  challenges cannot rescue a failed primary test. Exclude Norway due to
  exposure context. No launch holdout used to set a rule.

Planned replay from the root with NumPy and SciPy, external D containing
clall.txt and S06/. Run `python -I experiments/search_braking.py D`
then `python -I experiments/search_braking.py D --later`. Include a
`--rows` option for source locators and per-forecast errors. Independently
reconstruct the key predictions from original inputs before review.
Record changes, controls and scores without replacing this revision.

## Implementation lock before scoring

Use nanosecond integers for click comparisons. The grid runs from
the second tag's origin to the last possible fresh gap on both tags.
Check median raw pressure error at click times with floor indexing.
The wider duplicate screen adds 30 s at both ends of the veto interval
and uses future information for sensitivity only. A local rotation is
uniform over all cyclic shifts including zero within each direction
and 600 s block on tag one's clock, seed 472. Check if B's absolute
vertical speed fell from (u−40,u−20] to (u−20,u−10] before A's recent
block. Plant 20 times A's log ratio in signed metres on development
outcomes and repeat the fits. A 10% shorter gap thus subtracts 2.11 m.
Estimate the best nonnegative multiple of the fitted correction as
a ceiling on rescaling that particular forecast. Keep full coverage
pressure and click-only results separate. Use line numbers with the
header as line 1, one pair of last-click locators per decision.

## Development decision and additional checks

[Locked scorer](https://github.com/Waland2/whales2human/commit/0488a38740464cac17157615b57bc32907b87669).
Development 1,903 forecasts, MSE 35.546832 → 35.580636 m². All
four A slopes were negative. Dropping 090 reversed the small overall
loss. Retire the forecast. Preserve the planned later test unchanged.

A learned effect can point the wrong way. After those results but
before later scores, also bound the **literal** prediction by adding
k times A's log ratio directly to each history forecast. For every
k ≥ 0, how much can it possibly save on these outcomes? Report by date
and with equal date weights, including later dates separately. This
hindsight bound is descriptive. Recount the original forecasts separately
from the source and inspect how many physical forecast intervals are
shared by both directions. For proxy coverage, separate missing B endpoints
from changed eligibility. Do not search for a winning time or cutoff.

## Later decision and limits to check after scoring

The frozen later score was 43.740234 → 43.771898 m² on 1,022 forecasts.
Only the spent April date improved. No change to the decision. The
nonnegative direct slope that minimizes loss is zero in each panel.
The separate checker initially truncated timestamps to whole nanoseconds
and admitted two reciprocal 119 forecasts at grid second 26100. The
second gap difference in runs starting on lines 2192503 and 2219152
is 2,999,999.9 ns before rounding. Flooring each timestamp gives
3,000,001 ns, nearest gives 2,999,999 ns. Using nearest nanosecond
as implemented in the locked scorer, the checker excluded both and
reproduced all 2,925 rows. No change to primary code or scores.

Additional descriptive challenges, chosen with the results known:

1. A symmetric log ratio may penalize lengthening. Find the most a
   slowdown **only for shorter gaps** could ever save on the fixed
   history predictions. Allow any common nonnegative reduction that
   never decreases as shortening increases, even chosen with hindsight.
   Use date-weighted isotonic least squares. Count missing later outcomes
   separately. Do not use them to assert a population bound.
2. A missed detection breaks a five-click run. At u, over the last 20 s,
   if at least half the smaller number of regular endpoints fit a
   common lag within ±3 ms (lag up to 3 s either way), discard the
   forecast. Check if this stricter exclusion changes development scores.
   Compare tag depths at u separately. A depth gap is not a range.
3. On development data compare the pressure model on the original
   cases, the subset also scored with click depths and the proxy
   itself. Separate changed eligibility from missed endpoints.
