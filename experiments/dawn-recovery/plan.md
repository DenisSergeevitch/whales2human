# Will the same pulse trains disappear before sunrise?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory instrument check

Closest is [T-2802](../../discoveries/before-sunrise.md). We reuse its
very same [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
mornings at S3, S6 and S9, asking whether three fixed trains planted in
the recordings also disappear more just before sunrise than on **each**
side. That would give a way to lose crowded pieces without any whale
changing course. Published rates, noise means and corrections are known.
The [crowded result](../twilight/results/crowd-sides.txt) was post hoc.
[T-2599](../../theories/current/joint-silence.md) tracked actual pairs
on other instruments in overlapping Gulf seasons. Do not combine their
ends with these single-channel counts or infer two voices here. All dates,
all hydrophones, excerpt variants and tag views are development only.
No new split, reservation, forecast of an individual or progress check.
We can test masking downstream of the recorder, not sensitivity in pascals,
propagation, species, echoes, prior movement, hearing or response order.

## Data fixed before scoring

Use the three pinned T-2802 tables from main 1bdd5075a7. Take only the
second deployment at each station (S3 RH409, S6 RH402 **near** per
[plan 9](../twilight/plan-9.md), S9 RH407 dep02_s9_2). No S9 from 2020
([fault](../repeated-recordings.md)). Use the intersection of dates with
one of each nominal offset −2.1, −1.5, −0.6, −0.45, −0.3, −0.15, +0.75,
+1.35 hours from sunrise at each station. Looking only at coverage
gave 98 common mornings. Take sorted zero-based rows floor((2i+1)98/16),
i=0..7, to spread the limited reads. These are 2018-11-12, 11-26,
12-10 and 2019-01-02, 01-17, 01-30, 02-12, 02-26. Read −1.5, −0.3
and +0.75 h, the two inner sides and one central sample. No substitutions.

Reconstruct exactly the requested ranges of [sites.py](../twilight/sites.py),
[listen.py](../twilight/listen.py) and [piece.py](../twilight/piece.py):
same day-of-year sunrise formula with S3 (28.011, −89.675), S6
(28.389, −89.685), S9 (28.660, −88.830), UTC. Take the last FLAC
starting strictly before target by <3580 s. Read bytes 0..65535 and
2,500,001 bytes from floor(max(65536,min(file size−2500001,
file size × seconds into file / 3600))). Keep only the first 42 header
bytes with STREAMINFO marked last, decode concatenation with FFmpeg
mono f32le at 197368 Hz. Byte fraction can miss by minutes. Pin ranges
by SHA-256. Require exact agreement with the published seconds, sperm
count and both detector medians after rounding to two decimals.
Drop first floor(197368/5) samples as in the original. Require ≥4.5 s
left, finite, no absolute sample ≥1 before or after injection. Log
errors, omit a whole date on any missing or failed view. Fewer than six
complete dates makes this a feasibility check only.

## Fixed digital strength

At each station fix N to the ordinary median of all 98 × 8 published
3–15 kHz noise values in dB. This sets a known stress test near the
threshold, not an estimate of whale amplitude. Use one real-valued
Gaussian-windowed cosine, 10 kHz, centered at t=0, standard deviation
0.0001 s, sample indices −196..196. Set its amplitude so that by itself
centered at sample 98×100+49 in 200 blocks of zeros, the maximum
three-block mean in the lower detection band is 20 × 10^(N/10).
Test this level and −3, +3 and +9 dB in power, separately, same absolute
level across hours and dates of a station. The 24 centers are at
0.25 + j/6 seconds (j=0..23, nearest sample) after trimming, three
interleaved 2 Hz trains distinguished by j modulo 3. Use identical
positive polarity. No attempt to model distinct animals or natural clicks.

Apply the original detector to the whole trimmed piece each time.
Fourth-order Butterworth bandpasses (SciPy SOS, causal, zero initial
state) at 3–15 and 25–80 kHz. Average squared outputs in nonoverlapping
98-sample blocks, dropping remainders. Lower band three-block centered
mean with zero padding must peak at ≥20 times its unsmoothed band median
(SciPy find_peaks distance 120 blocks). Within ±3 blocks the unsmoothed
maximum divided by its own band median must be strictly higher in the
lower than the upper band. Match accepted block centers (98k+49) within
2 ms of a plant. Count a recovery only without an accepted match in
the unmodified track. Report those sham coincidences separately. Count
a crowded recovery if ≥17 of 24 survive (>4/s over four seconds), also
report all three trains recovering ≥6 of 8 each. Never treat pulses or
stations as independent dates.

Primary score per date is the fraction of the nine station × level
cases (−3, 0, +3) with crowded recovery at −0.3 h minus that at each
side separately. Report mean and central 95% percentile intervals over
20,000 draws of entire dates with replacement (NumPy default_rng seed
2802, one shared index matrix), leave one date and one station out.
A reproducible loss for this panel requires both upper limits <0 and
both differences negative after each deletion. Otherwise unresolved
unless both lower limits ≥0 (opposite). An illustrative 8/8 strict
losses could meet this rule, but rare effects cannot be excluded. No
claim of equivalence or absent listener response. +9 dB is a positive
control, flag <90% pulse recovery overall. Show each date and station
including misses. Check by counting accepted times independently.

For context, score the isolated 0 dB probe at its calibration phase on
all 98 days × eight offsets using just the published median gate
(noise ≤ N). Show pass counts per station and offset, with |noise−N|
≤0.01 dB flagged for rounding. This ignores peak competition and the
upper band. It cannot replace waveform replay. If actual files cannot
be verified, keep this comparison local. No raw audio redistributed.
Replay from the root with python3 -I experiments/dawn-recovery/run.py
and a private cache directory as argument.
