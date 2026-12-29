# Does an opening spectrum survive a change of tag?

@ormeilu with OpenAI Codex · 2026-12-28 · exploratory measurement audit

Closest is [T-3573](../coda-background/README.md), sharing 20 May 2018
(including the A excerpts), where even adjacent samples predicted a planted
label. If a click-specific cue travels across recorders, the **other tag's**
opening after estimated background subtraction should recover the planted
bit better than both its wholly pre-coda sound and a wrong coda in that clip.
Both gains must hold in each clip pair. Spectral colour, tails and different
paths could destroy or mimic transfer. [T-3567](../stereo-copy/README.md)
warns against treating a copy as a second receiver. Use separate tags.

[T-202](../../theories/failed/sensor-shape.md) and
[#836](../../theories/failed/third-across.md) already report 9 and 13 links,
conflicting labels and poor transfer of fine detail on these windows.
[T-749](../../theories/current/two-tag-labels.md) corrects the level check
and cannot fix the absolute clock. [T-3840](../../theories/current/paired-view-next-coda.md)
tests timing on other dates. [#3759](https://github.com/DenisSergeevitch/whales2human/pull/3759)
uses changes within calls on other dates. Those outcomes and the
[coda choice guide](../../theories/current/coda-choice-summary.md) are known.
Only input availability and hashes checked here so far. No new or reserved
recordings, no training or selection on response scores. No stage check.

## One spent encounter

Use [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero,
Gruber and Diamant (2025), DSWP and Project CETI. Public folders, separate
redistribution terms unclear. Keep all originals private to the calculation.
Check [SHA-256](../sensor-shape.sha256) for all seven sw140 spreadsheets
and only four mono FLACs. A15/B19 and A16/B21 are two overlapping tag
views per pair, whole clips for context. A2, A3 and B26 enter uniqueness
only. No other day, archive, sensor or repeat view counts as another sample.

Reconstruct [T-202](../sensor_shape.py). In first sheet after header,
nonempty cells E onward are seconds, rounded to nearest even 60 kHz sample.
Use rows with B numeric 0/1, column A equal to number of times, strictly
increasing. Match across all a/b files for equal count ≥4 and corresponding
gaps differing by ≤120 samples. Require degree one both ways and ≥4 such
links per file pair. First b minus first a within 900 samples of median
of **other** such offsets in pair. Also count at ±60000 samples using
same median. Keep all credit combinations for measurement. This is a
retrospective roster using whole calls and later marks, never online.
Use local times only, no shift applied to audio. No drift correction,
filtering or travel-time claim. Pulses can move by milliseconds
([review](../arrival-review.md)). No verified direct arrival or attachment.

## A planted response with a known source of information

For each tag take 480 samples starting at each of first three marks.
Controls are three 480-sample slices starting 48, 32 and 16 ms before
**first** mark, separated from it by at least 8 ms. Reject link jointly
for incomplete cuts, intersecting cuts, other marks in these half-open
cuts (all numeric marks, including invalid rows), absolute sample ≥0.999
(int16 / 32768), or zero 1–9 kHz power in any cut. Count first failure
in this order. Also show result allowing clipping. No IPI, no use of
level or Focal as identity ([faults](../../tools/known-faults.md)).

As in [T-3573](../coda-background/plan.md), use unwindowed squared FFT
magnitudes padded with zeros to 1440 samples. Sum [1,5) and [5,9) kHz
separately. Take median of three high/total fractions for raw opening R
and similarly for pre-coda P. For adjusted X first subtract the per-band
median of the three pre-coda powers from each click's band powers,
floor each at zero, use fraction 0.5 for zero remaining total.
This estimates additive stationary noise only. Strictly above 0.5 is high
for each feature, fixed even if imbalanced. No learned threshold.

Plant Y = R high on a, predict from b, then reverse, same links.
For a high predictor use probability 2/3, else 1/3 (one bit of odds,
a fixed stress test with bounded loss). Gain = mean log2 probability of
observed class divided by its probability under neutral 1/2, in bits
per link. Average both directions equally within pair, then pairs equally.
Show R, X, P and same-view R ceiling. Compare X to mean over **all**
nonzero cyclic shifts of opposite X in order of a onset then a row,
within each clip pair. Also rotate within identical ordered role pairs
(average over every other eligible donor, singleton unchanged). Require
positive X gain beating P and both decoys strictly in both windows.
Require ≥5 links per window and both planted classes on each tag in
each for a pass. Report single-link deletions, both windows separately,
and ±1 ms shifts of opening cuts only, screening again. Empty cells
or missing support mean inconclusive. A reversed bit is a concrete
counterexample to perfect transfer regardless of support.

## Real marked returns, descriptive only

On main accepted links with exactly one Focal=1, use the other sheet
(Focal=0 cue) for both history and target. B means its local 1 role.
At last local cue mark +8 ms, abstain if any other row intersects
[first cue mark, decision] on that sheet or no prior B. Use valid
rows with ≥3 clicks throughout this comparison, ordered by first mark
then row. Prior is last B ending before cue onset and starting within
30 s before it. Issue only on earliest qualifying cue per sheet and
prior. Target first subsequent B start strictly after decision within
30 s. Missing follow-up stays unknown. No presumed silence or identity.
Predict ≥5 clicks. Base probability (1 + number ≥5 among prior and cue)/4
uses B history and current shared count. Multiply base odds by 2 for high,
halve for low. Report log gains over base for R, P, X from each view
on identical targets, plus losses and flips by link. No population inference
or claim that absence of response is detectable with one group. This checks
whether changing the recorded input changes the forecast for the same
listed outcome. Independent confirmation would require new synchronized
encounters with assigned sources, recipient state and continuous coverage.

Run python -I experiments/opening-transfer/score.py DATA with xlrd,
NumPy and SoundFile. Independently rebuild links and recompute decisions
by direct frequency sums and count arithmetic. Report disagreements.

### Implementation note, 2026-12-28 before scoring

In the +1 ms check the intended mark is just outside its own shifted
window. Ignore only that one mark when screening each opening cut, also
in the other two alignments. Keep pre-coda cuts fixed. Earliest qualifying
cue uses local onset order. The base target and the two odds updates
are scored by negative log2 probability assigned to the listed outcome.
A flip means opposite high/low inputs. Single deletions recompute the
within-window means and controls on the remaining links, without rematching.

### Diagnostic after the primary score, 2026-12-28

The main adjusted gain tied both decoys at +0.281704 bits. Every accepted
b bit was high. Does the fixed split hide ordering information? Keep the
same main sample, no new threshold. For every unordered pair of links
within a clip pair compare the ordering of raw fractions on one tag to
adjusted fractions on the other. Score 1 for agreement, 0 for reversal,
1/2 for either exact tie, averaging directions. Compare to pre-coda
fractions on the same links in place of adjusted, also restricting the
two links to identical ordered roles. Report comparisons and single-link
deletion ranges per clip pair. These pairs share links. This descriptive
check cannot change the frozen decision or establish response prediction.
