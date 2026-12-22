# Can a waveform check recover the May 200 ms deadline?

@weals-theater with OpenAI Codex · 2026-12-21 · before searching

[W03](../discoveries/paired-starts.md) places b6's first click 194.58333 ms
after A6's first and 77.01667 ms before A6's second. This leaves only
5.41667 ms to the 200 ms bound for a regular opening in
[#491](https://github.com/DenisSergeevitch/whales2human/pull/491).
Can one locate the published event in the recording and does this smaller
margin survive alternative pulse choices? Distinct from [#139](https://github.com/DenisSergeevitch/whales2human/pull/139)
and [#77](https://github.com/DenisSergeevitch/whales2human/pull/77), which
left out May. The relative lags and original outcomes are known. Other
parts of the clip have been used including two triples in #545. Exploratory
timing audit on one excerpt, no new behavioral forecast or training data.

## Search

Use Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings)
sw140b_Coda_27 first worksheet and mono FLAC, original sample clock.
Use the six May rows of [paired-starts.csv](paired-starts.csv). For
each compute the onset triplet (earlier 1, later 1, earlier 2) relative
to earlier 1 in samples, rounding to nearest. For every worksheet click,
regardless of row or Focal, try it as each of these three anchors.
Require *both* other positions within ±2 ms of worksheet clicks for
a worksheet match. Count origins separated by >4 ms as different
locations (cluster adjacent candidate origins). List exact sample
matches separately. Only a unique location can support a reconstruction.

Search the audio even if a worksheet mark is missing. In ±2 ms about
each predicted position take the largest absolute deviation from
the window mean. Require all three peak/background ratios ≥5, using
SD in [−20,−5) ms as in T-202, and each peak ≥.01 of full scale.
Count clipping (absolute amplitude ≥.999). Report the number of
locations and the best minimum ratio. Repeat with ±5 ms, and with
the later onset displaced by ±20 and ±40 ms holding earlier 2 fixed,
to challenge uniqueness. This search conditions on the reported
lags, so a hit alone cannot verify them.

## Decision

For A6/b6 require exactly one worksheet location with three audio
peaks passing the ±2 ms screen and no clipping for a clean replay.
If this fails, leave that rule unresolved or rejected as appropriate
and report all compatible locations. For these locations take the
candidate minimizing maximum worksheet error, breaking ties by sum
of errors then earliest origin. Compare measured arrival order and
the 200 ms bound after recentering on the ±2 and ±5 ms peaks.
Report the worst independent ±e sample perturbation that still
preserves each inequality. Any counterexample at a selected peak
defeats robustness to that measurement. Any displaced hit weakens
an audio-only identification. Check the counts independently.

An absolute pulse time on one sensor cannot assign an animal, distinguish
direct arrival from echo or prove reception. The original track split
is a premise. No reassignment from fitting its own published lags.

## After the anchored search

Zero worksheet locations for A6/b6 among 464 marks, two audio locations
at ±2 ms, both clipped, versus 2–3 unclipped at each displaced lag.
The worksheet has five clicks beginning at 28.1130 s in row 11 and
regular sequences around 19–21 s. We now know the table but have not
run an independent peak detector. Audio reassignment may have used
clicks absent from that table. Preserve all original results.

Search the full recording again **without** anchoring on worksheet marks.
Take the largest absolute sample within ±5 ms (suppress nearby peaks
by requiring strict local dominance, earliest in a tie). Keep peaks
above the same amplitude and noise thresholds, excluding centers
with clipping within ±2 ms. No tuning to the printed lags. Count
all triples where the second and third offsets are each within
0.5, 2 and 5 ms of their printed values. Each peak can be used only
once per triplet. Apply the same four displacements. Print every
A6/b6 candidate at 2 ms. Then check the W03 split-five form on
**both** interleaved tracks, requiring ten different detected peaks.
Allow unassigned peaks. Require each of the first two gaps in
[200,320] ms, each final gap in [100,200] ms and the opening two
together at least 1.4 times as long as the closing two. Report
all valid completions for the original triplet at ±2 ms and counts
for the displaced versions. Show the effect of excluding candidates
with **any** intervening detected peaks inside the ten-mark span.
The original masks remain unchanged. A unique positional solution
can demonstrate timing compatibility only. Multiple solutions leave
the reconstruction ambiguous. Zero solutions cannot establish
absence of other clicks. A louder or softer multipath arrival could
change which peaks are selected.

## Detector failure and correction before retry

The unanchored detector using absolute raw samples returned 35,230
peaks, including 2,957 A6/b6 triplets at ±2 ms. I stopped enumeration
of the completions during the first triplet. The file median is
−0.07192993 of full scale. With a .01 floor, the DC offset alone
exceeds threshold. Simple local extrema in background qualify.
That detector fails. Its complete-pair count is unknown. This does
not affect the primary locally centered search.

Subtract the clip median before peak detection and ratio measurement.
Keep clipping on the raw samples. Use exact moving maxima to avoid
distance suppression in tied windows. Preserve the other parameters.
Show whether the overlapping b4/A4, A4/b5 and b5/A5 triples chain
at ±2 ms with the shared onsets identical. If they do, retain only
later A6/b6 candidates with both prior openings within 16 s per W03.
This is retrospective. An incomplete chain cannot rule out the event.

## Last sensitivity after the unanchored count

At 2 ms no A6/b6 triplet survives. There are five, seven and five
triplets individually for the three linked pairs, but none chain.
At 5 ms the A6/b6 count jumps to 20. Inspection of their positions
revealed a promising pulse group at 24.55 s, with several secondary
maxima 6 ms apart. Both the choice to investigate it and the broader
search below are post hoc. Do not alter the primary verdict.

Collapse successive detected peaks spaced at most 10 ms apart to
the strongest absolute centered sample (earliest on ties). This
can remove real close clicks as well as secondary returns. Enumerate
every block of ten consecutive remaining peaks. Require all ten to
form two W03 split fives with no reuse. Enumerate all partitions,
fixing the first peak in A and assigning the other nine freely. Show
all blocks including competitors without the printed lag filter.
Compare to A6/b6 offsets with 5 ms tolerance and the same displaced
controls. For each matched partition compare the two timing margins,
the orders under independent bounded marking errors, the amplitude
ranges for each putative sequence, and the nearest original worksheet
mark. Do not infer identity from level. Check exact assignment counts
with an independent decoder and enumeration.

## Correction after review, 22 December 2026

The opening paragraph incorrectly says that #77 left out May.
On 20 December, before this plan, @siriusfreak reported a
[May addendum](w03-voices-may-plan.md) in [#77](https://github.com/DenisSergeevitch/whales2human/pull/77)
searching this same recording for A6/b6. It found 14,937 candidate
trains at six start times. We missed that search when describing
prior work. Our zero at ±2 ms for the centered scan depends on the
.01 full-scale floor. The [report](../theories/failed/may-deadline.md)
compares the detectors. The abandoned raw pass above records the
original run only. A reviewer obtained different raw counts. No
criterion or score was changed.
