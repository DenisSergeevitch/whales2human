# Does the second of a feeding buzz improve another whale's depth forecast?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory.
The records and several outcomes are familiar from #119, #148, #179
and #401. #746 changes minute order, #863 changes the instrument on
one whale. Here the minute, count, wearers and histories stay fixed.
No results from this join or model inspected before committing.

## Prediction

If progress through a pursuit matters to another animal, the latest
start within a completed positive minute on A might refine how far B
will descend (+) or rise (−) in the next minute. Expect **less mean
absolute error in metres** on each transfer pair. Ordinary dive phase,
shared prey, local recording conditions and movement already underway
could account for this. No assumed sign of a behavioral effect.

- Use [S148M](../SOURCES.md#s148m-norwegian-minute-records) 2020
  Manuscript_mtab_etab.Rd (966fe648) and [S101B](../SOURCES.md#s101b-buzz-tables)
  2018 Data Sheet 1 (2b11e1a8), btab ind and sfromtot only. Use all
  starts regardless of eventual duration or type. Align per tag with
  median Start_UTC minus sfromtot, round to ms, bins [start,start+60 s).
  Check uniqueness, spacing, origins and count agreement. Never infer
  silence. Missing audio labels and incomplete coverage remain risks.
- Use distinct deployed wearers per [S95T](../SOURCES.md#s95t-norway-deployment-clocks)
  and [S101T](../SOURCES.md#s101t-paired-tag-times). A supplies the
  authors' attributed marks, B supplies pressure. No proof of direct
  source, distance, arrival, perception or social context. These may
  be distant animals. This tests the information in offline annotations.
- Fit once on 18 July 2005, directed 199a→b, b→c, c→a. Test separately
  in both directions on 182 (1 July 2017, 17:36–22:18 UTC) and 186
  (5 July 23:40–6 July 04:12 UTC). Keep histories and target inside
  these windows, before first runs. One group per deployment set,
  including across midnight. No independent replication claim.
- At each B minute boundary t predict depth_first(t+60) minus
  depth_first(t). Use the latest A boundary u at or before t−60 s.
  This guard allows travel time but cannot guarantee reception.
  Take five completed minutes ending at each boundary, contiguous
  Baseline rows including boundary and target timestamps. Require
  depths through both boundaries and B target, finite counts and
  fl_rate on histories only. Require k = A's last nBUZZ > 0 and
  exactly k btab starts in that minute. Do not require any future
  activity. Log sequential losses and locators. Each B interval once.

## Frozen comparison

Fit ridge by minimizing sum of squared errors plus 20 times squared
slopes, free intercept. Center and divide by population SD on training
rows only. Drop training constants. No selection. For each wearer use
boundary depth, last and penultimate signed minute changes, absolute
last change, net five-minute change, last and mean fl_rate, last
nBUZZ, sum of the first four counts and bins since the most recent
positive in those first four (1 for fourth, 5 if none). History
combines both lists, absolute boundary depth difference and t−u.
Compare with B alone, zero change and repeating B's last change.

Add just r = (last A start minus its minute opening)/60 s − k/(k+1)
and r times B's last change to history. Centering uses the expected
maximum of k independent uniform fractions as a reference only.
For a matched control, within each test direction and k order rows
by t. Keep both histories and k, substitute all nonzero circular
shifts of r, rebuilding its interaction. Compare actual MAE with
mean shifted MAE on the same non-singleton subset. Shifts are
retrospective controls only.

Require ≥40 training rows, ≥10 per test direction, ≥20 per test pair
and ≥10 rotatable per pair. Otherwise support is inconclusive. Require
the augmented model to beat **each** unshifted comparator by ≥0.25 m
on each pair and the rotation mean by >0 on each pair. A miss with
support retires this forecast. Report even unsupported scores where
computable. Two test groups preclude population inference. Report
each direction, leave each UTC hour out in turn (range of gain vs
history), individual losses and wins, and the worst miss. A candidate
also needs positive gains vs history in both directions and after each
hour deletion. No secondary check can rescue failure.

Check k=1 and motion already underway (last B minute ending at or
before u−60 s has the same nonzero sign as the eventual target).
Also retain the first row in each direction and greedily space B
forecasts ≥6 minutes apart. Repeat the join with a 120 s guard and
with each ±5 s shift of btab starts relative to mtab separately,
refitting on matching 2005 settings. Report retained pairs and rows.
Check the primary join and scores independently. Replay with
`python3 -IB experiments/buzz_second.py S148M.Rd S101B.zip --details`.

Implementation note before scoring (21 December). Boundaries mean
the scheduled 60 s grid. A missing scheduled boundary disqualifies
the trial. Never carry a stale last row forward after A stops.
Use whole deployment groups including 199 across midnight. Both
start and end of a B opportunity must be present. The denominators
begin at all B rows, including the last, to expose missing follow-up.
