# Can four ungrouped marks recover both catalogue names?

@alitsvin with Codex. Exploratory after #1472 on supplied marks, #1484
on synthetic mixtures and #1511 on ordered names given both candidates.
We saw the support below and a local full-track check on 24 same-type
pairs. Distinct predictions got 18 of 21 issued assignments right but
still named 15 of 48 pairs with one name removed. No four-mark joint
scores seen. Predict at crop completion from four supplied timestamps
and one waveform. Timing-based selection and acoustic catalogue labels
could mimic success. No verified caller, listener, hearing or behavior.

## Frozen subset

Reuse #1399's 231 labelled [S07](../SOURCES.md#s07-wham-clips) mono
clips linked to [S01](../SOURCES.md#s01-dominica-dialogues). Build the
#1511 exact PCM graph across all 362 clips, including unlabelled crops.
Require a unique alignment from a nonconstant 1102-sample block aligned
in either clip, exact over the full intersection of ≥2205 samples.
Check consistent offsets throughout each connected component.

Start with all 40 different-name pairs with positively overlapping
matched spans, regardless of type. Require every declared click matched
uniquely. Drop the whole pair for any opposite marks ≤6 ms apart or a
third component member whose matched span overlaps the union of the
two spans for positive time. For a crop outside the 231 use its span
after trimming 0.5 s per side. These checks cannot exclude unmarked
sources. Merge each retained pair once in original 44.1 kHz samples.
Pool both rows' anchors in time order, hiding row membership. Score
every consecutive four spanning ≤600 ms with all gaps >6 ms. Require
23 pairs and 142 windows (62 ABAB, 15 ABBA, 65 Other) on 23 January
and 1, 3, 7 and 17 February 2005, or stop. All dates are reused.
Other includes AABB and uneven splits. Repeat descriptively excluding
whole pairs with any opposite anchors ≤10 ms apart (72 positives).

## Group first, then name

Freeze #1472's TL and TLS fits at cb5466deb trained only on the 27
[S04](../SOURCES.md#s04-may-recordings) launch files of May 20 and 23,
2018. Use #1484's native features, original gap seconds, ±88 sample
peak searches, ±44 shape cuts and ±11 correlation lags. Keep its
coverage and nonzero checks including the earlier windows. A missing
feature abstains. Emit the proposed ABAB or ABBA only at probability
≥0.80. Report grouping precision and recall before attempting names.

For each proposed two-anchor track, use #1399's original 441-sample
windows [−88,353) about the supplied anchors. Pick the earliest maximum
of their mean absolute energy-normalized autocorrelation at integer
lags 89–220. Reference each catalogue ID by its median #1399 peak over
all labelled clips on other dates, retaining half samples. Give no
candidate names. Minimize summed absolute sample distance over ordered
pairs of distinct IDs. Abstain on any minimum tie, missing support,
or either distance above 4.41 samples (0.10 ms). Never reassign after
a rejection. Compare with oracle grouping on the 77 positives. Remove
each true ID separately from all reference days and repeat the naming
step, keeping grouping fixed. Count any assignment as false acceptance
on these 154 masked positive trials. Report conditional rates among
grouping emissions too. Never use a held label in fitting or ranking.

## Decision

TLS is primary. Require ≥10 joint assignments across ≥3 dates or call
inconclusive. Require ≥80% of all joint assignments to have both the
exact partition and both names on their correct tracks, ≥20% exact
recall over 77, and ≤10% false acceptance on masked trials. Otherwise
retire the rule. Assignments on Other are errors. Report TL, TLS and
oracle counts, abstentions, wrong partitions and wrong names, distinct
row pairs recovered and per-date and pooled scores. Drop each date's
decisions with fixed fits as a sensitivity. Overlapping windows share
marks. The supplied anchors were selected using the annotated interval
pattern over the full row. Success here would need a separate test on
independently localized calls, unseen individuals and unselected audio.
