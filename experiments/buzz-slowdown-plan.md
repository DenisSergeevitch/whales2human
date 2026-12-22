# Does another whale's buzz predict when feeding clicks and a slowdown coincide?

22 December 2026 · @SeiOkami with OpenAI Codex · exploratory

A patch worth pursuing might make a travelling whale B start a feeding
buzz in the very minute it reduces its net vertical movement. Does an
earlier buzz on A help **pair** those events when we already have
forecasts for each? The rival is that B's own dive phase and feeding
history, plus shared conditions, explain the coincidence. A common
prey layer could also predict both without any sound reaching B.

I checked the open S160W queue and read prior results on these records,
including [levelling off](../theories/failed/buzz-level.md),
[within-dive timing](../theories/current/buzz-within.md), [depth intervals](../theories/failed/buzz-interval.md)
and [#1180](https://github.com/DenisSergeevitch/whales2human/pull/1180).
[#194](https://github.com/DenisSergeevitch/whales2human/pull/194)
pairs strokes with depth and [#581](../theories/failed/buzz-clustering.md)
pairs two future buzz flags. Here one outcome is acoustic and the
other is movement in the same minute. I checked input hashes and
reader code, with no scores yet for this joint target. No new dates
reserved, no biological replication or assumption of new individuals.

## Recordings and clock

Adopt the [full 15-view inventory and split](buzz-interval-plan.md#freeze-the-recordings)
including its clock ranges, SHA-256 checks and [#179 reader](repeated_buzz.py).
Fit on Isojunno and teams' [S148M](../SOURCES.md#s148m-norwegian-minute-records)
2005 Jul 18–19 (199a → b → c → a, common clock offset cancels) and
2017 Jul 1–2 and 5–6 (182a/b, 186a/b, stop at Jul 1 22:18 and
Jul 6 04:12 UTC). Score Wensveen et al.'s [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
2019 Aug 29–30 (241a/b), Sep 1–3 (244a/245a), Sep 12–13 (255b/c)
and Sep 16–17 (259a/b). Both directions for each pair. Keep overnight
continuations, other tags and reannotations including S101B and S299R
in their deployment. No partial dates. No other tags enter, including
double deployments 248/250 or the extra view on 255. Use the published
2019 baseline mask for retrospective coverage, including any eligible
post-exposure minutes.

Use team assignments to separate wearers independently of timing per
[#179](../theories/failed/repeated-buzz.md) and [#401](../theories/failed/norway-pair-separation.md).
Only 241 has field support for sustained proximity. We cannot verify
continuous attachment, actual emission or reception, masking, copies,
competing direct or echo peaks, sample/filter delay, clock error or
drift from minute tables. Abstain on cue arrival and causal order
for every case. The buffer allows travel time without bounding it.

## One forecast per eligible B boundary

At B minute start t require depth ≥100 m, absolute net depth change
≥10 m in the previous minute and **zero** B starts marked in that
minute. Use A's latest boundary at least 60 but under 120 seconds old.
X is a feeding buzz start in the minute ending at that boundary versus
an explicit zero. Zero allows ongoing clicks. At both boundaries require
six consecutive valid first depths and five completed minutes of stroke
and buzz history. Exclude missing data, count later losses by X and
check issuance on prefixes with all later marks removed.

Predict two bits for [t,t+60 s). First, B has a marked start.
Second, absolute change between first depths at t and t+60 is at
most half the previous absolute change. This includes some turns.
Require valid end depth, mask and start flag. Report 00, 01, 10, 11
counts and every case with source rows, forecasts, errors and misses.

* H uses [#179](repeated_buzz.py)'s ten B history features. C adds
  its nine donor features (buzz history excludes X), absolute depth
  gap and whether B's last step points toward A's depth. Take 40
  nearest training rows by squared Euclidean distance after training
  population standardisation (constant scales set to one), ties in
  group, direction and time order above. Add one to each outcome count
  and divide by 44. q is the unsmoothed mean X among C neighbours.
* F adds d = 0.5 (X − q) min(C) to each of 00 and 11 and subtracts
  d from each of 01 and 10. A positive surprise therefore raises the
  joint probability without changing either separate probability.
  It must also raise 00. Check the 11 event separately to see whether
  correct double negatives bought any apparent improvement.
* Primary score is the sum of four squared probability errors, lower
  is better. Average minutes within B, then B within pair, then pairs
  equally. Report C minus F by pair and deleting each pair. Also give
  binary Brier errors for 11 and count the most probable cell as the
  choice (ties in binary order). Require 40 training cases and both
  directions with ≥10 of each X per pair pooled, else inconclusive.
  Retire if F fails to beat both baselines overall, fails to beat C
  on at least three pairs, or fails to improve 11 over C overall.
  A candidate needs ≥1% primary saving against both, a win over C
  on 241, positive mean gains over C on each deletion and clock stress,
  and an upper tail ≤.05. Otherwise inconclusive.

## Try to break it

Rotate X in chronological eligible order within each B and UTC
half-hour, preserving local totals and circular runs across compressed
gaps. Hold C and q fixed. Draw 1,999 independent sets of offsets
including possible zeros with NumPy default_rng(581), sorted B and
block. Report add-one upper tail against actual gain. Shift A by
±15 s in scoring only, rebuild joins and list changed decisions.
These are stresses, not error bounds. Tabulate the same two bits
for B's minute ending t−180 s (before A's bin) and the slowdown
already present in the minute ending at t. Recheck gains excluding
this recent slowdown. As a hindsight bound, minimise the quadratic
loss over the multiplier [0,1] replacing 0.5, overall and by pair.
Do not substitute the fitted multiplier for the forecast.

Freeze code before scoring. Run `python -I experiments/buzz_slowdown.py INPUT CASES.csv`
with both files in INPUT and outputs outside the public tree.
Independently reconstruct the primary cases and errors from source.
New evidence would require nearby, synchronized pairs with verified
arrivals, continuous movement and concurrent prey observations.
