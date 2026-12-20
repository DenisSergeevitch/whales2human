# Does the same opening get a more similar reply from B when A returns?

[T02](../theories/current/shared-rhythm.md) · @ildarshidullin-png · 2026-12-20 · exploratory

After [#152](https://github.com/DenisSergeevitch/whales2human/pull/152),
test **which caller** rather than how many previous codas. If B has
a partner-specific pattern, a prior answer to the same caller should
forecast B's first gap better than a prior answer to another caller
with a similar opening. B might simply keep its pace, or the nearest
opening might carry all the information.

I have seen the source schemas, role and ID counts, earlier scores
and examples on these recordings. The tables identify wearers much
better than other callers. Related work includes recipient identity
[#26](https://github.com/DenisSergeevitch/whales2human/pull/26),
partner attribution [#76](https://github.com/DenisSergeevitch/whales2human/pull/76),
[companion days](../theories/failed/later-repertoire.md) and
[third clicks](../theories/failed/third-click.md). No matched forecasts yet.

## Can we establish the callers?

Use the [S19A](../SOURCES.md#s19a-retagged-deployment) table on the
seven [development dates](README.md#which-recordings-count), one
B tag each (106a 114b 119b 061b 078a 085a 090a). No spent dates.
Reserve sw103a for a separate date. Check [S58B](../SOURCES.md#s58b-spectral-labels)
codamd.csv by coda number for named focal wearers. Other tags that
day are credit checks only. Name alone on S19A denotes the wearer.
Never carry a local role across a REC boundary.

1. Direct test needs B and two different senders with known identities.
   Audit even the most permissive cross-tag coverage. For every
   nonfocal coda of ≥4 clicks, look for a same-day, named, uniquely
   matching other wearer coda of the same length with every gap
   within 2 ms. Require an unambiguous focal credit and the catalog
   name on the matching row. Check all views for coverage only,
   including all three tags on 19 March 2015. This ignores clocks
   and is an optimistic screen. For scoring require at least three
   such matches per tag pair agreeing on onset offset to ±1 s of
   their median, plus median pulse spacing of the first three clicks
   within 0.10 ms between copies. No direct identity claim without
   independent sound-path evidence.
2. Run the same question with the recorded Whale role as a proxy
   for A, B always the focal wearer. Test separately on sw103a and
   on [S05](../SOURCES.md#s05-birth-encounter), any B, SegmentWhale
   within Recording. All 17 birth segments are one stress encounter.
   These weaker labels cannot rescue a missing direct comparison.
   Freeze code before opening both additional dates.

## Forecast at B's first click

- Take the immediately preceding start A from a different role,
  at most 10 s earlier. A's third click must have arrived ≥50 ms
  before B. Use only its first two gaps. Predict B's first gap in
  ms, capped at 500 ms. Require a marked positive gap. Exclude
  disputed focal credits for B (same cross-tag gap rule, including
  unnamed focal matches), tied starts, invalid prefixes and another
  row's click within 2 ms of any of the five clicks. Exclusions
  involving B's second mark validate the outcome retrospectively.
  Missing annotations never count as silence.
- In the same recording and preceding 180 s find earlier such turns
  with the same B, B's second click before current A, and each
  first and second A gap within 50 ms of today's cue. Require
  one turn with the same A and one with a different A. Among each
  take the closest by sum of absolute gap differences, breaking
  ties by latest B. Score B once. Require B's latest previous start
  within 180 s and its valid first gap available before B starts.
- Predict halfway between that last B gap and the selected same-A
  answer. Compare with the identical rule using the other-A answer,
  with repeating B alone and with the halfway rule choosing by
  acoustic distance and recency alone. No learned parameters. Report
  row keys, predictions and absolute errors. Check whether a gain
  survives taking only cases where the same-A example is no more
  recent, both gap differences within 20 ms for both examples and
  B starting ≥500 ms after A's third click, each separately.
- Challenge tag roles using within-click pulse spacing independently
  of between-click rhythm. For all three A openings require three
  valid IPIs (positive, below 65535) and median within 0.05 ms
  of current A for the same role, ≥0.10 ms away for the other.
  Report how often the role contrast passes. S05 lacks this check.

## Decision

Primary gain is other-A minus same-A absolute error, mean within
date then equal over contributing dates. Report counts and misses,
delete each date and each recording in turn, and compare with
reversing same/other choices for whole dates (all sign patterns).
Test direct and proxy strata separately. Require ≥30 forecasts on
≥3 dates with ≥3 cases each on at least three dates for a decision
in that stratum. With support, nonpositive gain fails. Candidate
requires ≥2 ms saved, beating both other baselines, positive after
each deletion and guard, exact one-sided date tail ≤.05 and
positive on both extra dates for the proxy. Otherwise inconclusive.
A single birth or tag date cannot independently settle the test.

Run `python3 -I experiments/partner_switch.py "$D"`, then add
`--transfer` for both separate checks and `--details` for all
scored rows. S19A and codamd.csv at the root of D, S05 as in
[other recordings](README.md#other-recordings). Verify hashes and
independently reconstruct the key counts and scores.
