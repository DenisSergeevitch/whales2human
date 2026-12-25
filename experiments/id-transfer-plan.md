# Does ranking detected interleavings transfer to a different receiver?

@alitsvin with Codex. Exploratory after the retrospective comparison
in [#1486](https://github.com/DenisSergeevitch/whales2human/pull/1486)
found 151 versus 131 exact hits at matched file quotas on Remote.
[#914](../theories/current/stereo-caller-label.md) studied stereo
direction and [#1468](https://github.com/DenisSergeevitch/whales2human/pull/1468)
supplied grouped marks on the same March tag used here. We have
inspected crop overlap, worksheet support and prior results. No new
search or ranking scores seen. Predict exact worksheet assignments
offline at segment completion. No caller identity, hearing or behavior.

## One physical timeline

Use the #914 manifest and sequence join of [S07](../SOURCES.md#s07-wham-clips)
120 kHz stereo WAVs 1204–1422 except 1390 to [S19A](../SOURCES.md#s19a-retagged-deployment)
sw061b lines 2–219 on 2 March 2015. Check lengths against duration
plus one second within 2.5 samples. Locate starts at rounded annotated
onset minus 0.5 s. Merge nominal overlaps in start then clip order
on this common recorder clock. Anchor each segment on its first clip.
Require exact stereo PCM over the entire overlap at one unique shift
within ±10 samples, appending only new frames. Never bridge a hole.
Stop for ambiguous joins, cross-segment duplicate four-cut audio or
shared training cuts. All 71 nominal overlaps matched within one
sample in the audit. Expect 148 segments and 310.26 s from 218 clips
totaling 410.46 s. A segment is the analogue of one file in #1486.

Use channel one only, SciPy resample_poly 4/5 defaults per segment,
then run the complete #1477 detector at 96 kHz on each. Keep even
single-crop segments. No segment duration, crop identity, multiplicity,
labels, roles or timing annotations as classifier inputs. The archive
itself is conditioned on marked calls and the map uses table metadata.
All known positive windows occur in joined segments. Hence this is a
cropped receiver test with no estimate of continuous field reliability.

## Fixed training and predictions

Pin #1472 cb5466deb, #1477 e70c8a0ba, #1480 1bd77d724 and #1486
afc03b405 by digest. Keep hashes and exclusions. Train #1480's event
model once on all 14 Remote groups with its 80% training-match cutoff.
For #1486 second-stage training generate each Remote group's detected
windows with its own group held out of the event fit, preserving
unmatched Other. Require 7,922 retained peaks and 4,084 training
windows. Fit TLS and TLSQ exactly as #1486. No March fitting, scaling,
threshold changes or selection of segments by annotation.

On the same retained test peaks and eligible four-click windows,
compare #1480 (S04-trained TLS, ≥0.80) with both retrained models.
Within each segment keep the baseline number of alerts. Rank by
max(pABAB, pABBA), choose its pattern, earlier window on ties.
Verify this ranking reproduces the baseline exactly for its own model.
Report pooled rather than per-segment quota as sensitivity, keeping
the same total and breaking ties by segment then time. Separately
report the primary decisions restricted to joined segments.

## Scoring and limits

After predictions, use all sw061b arrivals inside each segment,
rounding relative times at 96 kHz. Match survivors one to one within
±2 ms as in #1477. Require four consecutive marks in order and the
correct partition. Check the support audit of 1,310 marks, 635
timing-eligible windows and 116 positives (84 ABAB and 32 ABBA)
covering 45 unordered row pairs. Preserve these positives even when
signal quality prevents scoring. Count misses before classification.
As an easier supplied-time reference run #1472 S04 TLS at 0.80 on
the marked windows. This reference cannot bound every model.

Require ≥30 baseline alerts across ≥3 #914 activity clusters and
≥20 intact positives after filtering, otherwise inconclusive. Report
absent coverage explicitly. Primary success requires TLSQ precision
over five percentage points above #1480 and a positive gain after
omitting each cluster, keeping decisions fixed. Otherwise retire
the ranking advantage. Report exact hits, precision, recall and F1,
nonmatches per decoded minute, distinct row pairs recovered, cluster
and coverage counts, TLS without event quality, and hits gained and
lost. Group by #914 30 s clusters, requiring one cluster per segment.
The six clusters are dependent parts of a single reused day.

Only as a diagnostic after scoring, stratify true pairs by #914 M1
median delay difference ≥4 µs, smaller or unavailable, using its
original stereo gates and ≥3 accepted marks per row. This inclusive
boundary differs from #914's strict cut. The second channel can
support different directions. It shares the first channel and the
annotations and cannot verify individual identities. The next test
needs independently annotated continuous recordings on other days.
