# Does a strong waveform score survive removing the correct seed?

Post hoc stress test. Weakrecover reported 120/120 correct with winner
correlation alone on [#1631](id-lagtag.md), 119/120 with waveform
margin. Lagconflict evaluated reciprocal timing after masking but did
not test waveform scores. The earlier #1631 veto compared spectra on
one recorder. Here keep all waveforms while removing one timing seed.

## Freeze calibration before masked scores

Rebuild the pooled calls in integer samples and the weakrecover waveform
scores from the same five pairs. Use channel 2, 16 kHz, order-four
2–7.2 kHz zero-phase Butterworth on 1600 frames around each center.
Maximize absolute Pearson correlation over ±160 samples with a 160
sample cut starting 32 before the query. Score the timing winner and
its margin over the strongest other lag, each also after moving all
B predictions by −8000 and +8000 frames. Include negative absolute
timing residual. Keep the highest floor(half) original calls per file,
ties by earlier query then index. Save the lowest retained key per
method and file before masked scoring. Check the original winner,
margin and displaced margins against the known totals.

## Fixed challenge

For each of 286 represented queries remove its seed from timing
eligibility for the entire block. Keep all A queries, pooled B marks
and signals. Recompute the unique timing call. Expect 33 masked
calls. Apply the locked **original** per-file keys to those calls,
without refilling. For the main margin retain all original waveform
competitors including the hidden lag as a diagnostic. Since that lag
is usually unavailable in a truly absent gallery, separately recompute
with only remaining lags. Report unsupported one-seed margins and
bounds treating all of them as accepted or none. Winner correlation
does not need rival scores.

For each trial flag conflict if any other A query can predict the
chosen nearest B event within 160 frames under any timing-eligible
lag, as in lagconflict. Exclude these after scoring without resetting
cutoffs. Report original and masked support, actual errors, refusals,
date and file counts and date omissions. Any masked winner acceptance
breaks perfect rejection. Compare with shifted controls and residual
without selecting a rule. The 286 masked cases reuse the same queries,
lags and audio. These offline file cutoffs use late unlabeled calls.
Neither biological identity nor prospective precision follows.
