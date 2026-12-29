# Does a second hydrophone rescue a pulse when the first misses?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory instrument audit

Closest result [T-3589](../missed-alternates/README.md) shares every
AMAR700 interval here on 14 July 2023. A pulse added at a known time
that still misses on **both** phones, against the same background
without it, would defeat exclusion of that continuation by the old test.

I read the [parent counts](../missed-alternates/result.txt) and code,
checked file availability and counted designs by file before this plan.
Channel 4 recovered 44/68 weaker marks within 25 ms. All 68 hit the broad
channel 1 screen, as did all 223 covered deletions. The question in the
ten real gaps is conditional on **failing** that screen. None of the 223
calibrates this condition. I expect at least one joint miss even for an
exactly on-time insertion. The rival is that channel 4 rescues every such
insertion. This measures a detector's blind spots, with no listener,
caller identity, causal order, movement horizon or check on the progress
bar. The second endpoint and the retrospective beat preclude a forecast.

## One reused day, no split or fit

Use [S-AEON2](../../SOURCES.md#s-aeon2-aeon-14-july-2023), UNH and JASCO
(2025), [NOAA AEON](https://doi.org/10.25921/3xxc-dy12), citation requested,
no warranty, link only. Keep all four simultaneous receivers, excerpts,
[T-1681](../../theories/current/slow-groups.md) marks by @yesetsissenov,
S-AEON and S-AEONL together. No reserved panel. See the
[slow click guide](../../theories/current/slow-click-summary.md),
[#3580](https://github.com/DenisSergeevitch/whales2human/pull/3580)
on competing directions and [#3689](https://github.com/DenisSergeevitch/whales2human/pull/3689)
on losing a whole track. This test concerns individual midpoint decisions.
The [known faults](../../tools/known-faults.csv) include tilt, reversed
bearing, arbitrary zero, speed error and masking. Use bearing only as a
local label. An echo, competing peak or masked arrival may pass or fail,
and a transferred recording fragment includes its own background.

Use the [parent manifest and archive path](../missed-alternates/plan.md)
and [implementation](../missed-alternates/check.py) at 26b27237f9.
Verify the LF CSV SHA-256 there. Take all 30 natural gaps in 11 files.
For a small reference bank use only 102138Z, the file with most planted
queries. Check its full SHA-256. For other files take only byte ranges
from the public objects, bind each to its object generation, log hashes
of decoded cuts as a separate version before scoring and require them
for replay. Do not claim a whole-file hash for a range. Full-file replay
must verify parent digests too. Stop on missing data, changed versions
or a mismatch with the parent natural totals.

## Reconstruct the old screen

For each filename and integer bearing, sort seconds from sample zero.
Round times at 80000 Hz (nearest even throughout). Take tick gaps strictly
between 2.5 and 8 seconds, at least five. Beat is the median of those
strictly below 1.5 times their linear first quartile, back in seconds.
Use original seconds for ratios. Single gaps span 0.9–1.1 beats and long
ones 1.8–2.2 inclusive. Take all long gaps and all consecutive single
pairs (hide their middle). Flag two immediately preceding single gaps.
In sorted file and numeric bearing order, long then hidden within each
series, chronological within kind, consume one default_rng(13400) uniform
u in [0,1) per query. Control offset in beats is −(0.25+0.3u) below 0.5,
otherwise 0.25+0.3(u−0.5).

Channels 1 and 4 share the 16000 Hz sample grid, zero added offset or
drift. Independently cut around each endpoint and each midpoint and
shifted midpoint (also each hidden mark as needed). For center sample c
use [160 floor(c/160) − 40000, 160 floor(c/160) + 40000), truncated only
at file edges. This preserves the noise grid and leaves over 0.4 s for
filter settling outside the noise and search windows. Use normalized
float64 audio. Apply third-order 800–4500 Hz Butterworth SOS forward and
back, SciPy defaults. Divide centered 128-sample mean square by its
301-point median on every 160th sample from zero, repeated in blocks of
160, floor 1e-20, both filters reflect. Use first maximum in closed
windows, separately round center and half-width to samples. Both phones
need both endpoint peaks ≥4 within ±25 ms, and complete windows. Probe
within ±0.06 beat of midpoint and shifted center. Hit at ≥max(4, weaker
endpoint peak / 8) on that phone. Keep every natural channel 1 miss,
including any channel 4 hit. Report broad hits and shifted hits.

## Paired challenge

In 102138Z keep every covered hidden middle whose channel 1 peak within
±25 ms of the mark is below both endpoints. No selection on channel 4
recovery. Recount exact recoveries (hit and strongest peak within 400
samples of mark) there. Copy paired raw samples −800 through +800 around
each mark, preserving relative delay and amplitude. Multiply by a Tukey
window of length 1601, alpha 0.5 (flat within 25 ms). Exclude clipped
donors (absolute sample ≥0.999 on either phone). Add each pair separately
at the exact natural midpoint, both polarities at gain 0.5 (primary,
half pressure), also 1 and 0.25 for sensitivity. No peak alignment or
retiming. Reject mixtures reaching 0.999 in the inserted span on either
phone. Recompute the full local statistic, unchanged endpoint thresholds.
Compare with the untouched midpoint and the unchanged shifted window
in a separate raw cut without the injection. No gain tuning.

For each gap and gain give all trials, channel 1 misses, channel 4 broad
and exact recoveries among those misses and joint misses. An empty
conditional denominator gives no calibration. One joint miss suffices
to refute guaranteed rescue for that finite bank. Only if every donor
and polarity is usable and hits on at least one phone does that gap
exclude this **exact set of constructed mixtures**. Report separately
both preceding singles and dropping each target file, including the donor
file. Count no insertions as independent animals or confidence trials.
Dropping the day or the donor bank leaves no evidence. Independently
check decisions with explicit sums and medians. Reproduce from the root
with Python 3.12, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1:
`python -I experiments/quiet-midpoints/check.py AUDIO`.
