# Can receiver B's internal delays reject wrong pooled timing calls?

Post hoc stress test. #1600 used automatic directional tracks on B.
[Delayfusion](id-delayfusion-receiver-plan.md) tested within-receiver
waveform similarity. #2324 transferred an inter-array alignment using
early channel offsets. #2326 compared delay groups within one recorder.
None of those checks rates #1631's pooled calls by how closely the
unlabeled late B mark reproduces the linked B track's early delay
vector under masking. Channel 2 waveform selection already achieved
120/120 and 38/38 at file half volume. Perfect rejection by a competing
rule would be a ceiling tie.

1. Reproduce the 244 and 78 timing calls, and 33 and six masked timing
   calls in transfer and interior. Use #1631 links and pooled B samples.
   Remove only the true seed for each represented masked trial. Keep
   pooled marks and other seeds. For each offered lag take the nearest
   pooled B sample (earlier tie). Discard all B track labels after
   10 seconds before extracting candidate features.
2. On B estimate three signed lags versus channel 1 on each supplied
   sample. Use #2326 normalized 128-sample correlation with lags −8…8,
   positive maximum and three-point interpolation including its
   safeguards. Filter the 1600-frame context on all channels with a
   fourth-order 2–7.5 kHz zero-phase Butterworth. Take the coordinate
   median of all B marks of the linked track before 10 s in the block
   (at least four required, stop if missing). Rank by smaller Euclidean
   distance from that template. Repeat on integer peaks as a control.
   This is a relative delay proxy, without fitting a physical bearing.
3. Compare waveform winner (#2327 channel 2, same 2–7.2 kHz filter
   and ±160 search), negative absolute timing residual, fractional and
   integer delay proximity. For each score take floor(half) natural
   timing calls per file. Break ties by earlier query then index.
   Transfer the lowest retained key unchanged to masked queries.
   Do not refill masks. For discrimination apart from the quota, report
   within-file probability of ranking a natural hit above an outsider
   or a masked call (separate, half ties, equal eligible file weights).
4. Report lost hits, wrong represented calls, outsider and mask errors,
   unsupported dates, files and omissions on both panels separately.
   Also report distinct B samples. Require fewer outsider and masked
   errors than timing at no loss in hits through every date omission,
   and separately check parity with waveform. No tuning. Reused
   automatically tracked events and masked copies are dependent.
   Pooled detections themselves already passed directional tracking.
   This cannot establish verified physical sources or identities.
