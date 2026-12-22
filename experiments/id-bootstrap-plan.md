# Can four ungrouped marks start two tracks on a remote recorder?

@alitsvin with Codex. Exploratory. [#587](../theories/current/pulse-partition.md)
supplied two five-click sets mixed together. [#636](../theories/current/fifth-stream.md),
[#1468](https://github.com/DenisSergeevitch/whales2human/pull/1468) and
[#1470](https://github.com/DenisSergeevitch/whales2human/pull/1470)
gave four grouped marks before a fifth. [#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435)
studied click pairs and tracking on ADEON. Here even the presence of
two tracks is unknown. Predict worksheet grouping by mark four +3 ms.
No mark detection, animal identity, listener or response inference.
Earlier work exposed overlap and duplicate counts and used these
recordings. No Remote scores for this task seen.

## Data and split

Fit only on the 27 [S04](../SOURCES.md#s04-may-recordings) launch
files of May 20 and 23 2018 (inputs.sha256 and may-audio.sha256).
Test once on all 33 [S62R](../SOURCES.md#s62r-remote-codas) Remote
file pairs (paired-opening.sha256). Use channel one at native 60 and
96 kHz respectively. First worksheet, numeric arrivals from column
five after the header on S04, all numeric entries on Remote. Round
to samples, retain the first identical timing row per file and sort
marks by sample, row and position. Deduplication is retrospective.

Use **every** consecutive four with span ≤600 ms and gaps >6 ms.
Label ABAB or ABBA only for the corresponding two-row partition up
to renaming. Everything else including single rows, AABB and third
rows is Other. Never select by row membership, endpoint, role or
later marks. Require full ±3 ms windows and nonzero heights and shape
norms for all marks and 30 ms earlier copies. Report lost windows.
Also report end-to-end recall charging lost positives as misses.

Follow #1470's Remote grouping. Chain same-year numbers ≤5 apart,
including suffix siblings, and join documented 2023 sets 109/116,
184/192 and 205/221/225. Merge groups linked by identical decoded
channel-one audio or four identical ±3 ms cuts. Keep the first
lexical copy of duplicate cut tuples in each corpus. Check cross-set
duplicates and stop on any match. Groups are proxies for encounters.

## Frozen models

Use the three log successive gaps in seconds (T). Add six absolute
pairwise natural log peak differences (L). Add six normalized pulse
similarities (S). A nuisance model replaces S with similarities
measured 30 ms earlier (E), retaining actual levels. Like #636, center
at the earliest largest absolute departure from the mean within ±2 ms,
use that height and the demeaned unit-norm ±1 ms shape about the peak.
Similarity is maximum absolute zero-padded cross-correlation within
±0.25 ms. All windows include both endpoints. No full-file filtering.

Fit T, TL, TLS and TLE separately. Standardize with training population
means and SDs (one for zero SD). Use three-class softmax regression,
unweighted summed negative log likelihood plus half the sum of squared
slopes, free intercepts. SciPy L-BFGS-B from zeros, analytic gradients,
maxiter 1000, ftol 1e-12. No tuning or calibration. Emit one pairing
only when its softmax probability is ≥0.80. Otherwise abstain.

## Decision and checks

Primary pooled exact-pair F1 = twice correct emissions divided by
emissions plus true paired windows. A wrong partition costs both a
false emission and a missed pair. Report precision, recall, abstentions,
wrong partition vs Other errors, coverage, distinct worksheet rows
touched by emitted and correct windows, and group counts. Require
≥50 TLS emissions across ≥5 groups and ≥100 paired test windows,
else inconclusive. Require TLS precision ≥80%, recall ≥20% and F1
above T, TL and TLE overall and after deleting each Remote group.
Otherwise retire the proposed shape advantage. Keep predictions fixed
on deletion. Report TL vs T separately. Scores are conditional on
supplied annotations. Repeated windows are dependent.

Repeat descriptively with disjoint windows (earliest eligible per
file, skip the next three possible starts), then separately omit
both sides of cross-file Remote matches within 2 ms on every gap.
Also flag timestamps shared between distinct rows after deduplication
(63 Remote timestamps reported before this plan). Retrospectively
drop windows touching any such timestamp on either corpus and refit
without bridging gaps. No threshold changes. Level or annotation
practice could mimic separation. Next require independent localized
tracks on new encounters with documented effort.
