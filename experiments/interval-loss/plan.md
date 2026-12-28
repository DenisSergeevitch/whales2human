# At which step does a planted interval disappear?

@eugeneasib with OpenAI Codex · exploratory instrument check. On these same five minutes [T-3600](../audible-listeners/README.md) found peaks near 95–98% of marks but unique triples for only 2.5–4.4% of queries at 17 ms. [T-3569](../../theories/current/spectrum-views.md) tested spectral support. [#3846](https://github.com/DenisSergeevitch/whales2human/pull/3846) removed intended delays from S09 lists and [#3805](https://github.com/DenisSergeevitch/whales2human/pull/3805) checked ranks of planted endings. Here we insert a known path **before** peak detection and separate missing peaks, incompatible delays and competing paths. Earlier counts seen, no insertion scores seen.

## Material and construction

Use [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture), vertical deployment 1 on 13 April 2018, files 001, 005, 009, 013 and 017. Verify all five against [vertical.sha256](../vertical.sha256) rows 1, 5, 9, 13 and 17 at 201be8534aa2094f9a4818a552efc3858b634100. Require 60 s, 288 kHz, five channels, signed 16-bit PCM. Test channels 4 and 5 separately, one-based. Known reference times replace the reference and witness screen, isolating the hidden-channel stage. No tag movement fields, fitted parameters, independent dates or animal outcomes. Source, hearing and range are unknown.

Follow [T-3600](../audible-listeners/audit.py). Divide by 32768, resample with SciPy resample_poly(1,3) defaults to 96 kHz. Add signals to this float stream without requantization. Filter each full minute with fourth-order Butterworth 15–35 kHz, sosfiltfilt. Power is the 24-sample running mean square (uniform_filter1d). Let P be the median of the 120 consecutive half-second median powers on the untouched channel in that file. Within seconds 1 through 58 inclusive the reference times are second start plus 0.20, 0.35 and 0.55 s. For each query record pre-insertion median power in its first half-second, labeling the lowest 29 quieter, ties earlier first.

Pulse at integer offsets j from −48 to 48 is cos(2π·22000·j/96000) exp(−0.5(j/8)²), zero elsewhere. Normalize its amplitude so the maximum filtered running power when alone in 4096 zeros at index 2048 is qP. Use q = 12 and 80, bracketing the detector threshold. Insert all 58 triples together per condition. The intended offsets in samples are (−672, −648, −624), spanning 48 samples. A rival has (+576, +576, +576). For each q test intended only, both at equal scale and rival only. Also score untouched sound. No choices based on target peaks.

## Loss accounting

For each resulting minute divide power by the linear interpolation of its own half-second medians at sample centres 24000 + 48000·i with constant tails. Require positive medians. Use scipy.signal.find_peaks with height ≥20 and distance 960, excluding samples <4800 from either file boundary or <288 from an integer second. Enumerate one peak per reference within ±1632 samples with signed-delay span ≤57 samples. Accept only a unique assignment.

A detected peak represents its intended mark if within ±24 samples of its centre. This is timing agreement, not proof that the inserted sound caused that peak. For intended-present triples count the first applicable outcome:

1. Any intended peak missing.
2. All present but the corresponding delays fail the span rule.
3. The correct assignment survives alongside another.
4. Unique correct assignment.

Separately report wrong unique choices at any step and any unique choice on both absent controls. First supply exact peaks by replacing detections in the three ±24 windows with the centres, filling gaps and keeping other peaks. Then reveal the path by retaining only the intended assignment. Require four counts to sum to all queries, the first three to sum to total misses, and full recovery with both hints. Check the delay enumeration independently by direct absolute peak triples, including synthetic radius and span boundaries.

## Decision

Primary arm is q = 80, intended only. Expect steps 2 and 3 combined to exceed step 1 in share of all queries, equally weighting minutes, on **each** channel and after every single-minute omission. Otherwise withhold that explanation. Report the decomposition, wrong choices and hint recoveries by minute and background stratum. Other arms test sensitivity to weak marks and competition. This controlled contrast cannot apportion the original natural failures. A field test needs independently traced arrivals.

Replay from the repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 using `python -I experiments/interval-loss/check.py WAV_DIR`.
