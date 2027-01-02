# Does an Ali-only reference separate his clicks from Daren’s on another recording?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

Reuse [S130](../../SOURCES.md#s130-mauritius-sparring) from
Berkenbaum et al. and [T-2545](../../theories/failed/sparring-raw.md).
Mauritius, 4 May 2023. Published annotations and counts known.
Use [validated/optical table hashes](../sparring-raw.sha256).
Session 081356 scenes 3 and 4, Ali/Daren tracks 3/4 and 6/5.
085452 scenes 8 and 9, tracks 8/9 and 11/10. Exclude 085315,
its identities are unresolved. No time shift. Use T_H0 seconds.
Within session match validated rows with is_focal=1 to a unique
optical record by exact decimal T_H0_clust=T_H0, same track and
scene, mapped final_ID, optical_subset=1, |T_H0_loc−T_H0|≤.001 s.
Drop any mark within .003 s inclusive of another validated-table
row in that session, regardless of its role. No inference of silence
from this screen. Names come from audiovisual track attribution,
potentially propagated from a few frames to a whole sequence.
The optical table is sampled at clicks, not at regular video frames.

[T-2948](https://github.com/DenisSergeevitch/whales2human/pull/2948)
uses directional information. Here use no positions, track timing
or Daren template to compute similarity. Test each two-emitter
scene against Ali alone in the *other* recording. Use the same
selection rules for Ali references in 081356 scenes 1,2 tracks 1,2
and 085452 scene 7 track 7. The first two are single focal tracks,
not guaranteed isolated. The dictionary says H0 spectral patches
informed clustering. This single-day within-pair stress test is
conditional on that selection and not blind to the original labels.

Raw 5-channel WAVs at 256 kHz. Primary H1 column 1 (zero-based),
repeat H2 column 4 and H0 column 0. At T_H0 rounded to nearest
sample (ties to even), take 512 samples each side, excluding the
right endpoint. Subtract mean. Compute RMS as level. Hann taper
and 1024-point real FFT. Sum squared magnitudes into 12 adjacent
4 kHz bands from 4 inclusive to 52 kHz exclusive. Normalize by
their sum, take square roots. Skip incomplete or zero-energy
windows. Median per coordinate over all reference marks in that
file. Rank target by Euclidean distance to this single profile.
Baselines: distance of log RMS to its reference median, and simply
louder is Ali. No gains or lag correction, no fitting to test scenes.

Within each test scene take all Ali/Daren pairs ≤.100 s apart.
Greedily take shortest difference first, ties earlier Ali then
earlier Daren. No mark reuse in a scene. Compare which of two marks
is closer to Ali. One point correct, half tied. This asks a forced
two-way question, not whether any given unknown caller is Ali.
Report kept counts, wins, ties, pooled and equal-scene scores,
omit each scoring scene. Repeat with .050 and .200 s. Diagnostic
at .100 s: report separately pairs with RMS levels within 3 dB.
Require ≥5 pairs in every primary scene, equal-scene accuracy ≥.75,
above half in both recording directions (equal scenes per direction),
≥.10 above both baselines and >.50 on H2. Otherwise fail or mark
insufficient coverage. Range, beam angle and track-conditioned label
errors may masquerade as identity. No claim about whales outside
this pair or identification at another encounter.

No listener, action, causal ordering or forecast horizon assigned. Previously studied encounters only. No reserved test set, independent replication or progress change. Base revision `da5ea16887bf82a157260ee8d5582ea6ca8b3151`.
