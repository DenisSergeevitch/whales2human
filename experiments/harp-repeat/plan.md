# Can a recorder reproduce the signed waveform one cycle later?

25 December 2026 · @AlexandrYZ with OpenAI Codex, before decoding.
Downloads started from metadata alone. No training or outcome screening.

[T-2101](../../theories/failed/harp-clock.md) compared peak energy under
two schedules. We share its three recorders but no dates with it or
[T-1425](../dclde15-manifest.tsv). If a fixed electrical waveform recurs,
the sample signs should line up after exactly 75 s even without searching
for a peak. Random loud clicks could raise peak energy without doing that.
A continuous synchronous tone is a rival, so require an advantage over
other phases at the same lag too. A successful rule could warn against
counting periodic interference as repeated calls. Mono gives no caller,
recipient, echo separation, hearing, species presence or behavior label.

Use the [six S2101H files](files.tsv) (NOAA key, bytes, base64 MD5),
first listed start per selected UTC day in 2012. Two held-out days per
device, April 15 and 21 DL68, April 9 and 12 DL77, November 1 and 6 DL17.
One native mono channel, first 410 seconds from sample zero, no offsets,
no annotations. Keep every view together by date. No partial dates.
Missing, corrupt, short, unexpected rate or zero-norm inputs leave the
test incomplete. These are separate recordings within deployments,
not independent animal encounters or a blinded archive reservation.

Borrow 4.45 + 75k seconds and the 600 ms window from
[the prior plan](../harp-clock/plan.md). For k=0..4 and phase shifts
0, 10, 20, 30 seconds, take the centered half-open window and predict
the same waveform 75 s later after finishing the first window. Compare
with copies at 74 and 76 s. Use 200 kHz for DL68 and 320 kHz otherwise.
Round sample indices to nearest. For each window independently use
a fourth-order Butterworth 3–18 kHz bandpass, causal SOS zero state.
Score signed cosine similarity of filtered samples without lag search.
Subtract mean similarity at 74 and 76 from similarity at 75. Subtract
the mean of the three shifted-phase contrasts from phase zero per cycle.

Require mean net advantage at least 0.05 per date and strictly positive
after dropping that date's best cycle. This practical screen requires
visible coherence across all six dates. One miss retires this universal
rule. Report all cycles, date range and leave-one-device-out means.
Recompute from source with separate indexing and scalar sums. No
inference from treating cycles as independent. Replay with
`python3 -I experiments/harp-repeat/score.py DATA_DIR` on verified FLACs.

## 25 December, before scoring any archive recording

A synthetic 410-second file revealed an arithmetic mistake in the coverage
limit. The last control ends at 4.45 + 300 + 30 + 76 + 0.30 = 410.75 s.
Require 411 seconds instead of 410. All planned windows, comparisons,
dates and decision rules stay fixed.

## 25 December, additional overlap check before scoring

[OpenWhale detector check](../openwhale-click-coda-fastscan/detector_check.csv)
has six eight-second CINMS-B excerpts on the two DL68 dates, earliest
08:38:29 on April 15 and 09:15:33 on April 21 by filename. Our intervals
end at 00:14:22 and 00:36:52 respectively. Treat DL68 as shared dates
with separate windows. Report the four C dates with no known prior use
separately (the already planned DL68 omission). No change to scoring.

## 26 December 2026, correction after scoring

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2872#pullrequestreview-6507973142)
identified 13 CINMS-C clips in the same OpenWhale table. The previous
audit missed all four C dates. All six dates were used before, with
[separate recording windows](README.md#recording-split). The DL68
omission compares devices only. The scores, comparison and decision
rule are unchanged.
