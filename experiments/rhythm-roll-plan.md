# Does an incoming change of rhythm predict a larger roll?

20 December 2026 · @BlckLvls with OpenAI Codex · plan before scoring

A different arrangement of clicks from a nearby voice might accompany
a change of posture in the listener. At the **fourth** click from a
non-wearer A, predict a larger five-second change of the tag wearer's
roll angle when A has redistributed more of its opening time between
gaps since its preceding call. Stretching every gap equally gives zero
change. An animal can roll about its long axis while still facing the
same direction. A strong rival explanation is that the wearer is
already banking and both sources are in an active bout.

[W03](../discoveries/paired-starts.md) motivates testing a change in form.
[F02](../theories/failed/descent-command.md) motivates checking motion
before the cue. Related PRs [#13](https://github.com/DenisSergeevitch/whales2human/pull/13)
and [#18](https://github.com/DenisSergeevitch/whales2human/pull/18) test
five-click speed against turning and acceleration. [#3](https://github.com/DenisSergeevitch/whales2human/pull/3)
predicts another sound. We reuse dates. This endpoint and cue are new here.

## Split and prior access

Use [S01 dialogues](../SOURCES.md#s01-dominica-dialogues) and
[S06 v2](../SOURCES.md#s06-depth-and-posture), [launch hashes](inputs.sha256).
Take one tag per date. Develop on sw106a, 114b, 119a and 061b, holding
each whole date out once. Reserve sw078a, 085a and 090a for one frozen
transfer fit on all four earlier dates. Skip the six spent S01 dates.
This is **exploratory**. We know earlier PRs, other outcomes including
depth, pitch and acoustic responses on these recordings, file schemas,
role inventories and rough acoustic counts for adjacent non-wearer
openings, including the number changing by at least 0.10. We have not
examined roll outcomes for this question. No new field replication.

## Selection and time

- Use S01 Whale 1 as wearer B. For each marked A onset take its immediately
  preceding onset with the same non-1 role in the same REC, within 16 s.
  Order by start then file row (header 1). Require both first four
  arrivals, each gap 15–500 ms, previous fourth strictly before the new
  start. Reconstruct in integer microseconds, rounding onset and each
  gap separately. Screen both openings for another row's mark within
  2 ms of any of the four clicks on that tag using arrivals through
  decision only. Reject either opening with any wearer mark from 100 ms
  before its start through click four, or a possible copy of a wearer
  opening starting within one second (three gaps each within 2 ms,
  four marks already available). Roles are local annotations. B is
  measured directly on its own tag. No focal call is used as a target.
- For each opening divide the three intervals by their sum. Use half
  the sum of absolute differences between the two proportion vectors
  as the only added predictor. Order decisions by fourth arrival then
  row. Per tag take the first eligible decision then skip deadlines
  less than 6 s from the last accepted one. No replacement after a
  missing outcome.
- At 10 Hz let i be floor(10 × decision seconds), j the same for A onset
  minus 1 s. Angles assumed in radians. Use trailing five-sample circular
  means for roll and heading, arithmetic means for depth and pitch.
  Absolute angle differences are shortest arcs in degrees. Target the
  roll difference between windows ending i+5 and i+55 (both windows
  entirely future). Require continuous finite sensor data from j−104
  through i+55, stop 30 s before the W02 release flags, count prior and
  future failures separately. Reject absolute mean pitch over 60° at i
  where roll is difficult to interpret. Treat processed signals as
  recorded proxies, with alignment and filtering uncertainty.

## Forecast and decision

Use ridge least squares, intercept unpenalized, penalty 10 on slopes,
training means and population SDs only (constant columns get zero
slope), clip forecasts to 0–180°. Baseline features are depth, pitch,
sine and cosine of roll at i, depth change, absolute heading and roll
changes from i−50 to i, absolute roll changes from j−100 to j−50 and
j−50 to j, onset spacing of A's two calls, both opening spans and
counts of wearer and other starts on that tag in [onset−16 s, onset).
The second model adds rhythm change. Report each absolute error.

Primary gain is baseline minus augmented mean absolute error in degrees,
weighting dates equally. Require at least 40 rows on three dates per
stage with at least five changes ≥0.10 overall per stage for a decision.
Sparse results are inconclusive. Seek ≥0.25° saving in each stage,
positive cue slopes, positive gain after deleting each date, and an
upper tail ≤0.05 under rotations. Otherwise retire this forecast where
support suffices. These are screening thresholds, not biological limits.

Rotate changes cyclically within REC and role in time order 999 times
(seed 20261220). Refit on development. On transfer rotate only evaluation
cues with training fixed. Include identity in the tail. Report varying
blocks and their size. Refit deleting each development date and omit
each transfer date with the fit fixed. Check movement already underway
by comparing preceding five-second roll at j with the later outcome
for changes above and below 0.10 (use ≥ for the upper group).
Test the same forecast on previously stable wearers (≤5° in that prior
interval) separately. Document any additional challenge before running
it. Keep misses, unfavorable results and source ambiguities.

Run from the root with external files under D. The replay will emit
counts, source locators, predictions, both errors, controls and exclusions.

```sh
python3 -I experiments/rhythm_roll.py "$D" --details
python3 -I experiments/rhythm_roll.py "$D" --transfer --details
```

Independently reconstruct the primary selections and scores. Freeze all
choices before reading the reserved outcomes.

## Implementation record

A parallel implementation followed the committed plan using integer
ticks and an augmented least-squares solver. Its initial development
tally arrived during implementation of the replay, before any reserved
sensor access. It found 177 cases and date MAE 20.477159° → 20.684352°.
Keep the planned rule, including equal weight for a date with one case.
Apply spacing after checking past coverage and pitch, before future
coverage. Check all available marks on the selected tag for competition
regardless of REC. Use a fresh generator with the stated seed per stage.
The [concurrent roll study](https://github.com/DenisSergeevitch/whales2human/pull/31)
tests slow openings against a binary threshold. Our predictor compares
two calls after normalizing away uniform changes in speed.

## Development challenge before transfer

The [primary replay](https://github.com/BlckLvls/whales2human/commit/f7f2aa67fbe7c2ee8a162bfa351514cc491a3cc3)
matched the independent development estimate. Only three dates contributed
(1, 14, 162). Gains after date deletion ranged from −0.318917° to
+0.377656°. The rotation tail was 0.911. The stable subset had only two
dates and lost 4.143142°. Keep the original thresholds and both results.

Two weaknesses merit separate checks. First, role assignments may blend
overlapping sources. On already selected rows, exclude a pair if any
other row on the tag has a mark during either four-click opening, or if
a different non-wearer role has a mark between the first start and the
decision. Also reject a possible copy of either opening from any other
row, including the paired row (within 1 s and three gaps within 2 ms,
only visible clicks). Refit on this isolated subset. This cannot identify
a source or detect every reflection.

Second, movement could start in the second before the cue or while the
opening is playing. Separately require ≤5° displacement from j to i as
well as ≤5° in the preceding five seconds. Refit. Keep these checks
secondary, reporting sparse results even if their signs reverse.
Also report pooled errors as a description of date imbalance. Validate
the radians convention directly against atan2(Aw column 2, column 3)
on scored windows. This checks file interpretation, not sensor accuracy.

## Transfer lock

The independent development reconstruction agreed on all 177 row pairs
and on both predictions to 1e−8 degrees. Pooled MAE favored the cue
13.287799° → 13.261967° while equal dates did not. The isolated refit
gave 15.481253° → 15.549807° on 117 rows. Requiring stability through
decision left 56 rows over two dates, 10.076671° → 12.243756°.
The two stability checks lack date support. Keep the original negative
decision. Apply the same primary fit and three separate checks to the
three reserved dates once. Use all 177 development cases for the primary
training set. No changes to eligibility, weights or forecasts.

The first transfer command stopped in the CSV reader before any sensor
loads or scores. S01 row 1671 contains two positive 0.1 µs intervals,
which round to zero. Validate positivity before rounding. Keep the
tied marks as competitors. Its third interval fails the existing 15 ms
opening rule. No replacement or change of precision.

## Transfer result and attribution audit

The locked rule yielded 91 cases and 7 large changes. MAE went from
9.330212° to 9.275084°. The gain of 0.055127° missed 0.25° and the
rotation tail was 0.535. The isolated refit gained −0.000155°.
All seven dates are now used for this question. No new predictions.

[PR #21](https://github.com/DenisSergeevitch/whales2human/pull/21)
challenges interpreting a local role as the wearer. After scoring,
check both S01 openings in every primary pair against the explicit
Focal flag in the [Assayag et al. release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93).
Require a unique match by tag, start rounded to 0.1 ms and first three
gaps within 2 µs each. Report misses and disagreements without changing
the score. These tables share recordings and may share labels.

The flag audit left seven development and two transfer openings
unresolved, including the sole 16 April forecast. Retain them in the
locked numbers and flag them in the [result](../theories/failed/rhythm-roll.md).
The independent solver recovered all 91 test predictions and the
rotation comparison. Retire the rule. Better source evidence and new
encounters are needed before a new test.
