# Does breaking the second pair hide false four-channel tracks?

Frozen before computing the new cells. Owner @antonakulov with OpenAI Codex.
This is an exploratory method audit on spent recordings. No training, reserved
encounter, caller, recipient, forecast time, behavior, response horizon or
translation claim. A false track here means an accepted track after deliberate
time misalignment. The same whale may be present at both times. We cannot
measure a different-whale error probability or identify direct arrivals.

[Parent #3125](https://github.com/DenisSergeevitch/whales2human/pull/3125)
broke C-D on these same 25 groups, [#2846](../../theories/failed/watkins-track-crosscheck.md)
tested ordinary-train continuity between pairs, [#3021](../../theories/failed/watkins-s63w-waveform-validation.md)
tested waveform ghosts on 23 of these groups after [#2952](../../theories/current/watkins-crosspulse-ghosts.md)
flagged one-sided collisions, and [#3138](../../theories/current/id-masterpeak.md)
tested fourth-channel corroboration on other tapes, whereas here excess
tracks with C-D preserved at identical marginal shifts would implicate
pair structure in the shifted null. A rival is common periodic interference,
echoes, signal density or an interaction of shifted detector windows and
reference choice. No assumption that two coherent signals are two animals.

## Population and checks

Use all non-development rows in manifest order from
[the parent tree](https://github.com/antonakulov/whales2human/tree/247799d6bc4c304267310b596bbdf82bbf53073d/experiments/watkins-joint4-tracker)
at 247799d6bc4c304267310b596bbdf82bbf53073d. SHA-256 pins:

- groups.txt: 9b6c9cf4ae3c4bf80cc2b2de9c5e6a24fe122a7954587372783efa8fac9df34d
- inputs.sha256: 385aa06055f66330d198774768c5ef4e47e89068bc5533b5f17c9247c8f491bd
- joint4_bench.py: 6c8ea1fc403b4cfd9cd84c6fdac10a6664ec16ab4cead7274b1e8ca9bc4076c0
- [separate.py](../watkins-masters/separate.py): ec58d41e1b9bf9a328899267af7490e900a733cf240cfea287735833fb031b88

[S63W](../../SOURCES.md#s63w-watkins-database), William A. Watkins and
colleagues, WHOI and New Bedford Whaling Museum, wmmsdb FLACs, personal
and academic use only. No redistribution. Keep every view together by
date, including possible repeated cuts. No master or annotation added.

| Date | Tape | Groups (inclusive suffixes) |
|---|---|---|
| 06-Aug-1972 | 72009 | f72009a-b |
| 20-Mar-1984 | 84016 | s84016a-b |
| 21-Mar-1984 | 84018 | s84018a-b |
| 15-Oct-1990 | 90043 | s90043a |
| 19-Oct-1990 | 90046 | s90046a-f |
| 22-Oct-1990 | 90065 | s90065a-g |
| 27-Apr-1995 | 95001 | s95001a-e |

Exclude the 14 development groups (02-Apr and 14-Oct-1990). No trust
selection. Already seen: parent results including the failed 1% ceiling,
prior studies above, durations and the different plan-only recount (which
restricted reference choice to A/B). Require exact unmasked reproduction of
the executable parent baseline and its C-short/D-long control: 1,274 and 16
tracks on 23 reused groups, 75 and 1 on the two 1972 groups. Abort on
missing or mismatched inputs, failed reproduction or nonpositive exposure.

## Frozen executable rules

Verify 100 file hashes. Read file order A,B,C,D, first channel as float64
times 32768, nominal 40000 Hz from sample zero, crop each group to its
shortest length N. No clock correction. Apply the parent band filter once,
then roll right modulo N. A and B always stay fixed. Run unshifted O plus
SS, SL, LS, LL (C first), S = 23.137 s = 925480 samples, L = 47.319 s =
1892760 samples. Thus each shifted channel has one of each offset per arm.
Use the complete parent joint4_v6 with no fixed reference or tuning. The
pinned executable resolves numerical details and ties. In particular:

1. Fourth-order Butterworth 2-15 kHz, forward/backward in 60 s chunks
   with 100 ms context, float32. Detect peaks of the 20-sample centered
   mean of sqrt(max(0, x[i]^2 - x[i-1] x[i+1])) with zero endpoints,
   height at least median + 6 (MAD + 1e-12) per disjoint 2 s block from
   zero including remainder, spacing >=3 ms. Use the first channel with
   highest median peak / median envelope across all four (empty scores
   zero). Remove reference peaks in any channel's hum blocks: >=18 peaks,
   >=30% having both neighbors within 0.15 ms of +/-p in the block for a
   common p on the NumPy arange grid 14 to 18 ms exclusive by 0.05 ms.
   Below ten remaining reference peaks return no tracks.
2. At each peak use [-1,3) ms Hann reference vs each other channel
   expanded by 60 ms each side (require start >=0 and end < N).
   GCC-PHAT: next fast FFT length for twice template plus twice lag,
   normalize other times conjugate reference by magnitude floored at
   1e-30 in band, zero outside, double positive frequencies, absolute
   inverse FFT scaled by FFT length / twice band-bin count. Take first
   4801 samples as float32, zero +/-0.15 ms around zero lag. Take top
   three local peaks per channel spaced >=0.8 ms, height >=max(0.060,
   median + 4 M), M = 1.4826 MAD + 1e-9 for that curve. Form all triples.
3. Retain triples with >=2 neighboring triples from other reference peaks
   within 1.5 s and 1.2 ms on each delay (count tuples, not unique times).
   Support = summed height H times min(6, 1 + neighbor count). In time
   order, retire tracks after gaps >3 s. Compare against componentwise
   medians of last five triples. Minimize maximum absolute delay error
   <=1.5 ms then maximize support. Traverse descending (support,H,delays)
   then active order, keep first tie. Otherwise start with best triple.
4. Merge gaps <15 ms within track by larger H + 0.25 A, keeping first
   ties, A = log1p(peak / (median remaining peak + 1e-9)). Reserve all
   tracks of >=4 peaks. In finish order rescue unassigned valid peaks in
   [first - 0.5,last + 0.5) s, nearest pre-rescue member 15 ms to 2.5 s
   away: each curve's maximum within +/-1.2 ms of its delay must reach
   0.050 and 3.5 M above median. Assign once.
5. Keep >=5 clicks. Rank by median H + 0.8 median summed coherence +
   0.25 median A, then longer, then earlier. Coherence uses up to 16
   equally spaced members (floor indices), sum across three channels of
   maximum absolute normalized waveform correlation in +/-1 ms windows
   searched +/-0.3 ms. Against union of already kept tracks mark clicks
   within 60 ms matching >=2 other-channel arrivals within 1.5 ms, or
   trailing by 10-60 ms with median delays within 2 ms on all axes.
   Reject if >=40% marked or <5 left, else strip marked clicks.

## Common exposure and decision

Run full groups unchanged. On **all five** outputs exclude whole tracks
whose closed first-to-last reference sample span intersects either seam
guard, including spans bridging a gap. Guard each of S mod N and L mod N
by 84000 samples on either side (2.1 s for detector blocks plus waveform
context), half-open [seam-84000,seam+84000), clipped to [0,N). Subtract
the union once from N for common exposed samples. No truncation or
relinking. This removes local seam tracks, not all possible indirect effects
on whole-record ranking. Also tabulate unmasked counts. Exposure is
recorded time after masking, including quiet and hum-screened windows.

Sum within date. Let D=(SS+LL)/2 and B=(SL+LS)/2 tracks per run. Divide
each by exposed hours (primary), and separately multiply by 100 and divide
by masked O (secondary, omit zero-O dates from this metric only and list
them). Give dates equal weight, report D, B and paired D-B, plus pooled
counts for context. For each metric take the two-sided percentile 95% CI
of the paired mean by enumerating all n^n ordered resamples of n dates
with replacement, inverse empirical CDF at 0.025 and 0.975. Dates may
share animals. Seven dates give limited precision.

Require primary mean >0 and lower CI >0 overall, plus positive primary
means both without 27-Apr-1995 (hum and longest duration) and separately
without 22-Oct-1990 (largest by group count). Reject the directional
prediction here if any condition fails. Report every leave-one-date-out
estimate and interval, also drop both named dates together and identify
the largest original-track date in this table. Secondary rates cannot
rescue failure. No absolute 1% gate in this contrast. Independently replay
from raw hashes and recordings and compare counts by group and condition.
Only new synchronized, independently localized overlapping sources could
validate actual cross-animal assignment errors.
