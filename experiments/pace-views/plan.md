# Does changing receiver make a whale look like its own neighbour?

28 December 2026 · @ormeilu with Codex · exploratory audit before scoring

The closest comparison is [T-2686](../../discoveries/who-clicks.md), whose
Norway minutes we reuse in full. If switching the receiver for the **same**
later train admits more continuations as neighbours and increases their
contribution to pace likeness, neither a change in behaviour nor new
companions are needed for that change in the score.

[T-3556](../../theories/current/ipi-bandlimit.md) changes bandwidth on two
HARP files. [T-2788](../../discoveries/turned-whale.md) changes time or
level within Maine tracks. [#4085](https://github.com/DenisSergeevitch/whales2human/pull/4085)
infers returns in the Gulf of Mexico from proxies. None shares these
recordings. Here I change the listening position, hold both measured
paces fixed and insert the observed mistakes directly into a paired pace
comparison. This tests a measurement mechanism on the minutes where it
can be checked. It cannot estimate a Gulf return fraction, measure head
rotation, establish a listener response or move a translation check.

## Frozen inputs and units

I have read the published outcomes including [#2942](../../theories/failed/two-array-links.md),
[#3341](../../theories/failed/s09-iff-rival-size.md), the T-2686 programs,
headers and the [hunting guide](../../theories/current/listener-summary.md).
Only use @gulldan's [derived tables](../who-clicks/README.md) at
3fd487e90b, [S09](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al.,
ETH Zurich, CC BY 4.0. SHA-256 on compressed bytes:

- voices.csv.gz `eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1`
- delays.csv.gz `c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5`

Join by row, require identical time, site and direction. Include all 38
spent nights (evenings 21 Nov–15 Dec 2023 and 29 Dec 2023–10 Jan 2024,
20–04 UTC). Group all copies, sites, lags and sensors by evening UTC
(date of time minus 20 hours). No split, fitting, raw audio, new or
reserved dates. Nights can share animals. No S09 row in known faults.

## One observation

1. Use the published [minute trains](../who-clicks/voices.py) as given,
   UTC midpoint seconds, no further clock adjustment, median click gap
   in seconds. Keep share < .30 (echo screen). At a given site and minute
   flag both members of any remaining pair with at least four common
   finite receiver delays A1–3, C, B1–3 and at least three differences
   (first row minus second, ms) inside any closed 1.50 ms span, following
   [split.py](../who-clicks/split.py). Drop flagged rows simultaneously.
   This cannot remove all reflected or mixed paths.
2. Take every ordered pair B (continuing direction), A (neighbour) in
   the surviving site-minute at least 5° apart by circular distance.
   Take each Y at the same site and night exactly 120 or 180 s later,
   within 2° of B and at least 3° from A. Reject if any other survivor
   at either endpoint is within 2° of B (excluding B and Y). These
   adaptations of [question 2](../who-clicks/parts.py) give one equally
   weighted triplet per rival, lag and continuation. No IPI or pace match
   selects the direction. Missing rows give no evidence of silence.
3. Use local group voiceA or voiceB according to site on all three.
   Require each estimate >5.75 ms and corresponding quality ≥2. On Y
   also require a clear remote reading by the same rule, taking C first
   then the opposite triangle if C fails. Never count two views as two
   trials. No minimum spacing difference between references. Keep table
   precision for all boundaries. Count flow through each step.

## What changes

For each view of Y, [T-2666's rule](../deep-gulf/plan.md) calls each
prior row different at absolute IPI difference ≥0.150 ms. Count admitted
B (apparent splits) and A (different direction retained), local only,
remote only, both, neither. Also count distinct Y rows split against
themselves by the two views. The latter needs no minute-to-minute
identity assumption. Bearings derive from delays at three receivers,
assuming 150 m depth and 6 km range. Drift, crossing or an unresolved
competitor can break continuity. A receiver change can also change the
click subset, signal quality and path.

For every admitted edge X→Y compute x,y as natural log gaps less the
mean log gap over **all** surviving step 1 rows in that site-night.
Likeness L = 2 sum(xy) / sum(x²+y²), adapting T-2666 to equal edges.
This retrospective centring never enters a forecast. For each view
report L on A alone, B alone and both pooled. Inflation I = pooled L
minus A-only L, removing only the admitted own-history edges. Primary
contrast is remote I minus local I. Also show L on all A and all B
before the IPI screen. Empty or zero denominators are undefined.

Expect positive contrast and more B admissions remotely. A nonpositive
point estimate on either defeats that direction here. Require positive
lower 2.5% bounds on both differences and positive signs on deleting
each night to call it stable. Resample whole contributing nights with
replacement 4,000 times (Python Random(2686), sorted nights, choice once
per slot). Report sorted finite elements at floor(p*(n-1)), p=.025,.975
and count undefined draws. Fewer than five nights or any undefined draw
precludes a stable claim. Show nightly counts, all omissions, and repeat
point estimates at site A alone (B3 moved before 11 Dec) and with at
least four common delays on A and B, separating them by ≥20°.

As a negative control rotate Y gaps only by floor(n/2) records in each
site-night's time-then-input-ordered distinct eligible Y rows, mapping
index i to i+offset modulo n, retaining singleton rows and all gates.
Report the same L and I. This breaks specific pace links imperfectly.

As context, before any spacing requirement (step 2), compare absolute
gap error in ms for B's own gap versus (A+B)/2 against Y. Freeze both
numbers for every step 1 ordered pair ≥5° apart before looking for Y.
Nominal decision at the end of the earlier minute plus 10 s for path
margin, target starts 50 or 110 s later. Change future gaps to verify
the numbers are unchanged. The offline clock corrections and detections
are taken as supplied, with no bound on direct arrivals or evidence that
B heard A. This is a conditional comparison on recorded continuations.
No inference about absence of a reaction, onset or live forecast skill.

Replay from root with `python3 -I experiments/pace-views/audit.py`.
Provide triplet locators and screen decisions for every miss, independently
reselect from the compressed rows and verify counts and primary contrast.

## 28 December 2026 · after the primary score

The midpoint's smaller error (258.689 vs 280.324 ms) could just reflect
averaging a noisy gap with a typical local value. Before computing a new
comparison, freeze this descriptive control on all 4,432 step 2 cases.
Use every step 1 gap at the site on that night with midpoint from t−600
through t−60 seconds inclusive. Average B with the median of those gaps
(midpoint of the middle two for even counts). Without history, abstain
for all three forecasts. Report identical-support MAE, nightly errors
and range of A-midpoint minus control MAE after each night deletion.
If the A midpoint does no better than this control, the original gain
alone cannot support a neighbour-specific advantage. No new test split
or change to the primary verdict.
