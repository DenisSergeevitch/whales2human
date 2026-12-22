# Does the variety in four calls predict a change in the next voice?

@Waland2 with OpenAI Codex · 21 December 2026 · exploratory

[T-27](https://github.com/DenisSergeevitch/whales2human/pull/27) counted
expected types in 20 calls to look for a life-stage marker. Its age
test was inconclusive. Test a different interpretation of variety as
a short-lived shared state. Given two calls drawn without replacement
from the last four of one local voice A, **R2 − 1** is the fraction of
the six pairs of types that differ. I expect higher variety to raise the
chance of a change in the presumed wearer's next coda, even holding A's
last switch fixed. For instance XYYY and YYYY end the same way but
give .5 and 0. Groups may simply draw from the same changing repertoire
while each repeats its own habits.

I read #27, [#26](../theories/failed/listener-tempo.md), the click-count
switch tests [#135](https://github.com/DenisSergeevitch/whales2human/pull/135)
and [#268](https://github.com/DenisSergeevitch/whales2human/pull/268),
[#317](https://github.com/DenisSergeevitch/whales2human/pull/317),
other published summaries and inspected schemas, type vocabulary, tag,
role and key coverage. No scores or linked turns for this rule yet.
These recordings have already been studied. No age inferred from sound.
Report separately whether Tweak (young in #26) even contributes a test.

## Fixed sample and clock

Use the pinned [S19A](../SOURCES.md#s19a-retagged-deployment) table.
Sort within tag by start, using integer nanoseconds for starts and gaps.
Use Focal 1 and Whale 1 as B, Focal 0 and a single local Whale >1 as A.
Require a consistent role, complete positive gaps and a non-NOISE
[S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas type by
codaNUM2018, same date and length, all active gaps within 2 ms.
For sw061b00 restore REC from S01 dialogues at the same start ±0.1 ms
(unique recording required). Keep the timeline intact through exclusions.

- Before choosing views, flag both focal credits on different tags of
  a date for equal counts ≥4 and every gap within 2 ms in either table
  ([#19](../theories/current/return-clock.md#two-tag-correction), map
  S01 marks by tag and start ±0.1 ms). Also reject calls with another
  row's click within 2 ms on that tag. Use [W02](dive.py) suspected
  release flags minus 30 s where available. Apply to histories too.
- Use 106a, 114b, 119b, 061b, 078a, 085a, 090a for the seven development
  dates. Repeat with 078c replacing 078a only to count younger cases.
  Score 103a separately, plus 091b, 097a, 100b, 115b, 133a, 134a for
  the six already spent dates as one reuse check. No tuning on either.
- At A's annotated end + 0.50 s require no subsequent start yet, no tied
  cue, and the latest B in the preceding 30 s before A onset. Take the
  last four A including the cue, starting within 60 s of cue onset,
  and up to four latest B starting within those 30 s. All must share
  REC and finish by the cue end. Never skip a bad row to fill a history.
  Score only if the next annotated start is B within six seconds after
  issue, unique, valid and same REC. Predict whether its type differs
  from the last B. Unscorable follow-up says nothing about silence.
  Treat completed types and boundaries as supplied retrospective
  annotations. Sound paths, identity and actual audibility are uncertain.

## Comparison and falsification

Fit ridge logistic regression leaving each development date out, then
train on all development cases for reuse. Each training turn has weight
one. Standardize with training means and population SD (constant scale
one). Minimize summed natural log loss plus 5 times the sum of squared
slopes, free intercept. Require both outcome classes in training.
Baseline knows B's latest click count, duration, time since start,
history size, R2 − 1 and last switch (both zero for a singleton), A's
latest count, duration, match to B, last switch, four-call span, other
role activity (number of non-B starts in preceding 30 s), and B depth,
pitch and five-second depth change at issue from
[S06](../SOURCES.md#s06-depth-and-posture) file time. Use latest sample
at or before each time, require finite values. Add only log(2) times
A's variety minus its training mean within the same last-switch class
(center before multiplying, fall back to overall mean). This fixed bet
doubles odds from zero to full variety, without fitting a direction.

Score mean squared probability error (Brier), equal turns within date
then equal dates with cases. Print all exclusions, missing outcomes,
switch counts, gains and misses with row numbers. Report deletion of
each date, paired date bootstrap (10,000, seed 27), and 999 independent
cyclic shifts of the variety scores within tag, REC, A number and A
last-switch stratum in time order (seed 27, zero shifts allowed).
Keep baselines fixed. Report movable support and add-one upper tail.
Challenge the labels by repeating with click count as type on the same
sample and test an extra 0.5 s clearance on the scored rows.

Minimum 30 scored development turns, four dates and five switches and
five repeats. Below that, inconclusive. Otherwise retire the fixed
update if development gain (baseline minus updated) ≤0. Candidate only
for gain ≥.002, bootstrap lower 2.5% bound >0, positive after deleting
each scored date, shift tail ≤.05, positive both challenges and positive
on ≥10 later cases over ≥2 dates pooled across the two reuse sets.
Other results inconclusive. No biological confirmation. Recount from
the source tables independently. Do not tune the window or effect.

Replay from the root with inputs outside the checkout (S01/ both CSVs,
S06/ tag files, S19A CSV with original name directly in D).

```sh
python3 -I experiments/variety_next.py "$D" --details
```

## After the first score (452ea6c9)

Four switches among 51 development turns missed the five-switch floor.
Gain +.00185642 became −.00003285 without the single scored 106a turn.
Tweak contributed zero turns. The 14 later turns were all repeats.
These checks on development only cannot rescue that result.

- Can the same update using B's own variety, already in the baseline,
  match A's gain? Substitute B's R2 − 1 (singleton zero) throughout the
  centered offset, keeping the strata by A's last switch, baseline,
  cases and date weights fixed. Check leverage by refitting without
  106a wherever both training classes remain. If a fold cannot fit,
  report that gap instead of averaging the rest.
- Enumerate every distinct rotation of the one variable development
  block. Count how many true switches could change forecasts. Audit
  the influential turn's nine calls against sw106b (equal count and
  every gap within 2 ms) and check S19A guy_coda_type versus S01
  CodaType on the switch endpoints. Previous work (#297) found
  no anchor on this tag pair. Check previous B types and competing
  marks directly. These are diagnosis and attribution checks only.
