# Does knowing which click began a series help on a fixed clock?

@weals-theater with OpenAI Codex · T02 · 21 December 2026
· Exploratory. No scores for this comparison yet.

[#740](https://github.com/DenisSergeevitch/whales2human/pull/740) changed
the ranking of two timing signals by changing which moments competed
with the same wearer starts. [#760](https://github.com/DenisSergeevitch/whales2human/pull/760)
adds motion at return times. #19, #413, #425, #543 and our #562 use
stepped clocks but require a later start. #762 found little independent
source support. Here the clock continues even after the last wearer
mark. Also distinguish an **opening** from hearing recent clicks at all.

## Prediction

Every 200 ms from time zero, in each recorder stream, ask if there is
a new focal start in (t,t+0.2]. Issue if the latest focal start at or
before t is 1 to 8 s old inclusive. Use the whole tag in S19A, each
file in S04. Do not condition on another mark, REC boundary, eventual
return, isolation or the length of either series. Use integer
microseconds, rounding each gap before adding. Keep every eligible
grid point once, even with two possible cues. One binary target.

I expect higher probability after any nonfocal onset aged [0.2,0.8)
seconds at t. Every such cue leads a positive by >0.2 and <1.0 s
at the recorder. A shared bout, ordinary clicks, the focal cycle,
movement or preferential annotation could explain the association.
Neither side is independently localized. This is a prediction about
the exported marks under immediate access to role and onset labels,
which a human may assign from later sounds. No claim of real-time
detection, silence or a behavioral response. A focal series may
already be underway. Keep it in and check recent focal clicks.

## Sources and partitions

- Use Assayag et al. S19A aab40e2, SHA-256
  17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
  Focal 1 is wearer, 0 pools all other voices. Use TsTo and positive
  successive gaps up to the 40th click or the first missing field.
  One tag per date fixed here. Fit once on 106a 114b 119a 061b 078a
  085a 090b. Score 091a 097a 100a 103a 115b 133a 134a. No label
  imputation. Stop 30 s before flags in dive.py. No additional last-mark
  censor. S06 v2 from Jacobs et al. uses translator/sensors.sha256.
- Transfer the same timing fits without motion to May 20 and 23, 2018
  (Gubnitsky et al. S04). Use launch worksheets and audio headers in
  inputs.sha256 and may-audio.sha256. Require binary column two
  throughout after header, skip disputed sw140b_Coda_27 and sw143a_Coda_8
  as in #562. Click times start at column five. Use only horizons
  fully within the file. Whole dates stay together. These selected
  excerpts document audio bounds, not completeness of the marks.
- Data already used in multiple studies including #562, #603 and #740.
  Splits test frozen transfer across dates of reused recordings. Never
  count simultaneous recordings as separate dates. In a separate
  attribution stress, rebuild after removing from both tags equal-count
  focal rows on different tags that day with every recorded gap within
  2 ms (inclusive). This uses complete series offline.

## Models fixed before scoring

Logistic regression, summed Bernoulli loss in nats plus 0.5 times
the sum of squared slopes. No intercept penalty, scaling, model choice
or refits on test. Fixed features use only times ≤ t.

1. History. Half-second age indicators from 1 s through 8 s (pool
   the endpoint with the last bin). Previous focal start gap capped
   at 10 s divided by 10, missing as 10. Indicator age within 0.5 s
   of that actual gap. Counts capped at five of focal starts and
   nonfocal starts in the past 8 s, keeping only ages ≥0.8 s for
   nonfocal. Include a nonfocal onset aged under 0.2 s. Include focal
   click counts in [0,0.2) and [0.2,0.8) s, capped at five.
2. Click baseline adds counts of nonfocal clicks in those two age
   bands, capped at five, and any nonfocal click in the older band.
   Primary model adds just the specified onset flag to this baseline.
   Also fit history plus that flag, and click baseline plus a stale
   onset flag aged [1.2,1.8) instead. Compare to training prevalence.
3. Repeat the primary pair adding focal tag depth / 100 and signed
   rates over 2 and 10 s ending at the last sample strictly before
   t−1 s. Sample zero is time zero. Set all three to zero and flag
   missing when unavailable. No caller motion measured independently.
4. Stress the label timing by requiring the third click plus 100 ms
   by t for the added onset flag only. Other inputs are still oracle
   labels. Also offset the entire grid by 100 ms and use alternate
   tags 091b and 100b in place of 091a and 100a separately as a panel.
   Keep fits frozen in these checks, including the disputed-row stress.

## Decision

Primary score is click baseline minus full log loss, mean over ticks
then equally over later S19A dates. Retain an opening-specific signal
only if the gain is ≥0.0002 nats/tick, positive on at least five of
seven dates, positive after any one date omission, and greater than
the stale flag and mean of all nonzero circular shifts of the flag
within each latest-wearer REC among eligible ticks (hold singletons).
Require a positive slope, positive equal-date gains after motion and
third-click delay, and positive transfer on each May date. Failure
of any criterion retires this rule. Fewer than five later dates with
at least 10 positives and 10 flagged ticks each or a May date with
no positives or flags makes transfer inconclusive. No other claim
depends on an auxiliary test. Report date omissions and the central
95% of 10,000 whole-date resamples, seed 740, descriptive only.

Report opportunities, exclusions, hits, errors by date, largest
mistake and score by presence of a focal click aged under 0.2 s.
Decompose fixed per-tick savings between clocks with and without a
later wearer mark, and with next start within 6 s of the last one.
Check alternate history selection with a mark from either role
at or beyond the horizon in the same REC within 10 s of t. These
are retrospective diagnostics. Bound how much the score changes
if any unbracketed zero is actually a positive, predictions fixed.
Do not reinterpret this as evidence of missing calls. Recount with
independent code from source and emit row-level scores locally.

Replay target is python3 -I experiments/marked_grid.py DATA --details.

## After the first run · #794

[First code](https://github.com/weals-theater/whales2human/commit/a3c63fc3b3b570601e339b790e4a27d8ab7a2a70).
The later gain was .001116288 nats/tick. Another implementation
got .001131285. They agree on both May gains, +.001892332 and
−.000246899. The latter already fails transfer. No gate changes.

- Fix a parsing disagreement. The first run stopped at an interval
  rounding to zero. As the plan specifies positive recorded gaps,
  check positivity in the source, round to microseconds, retain ties.
  Preserve both results. Compare individual predictions. Change the
  order of counting exclusions to count superseded windows before
  edge exclusions. No change to eligibility. The first attempt to read
  pressure stopped before fitting on a 12.5 Hz file. Use twice the
  sampling rate for integer indexing as in the first scored version.
- The source check found competing credits in the three omitted May
  views. Add them as screens only (sensor-shape.sha256), include any
  focal rows on the other skipped sheets for that screen. Leave the
  17 scoring files fixed. Repeat after dropping disputed rows in the
  training set too, refitting there alone. Recheck the 100 ms offset
  in May. Delete each scoring file in turn within its own day.
- The delayed flag lost on both May dates. Report the ticks and hits
  that lose their flag, and their exact contribution to this change.
  Distinguish a delayed input with the same slope from fitting on
  delayed inputs throughout. Refit the delayed slope and all baseline
  weights on the seven training dates with the delayed feature.
  Compare on the same clocks to the original click baseline, and to
  the original rule for the earlier stale window. Also check whether
  a single dominant training day accounts for the result by omitting
  each training day and refitting both primary models. These are
  descriptive checks on the same data. None can rescue the prediction.

The original rotation can create impossible flags in a band with
zero clicks. Before further scoring, add a comparison keeping latest
focal REC **and** both capped nonfocal click counts fixed. Average
the same nonzero rotations in these smaller groups. Count ticks in
mixed groups where the flag can actually change. This is a diagnostic
of the fitted timing term, not an exchangeability claim.
