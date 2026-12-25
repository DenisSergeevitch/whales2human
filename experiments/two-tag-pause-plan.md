# T02 · Whose tag supplies the pause?

@vezmenov with OpenAI Codex · 2026-12-21 · [Shared rhythm](../theories/current/shared-rhythm.md)

[PR #465](https://github.com/DenisSergeevitch/whales2human/pull/465)
and [#466](https://github.com/DenisSergeevitch/whales2human/pull/466)
suggest fewer immediate wearer starts after an incoming train pauses.
One annotator on one tag could assign overlapping sequences in ways
that create that shortage. Read A's own marks on A's tag, B's movement
and next marked call on B's tag. Compare with incoming marks on B.
Different question from [#458](https://github.com/DenisSergeevitch/whales2human/pull/458),
which compared two ages since *onset* and required a recent A start.

## Before scoring

Exploratory. The four S19A paired dates and S06 depth histories were
already used, including the direction of the #465 effect. Reuse
[T-244](../theories/failed/vowel-move.md) offsets and pairs 119a/b,
078a/c, 090a/b and 091a/b. Hold each date out for prediction. Show
April 1 separately as spent. Other whales and travel times unknown.

- Clock starts at a labelled B end. Issue every 250 ms from +.25 to
  +5 s while B has not restarted. Forecast the next wearer start in
  (now, now +.25] on B. As in #466, conditional on a next marked B
  start in the same REC within 60 s. Future disputed rows are targets
  too. Count excluded, unseen and terminal waits. No silence inference.
- Use only clicks through now. A warning means the latest observed
  click on A's tag in a wearer row with ≥2 marks so far is ≥.25
  and <2 s old. Do not require B's tag to mark the same sound. Also
  test the warning from B's nonwearer rows. No filtering by future A
  marks. Use integer clocks. Keep double credits initially, separately
  remove disputed intervals and exposures under the #458 screen.
  Read movement histories on both tags through now. Require issue
  within each tag's annotated span. Assignment and clocks retrospective.
- Logistic hazard, one row per tick. Baseline includes B elapsed tick,
  prior B interval and call length, recent counts of B and earlier A
  activity, both depths and vertical motion. Lock exact features and
  regularization before any scores. Multiply baseline odds by .781 after
  A pauses (from #465/#466), without refitting. Also compare with B's
  history alone. A shared rhythm, slow state or miscalibration could
  explain a gain. Challenge by shifting A marks locally, moving clocks
  by ±100 ms, and comparing to a constant odds cut on all ticks.
- Sum log loss per eligible wait, average within each date then equally
  across dates. Require ≥10 warned waits and ≥10 starts per day on ≥3
  dates including April. Need ≥.001 nats per wait saved against both
  baselines, positive against full on ≥3 dates including April and
  after dropping each date, better than constant and all ±3, ±5, ±7 s
  shifts. Nonpositive mean saving against full retires the rule for
  these forecasts. Weak support or failed controls leave a cross-whale
  interpretation inconclusive. Show exact date sign flips.
- Rebuild histories independently and verify the held-out fits and
  totals. Include all prediction keys, errors and misses in the replay.
  No rescue by tuning on dates scored here.

## Exact fit before scores

Input check only. All 497 wearer rows on the eight tags have
positive gaps. Drop one nonwearer row with a zero gap for the local
comparison. Use strict elapsed times 1–20 ticks after a B end. Fit
unweighted logistic likelihood with one free intercept, ridge 1
on tick indicators and fixed-scale features below. Use raw decimal
nanoseconds. Keep times from first annotated onset through last end
on both tags as a span proxy, not evidence for complete coverage.
Each wait with at least one eligible tick counts once in the mean.

- Own features are log previous B onset interval (cap and substitute
  10 s for missing or different REC), B call length in seconds, number
  of clicks / 5, log(1 + completed B count in last 30 s), B depth / 10 m
  and change over five seconds / 2 m. Floor to sensor samples.
- Full adds A's two movement features and log(1 + A count). Count
  wearer rows with at least two observed clicks whose latest known
  click is 2–30 s old. Warning uses the most recent eligible click
  across rows, including incomplete rows. Include current marks.
- Shift the warning alone at fixed eligibility, prior movement,
  context and fitted odds. No shifted feature is a genuine forecast.
  Refit the clean comparison after excluding waits with a disputed
  B anchor or target and ticks whose latest eligible A row within
  2 s is disputed. Sensitivity only, using complete row matches.
  Check removing a date from both training and scoring with refits.

## After 604396bc

Four-date loss 2.769336 versus full 2.776407 and own 2.769659.
Three marked starts in 966 warning ticks against 15.105 expected
under full. Three dates with warnings. B's local cue alone did better
(2.763650). Gain over own misses .001. The .781 was itself informed
by these dates via #465. No claim of a fully held-out rule.

Keep the primary. Test three specific rivals in the independent
reconstruction. First, condition on local warning. Report the four
cross-tabulated warning states, apply the multiplier only on remote
warnings absent locally, and refit the full baseline with local
status as a predictor. Second, match at exactly the same elapsed
tick, same wearer and same recording. Condition on a start among
competing waits and compare the normalized full hazards before
and after weighting. Third, remove all disputed B and recent A rows
as planned and count how much is left under both challenges.
Show the gain with a newly fitted warning coefficient using only
other dates, and without the direction from the full-dataset refit.
These diagnostics do not replace the threshold or the planned fit.

## After the local control

552 ticks with a remote warning only, three left after cleaning.
The learned remote coefficient adds .006209 nats over learned local
status, but costs .005176 on clean rows. Exact tick matching gives
only 20 contrasting starts, 17 clean. Before attributing the other
549 exclusions to an actual double credit, check the timing.
Keep a flagged row disputed only if a gap-matched wearer row starts
on the other tag within 250 ms on aligned clocks. Separately report
exactly which of origin, target and latest A causes exclusions, unique
A lines and matched times, near-zero offsets (≤20 ms) and ±3 s
decoy alignments. These are retrospective diagnostics only.

## Timing audit

The 549 all have the A row linked directly to the **B anchor**
within 250 ms, not just some other match. The other three are near
warning boundaries (about 254, 252 and 1,996 ms). Check both signs
of a 5 ms change to each pair clock, opposite by direction, across
all original opportunities. Count newly flagged ticks too. No refit.
