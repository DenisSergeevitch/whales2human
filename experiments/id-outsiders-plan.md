# Do naturally absent names pass a 0.10 ms cap on another recorder?

@alitsvin with Codex. Exploratory follow-up to [#1411](id-block.md).
On 1 February 2005, all 12 new-name clips were rejected but only
one label was new. [#1441](id-candidates.md) used simulated absences
and [#1519](https://github.com/DenisSergeevitch/whales2human/pull/1519)
used simultaneous pairs. [#1011](s07-join-audit/README.md) reported
25/38 timing matches across the unresolved 96 kHz block. We know the
candidate labels and one-date support. No new lag scores seen.

## Conditional support

Use all 40 stereo crops 777–816 on 15 February 2007, the only
multi-clip 96 kHz date before the two unsupported January 2010
clips. Verify S07 hashes, channel count, native rate and S01 hash.
Require a unique [#1395](id-waveform.md) blind link in each live
channel separately. Require both live, agreement with each other
and the #1011 proposed line, at least five declared clicks, at least
90% anchor coverage, a two-hit lead over other length-compatible
rows, at most ten competitive decoys of forty as in #1395. Remove
duplicated assigned rows. Report every exclusion and exact shared
PCM components. No relaxed scoring population. A title in S01 or
agreement of two channels on the same recorder cannot authenticate
a vocalizing animal.

All candidate IDNs (5978, 5981, 5987) are absent from #1399's 231
references. They also come from a different unit. A known-unit rule
can trivially withhold all names. Test an audio-only reference
screen without date, type or unit as features. Use dates only to
separate test from reference. Neither row duration nor identity
is fed to that screen. Timing still selects the matched anchors.
No new same-animal positives are available on this recorder.

## Frozen rule

At each channel's individual #1399 anchors take the mean absolute
energy-normalized autocorrelation of mean-centered 10 ms cuts
starting 2 ms before the anchor. Use earliest maximum over the
integer lags spanning 2–5 ms inclusive. Compare to the median
peak per #1399 reference ID in seconds (44.1 kHz). Use #1411's
closest median, lowest ID on exact ties. Withhold outside 0.10 ms.
Primary outcome is a name issued on channel one. Each issued name
disagrees with the linked row. Compare channel two and requiring
the same accepted name on both. Recheck after polyphase conversion
to 44.1 kHz with the same anchors rounded to nearest sample. Treat
phase sensitivity as a diagnostic only.

Require at least 12 qualifying clips, two linked IDs and six distinct
PCM components or report insufficient support. Test whether false
acceptances stay at or below 10% overall and dropping any component,
with decisions fixed. Report by ID and equal-component mean as well.
A failure challenges this transfer rule. Passing cannot validate
rejection of unseen animals on the same equipment or social unit.
