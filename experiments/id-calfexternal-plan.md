# What happens when S01 names S24G's unassigned calls?

Local exploratory audit by Codex for @alitsvin. Contextstress
(4a65ff993) already found 82 unique four-digit links outside the 15
historical labels, with any daily offer on 31. [#1950](caller-truth-screen.md)
matched the releases. Calfconsensus (416ed47a6) compared rejection
rules. Here measure method-specific errors conditional on recorded
unit and competitor availability. No new recordings or independently
verified callers, listener or real-time decisions. Local search only.

Use all 4,116 verified S24G calls. Link S24G zeros once to S01 by
calendar day (Excel epoch 1899-12-30), count, duration and all nine
ICIs at four decimals. Require one row on both sides, matching unit
(1–9 = A,D,F,J,N,R,T,U,V) and nonzero four-digit S01 ID. S01 is
used for scoring only. Contrast with every four-digit S24G name's
earliest raw date including noise. Also report earliest S01-labelled
day per extra ID. Never attribute physical identity.

Replay daily calfconsensus and separately its seasonal sensitivity.
Year snapshots freeze January 1 daily history. Valid calls require
3–10 clicks, positive duration and gaps at four decimals, no same-date
gap copies including unnamed rows. Invalid rows abstain. No test
type, ID, noise or unit filters. Predict type by unique nearest
Euclidean centroid of daily mean gap shares by count over strictly
earlier valid non-noise calls excluding pooled, including unnamed.
Freeze earlier training-day predictions from their own prior dates.
Unit profiles average earlier daily histograms of count and predicted
type or missing token. Route to unique nearest unit from normalized
other valid calls that day (peer) or query token alone (own).
No input, tie or absent history abstains. Compare global roster,
supplied unit as diagnostic and consensus (both peer and own issue
same nonempty name). Earlier valid four-digit nonzero ID templates
average daily gap-share means within unit except global, supplied
historical type matching query prediction and same count. Need two
names with unique closest strictly inside half nearest-rival distance.

Count support, false suggestions under catalogue labels, cross-unit
errors, refusals and daily, unit and label breakdowns. Consensus
support requires both routes competitive, disagreement may still
withhold. Separate recorded units completely outside the 15-name
roster, units lacking previous unit history or enrolled names, and
queries with two supplied-unit candidates. Compare these and common
date/unit/count cells with first appearances. No aggregate comparison
as validation without overlapping controls. Run
python3 -IB experiments/id_calfexternal.py ../inputs
