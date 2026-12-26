# Do #3041 export differences reach the stereo click choices?

Exploratory T-2535 input audit by @alitsvin with Codex. [#3041](https://github.com/DenisSergeevitch/whales2human/pull/3041)
compares spectral cue opportunities on S19A and S01 dialogues. [#895](../theories/current/overlap-boundaries.md)
already reports segmentation differences. Here check whether the
**actual S07 pulse cuts** of [#3023](id-bandstereo.md) depend on the
choice of interval table. This is a retrospective reproducibility
check with no forecast, listener or identity inference. [#2993](https://github.com/alitsvin/whales2human/blob/60ba662fcfb0097fa1d2ad2039ec34655dcd505d/experiments/id-finepolicy.md)
uses 2005 mono clips. Verify its date disjointness against the tagged
exports and stop there.

Check SHA-256 against the [finepolicy](https://github.com/alitsvin/whales2human/blob/60ba662fcfb0097fa1d2ad2039ec34655dcd505d/experiments/id_finepolicy.py), [pauses](id_audiopauses.py),
[stereo retrieval](id_bandstereo.py) and #3041 inputs. Use only 2015-03-02
sw061b in the stereo audit. Preserve the 218 S19A-to-crop sequence
from pauses (REC in first occurrence order, integer Whale then table
order, 1204–1422 skipping 1390), S01 DominicaCodas lookup and every
previously chosen center. Show all 172 accepted clips, 144 original
pair participants, 98 matched and 56 greedy participants separately.
Check all 218 for dialogue support. Count among paired clips how many
meet the #3041 cue label join (unique stripped coda number in S19A
and S58B, wearer and focal, handv a/i, positive duration within 1 ms).
No manual spectral label enters stereo selection.

Rebuild full streams using decimal TsTo and successive positive gaps.
Adopt #3041 reciprocal matching on the same tag. Require ≥3 clicks,
equal counts, every absolute click within 2 ms inclusive and each of
the first two intervals within 2 ms inclusive. Require a unique match
in both directions before comparing Whale=1 versus other role and
integer role equality. No inferred offsets, no replacement of split or
unmatched rows. Report missing and ambiguous links separately. Contrast
DominicaCodas gaps and count with S19A, then S19A with linked dialogues.
Report unequal gap vectors, duration-field changes and any change of the
≤1.10 duration gate using both linked dialogue durations per frozen pair.

Rebuild [audiochannel](id_audiochannel.py) centers on the same WAVs
for all accepted clips. Use common.clip_detections and its defaults,
for each channel maximize hits within 2 ms at scales .99, 1, 1.01
and projected start .495 through .505 seconds in .00025 steps, ties
higher scale then later start. Take nearest peaks within 2 ms, first
on ties, intersect click indices and round channel midpoints ×44100,
sorted unique. Require 4–10 annotated clicks, ≥4 distinct peaks per
side on common slots, ≥4 midpoints and ≥486 sample spacing for pairing.
Verify original saved centers. Substitute first S19A gaps, then only
reciprocally linked dialogue gaps with no change in crop origin,
detector, catalogue class or clock. Count altered centers, failures,
pair losses and pairs with identical cuts. Count affected pairs without
replacement on the 459 and 231 original sets and greedy 28. A single
changed cut defeats exact invariance. Do not silently call unavailable
links a change. Do not reassign the S19A recording timeline, background
guard, crop components or episode boundaries, or recompute performance.
Report aggregate counts only. Matching is a diagnostic of exports,
never independent evidence of a source.

Post-score sensitivity note. Two of 98 matched clips had a different
annotated count in DominicaCodas and S19A despite identical selected
centers. Before checking affected pairs, add an alternative reading
using retagged or linked dialogue counts for the original equal-count
gate. Report how many existing pairs would fail this gate. Separately
count unequal linked onsets and incomplete marked vectors. No new
pairs or acoustic scores. Original center-only result remains primary.
