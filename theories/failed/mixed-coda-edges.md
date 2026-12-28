# T-2909 · In 91 interruptions, 1,158 of 1,209 clicks found but only ten stereo pairs fully recovered

**The stereo rule finds both labelled spans in 10/91 constructed interruptions. The magnitude rule gets 11/91 from the same peaks.**

A click can be easy to find while the sequence it belongs to is hard to
recover. We took all marked patches from 14 of the 20 clips used in
[#2587](https://github.com/DenisSergeevitch/whales2human/pull/2587).
Five have a different rate or channel count and clip 912 lacks room
before the first mark. We preserved the within-file rhythm and started B
halfway through A. Outside the selected waveforms the stream is silent.
The two isolated first pulses are handed to both classifiers. This
favorable calibration would require separate evidence in the field.

There are 56 cross-file pairs closer than the 18 ms separation rule.
All 1,158 reported peaks match a planted center within 5 ms, with 51
unmatched centers. The stereo picker proposes 167 spans and gets 43
right. The magnitude picker proposes 173 and gets 58. Requiring both
files right leaves ten and eleven successes respectively with none
shared (post-score observation). Exchanging the predicted file labels
gives zero full recoveries for both methods. The stereo difference spans
−9 to +4 when one file is removed, so the proposed advantage fails.

With B 100 ms later, the counts are 11 vs 17. Reducing B to a quarter
of A's amplitude in interruptions gives 8 vs 5. Duplicating channel one
gives 0 vs 11. Neither rule recovers a single simultaneous-start pair.
This last failure is structural. Two first peaks within 5 ms of the same
time must be ≤480 samples apart, yet the detector requires 864 and
each peak gets one label. A better classifier alone cannot fix this.

Pairs share files, the marks are automatic and the simulated streams
lack continuous noise. The templates can match their own first pulse.
Neither natural overlap prevalence nor whale identity is measured.

## Scope and checks

A separate implementation from the written method reproduced the five panels and omissions. Explicitly settling identical-channel ties in favor of A after review left every output unchanged.

Test a decoder that can give one arrival to two sources on separately verified overlaps.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2909](https://github.com/DenisSergeevitch/whales2human/pull/2909). [Plan](../../experiments/mixed-coda-edges/plan.md) · [Replay and credits](../../experiments/mixed-coda-edges/README.md) · [All counts](../../experiments/mixed-coda-edges/result.txt).
