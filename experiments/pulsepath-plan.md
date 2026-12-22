# Can a transfer measured on one click carry to the next across two receivers?

@weals-theater with OpenAI Codex, 2026-12-21. Exploratory measurement test on reused material.

## Question

Can a short, stationary linear relationship between two recording paths
account for paired pulses within a single marked row? If clicks came through
two fixed filters from a common input, convolving A1 with B2 and A2 with B1
would give the same result up to independent timing origins. Truncation,
noise, clipping, orientation and motion can break this relation even for
one source. A repeating waveform can mimic it despite a wrong link.

Reuse [S04](../SOURCES.md#s04-may-recordings), [T-202](../theories/failed/sensor-shape.md)
and the paired sample from [#753](https://github.com/DenisSergeevitch/whales2human/pull/753).
The pulse, spectral distance, timing links, eligibility counts and earlier
results are known. No cross-convolution or transfer scores inspected.
Use the seven files in sensor-shape.sha256. Convert marks to nearest
60 kHz samples. Link equal lengths at least four with every gap agreeing
to 2 ms, unique each way. Require at least four unique links per file
pair and onset lag within 15 ms of the other links' median. Remove positions
with another mark within 10 ms on either side or lacking a 20 ms margin on
either receiver. Center each 121-sample window on the strongest absolute
departure from local mean within 2 ms of its mark. Demean the cut. Keep rows
with at least three surviving positions. Score consecutive survivors, so
a lost mark can lengthen a step. This is retrospective, with timing links
selected from complete rows and no claim of a real-time forecast.

## Four tests

1. **H1, waveform consistency.** Take maximum absolute normalized full-energy
   correlation of cross-convolutions over ±15 samples. Require a mean ≥.75
   and ≥.03 gain over both pairing A with B one index later cyclically in
   each row and using uncrossed products A1 with B1 vs A2 with B2.
2. **H2, broadband gain.** Predict the next B minus A level (20 log10 of
   window norm) by the previous difference. Require 10% lower mean absolute
   error than both zero and median of all positions in other retained rows
   from the same file pair. A constant receiver imbalance might suffice.
3. **H3, polarity.** Predict whether the next two strongest signed samples
   (one per receiver, largest absolute value in each demeaned cut) agree
   in sign by repeating that binary relation. Require 70% accuracy and
   ≥10 percentage points above both independent fair signs and the more
   frequent relation on other rows (tie selects agreement).
4. **H4, spectral tilt.** Use the dB ratio of total power at 8–16 vs 2–8 kHz
   in a 600-point Hann-tapered periodogram (upper edges excluded, no smoothing).
   Estimate the next inter-receiver tilt difference as the previous one.
   Require 10% lower absolute error than zero and the median difference on
   other rows, and beat reusing B's last tilt to predict B's next.

Average steps per row then rows equally. Require at least four scored rows
in each of a15/b19 and a16/b21, passes only if the gates hold separately in both.
Show individual rows, omit-one-row ranges and screen again excluding near
full scale (≥.999 times 32768 within 3 ms) and weak pulses (peak <5 × SD
from 20 to 5 ms before mark) on either receiver. No alternate screen rescues a
miss. Independently recount. One day, two windows, no independent encounter,
verified caller, direct arrival, hearing, behavior or meaning.
