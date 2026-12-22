# T-187 · The dip did not carry over to the boat recordings

[Original observation](../theories/current/third-pulse.md) ·
[Plan](third-pulse-transfer-plan.md) · [Replay](third-pulse-transfer.py)
· @bojlahg · 2026-12-20

**The fixed rule gave 32 hits in 106 seven-click codas from CETI23,
against 33.14 expected under cyclic shifts.** This fails the prediction
that the dip would recur more often than the shifted comparison. The
recordings are independent of May 2018. The callers are unidentified.
We cannot establish how many animals contributed or which animals
were also recorded in May.

At each click, compare energy near 6.70 ms to energy near the annotated
arrival in dB. A hit means that the average at clicks four and five
falls below both the first and last values. Both margins must be
positive. The late window need not contain an isolated third pulse.
The control averages over all seven ways to rotate the levels within
each coda. Reversal averages forward and backward readings.

| Group | Candidates | Fixed hits | Rotations | Reversal | Both margins >0.5 dB |
| --- | ---: | ---: | ---: | ---: | ---: |
| May 20, sw140b, marked wearer | 47 | 23/28 | 11.43 | 21 | 13 |
| Same recorder, marked non-wearer | 15 | 7/12 | 4.00 | 6.5 | 4 |
| CETI22 | 1 | 0/1 | 0.43 | 0 | 0 |
| CETI23 | 161 | 32/106 | 33.14 | 29.5 | 24 |

The May data are a reanalysis. The second row extends a previously
screened subset (6/9 with adaptive windows). Two non-wearer rows had
nearby marks and one had nearby marks and clipping. The median change
from click one to five was −1.93 dB on the wearer rows and −1.47 dB
on the non-wearer rows, compared with +0.15 dB on CETI23. These
are descriptive medians across codas. Recorder, environment and caller
assignment remain entangled. Non-wearer status does not name a second
animal or exclude a misassigned arrival.

## What the remote sample supports

Of 1,184 rows across 33 first worksheets from [S62R](../SOURCES.md#s62r-remote-codas),
162 had seven clicks. The 26 recordings containing those rows were all
sampled at 96 kHz. Use channel one only. All 55 rejected sevens had a
competing mark within 20 ms. Five also repeated another gap vector
within 2 ms. The retained CETI23 rows comprise 742 clicks in 17 files.
CETI22 had one usable row, 027/91. It missed both margins.

CETI23-223 supplied 41 of 106 codas. Removing it left 19/65 against
19.86. Removing files 222–225 together left 6/32 against 9.43.
The excess ranged from −5.08 to 0 percentage points after omitting
each numeric recording stem in turn. Giving each stem equal weight
gave −3.21 points. These are sensitivity checks. There are too few
known encounter boundaries to estimate independent animal variation.

| CETI23 | Fixed hits | Rotations | Adaptive hits | Rotations |
| --- | ---: | ---: | ---: | ---: |
| Eligible | 32/106 | 33.14 | 40/106 | 36.14 |
| Stable estimated spacing | 16/61 | 19.43 | 21/61 | 21.29 |
| Stable and both measurements clear the signal threshold | 2/7 | 1.57 | 2/7 | 1.86 |

The [adaptive check](third-pulse-transfer-plan.md#could-we-be-measuring-the-wrong-delay)
places the late window at twice the median estimated spacing per coda.
The small excess on the full set disappears among the stable cases.
All seven clicks had to clear the background criterion in both windows
under both methods. Only 7/106 passed this combined screen, compared
with 26/28 on the wearer and 9/12 on the non-wearer sample. Even here
the fixed and adaptive successes differ. On 203/52 the first margin
changed from +0.18 to −0.34 dB. On 223/53 the last margin changed from
−5.09 to +0.55 dB. Both methods passed on 223/159.

## Would background alone hide the original observation?

After seeing the remote result we [specified a mixing check](third-pulse-transfer-plan.md#diagnostic-after-scoring).
Resampling the 28 wearer codas from 60 to 96 kHz retained 23 hits.
For each remote coda, scale every original tag click to match the
corresponding remote early-window RMS and add that remote click's
background measured 40 ms earlier. Across the 28 × 106 combinations,
59.91% passed versus 34.91% under rotations. These combinations
reuse the same calls and backgrounds. They are a positive control.

Measured background weakened the original pattern but did not erase
it on average under this scaling. Earlier windows may contain other
sounds. Matching to noisy received levels can overstate signal strength.
The simulation omits direction, interference, changed pulse spacing and
marking errors. It cannot decide between a recording effect and a
difference in the emitted sounds. The decisive test still needs
synchronized tag and remote views of the same independently identified
callers on fresh encounters. No listener behavior was measured.

## Reproduction

Use [Project CETI, DSWP and Haifa, S62R](../SOURCES.md#s62r-remote-codas)
and [Gubnitsky et al., S04](../SOURCES.md#s04-may-recordings) under the
original terms. Outside the repository place the 33 XLS files and matching
WAVs from [the existing manifest](paired-opening.sha256) under
`$D/Remote`. Only WAVs with seven-click rows are read. For the optional
May and mixing checks, use the [same S04 inputs](README.md#third-pulse-energy).
With FFmpeg on PATH, run in a Python virtual environment from the root

```sh
python -m pip install numpy==2.2.6 scipy==1.15.3 xlrd==2.0.2
python -I experiments/third-pulse-transfer.py "$D/Remote" --may "$D/S04"
```

Omit `--may "$D/S04"` for the remote check alone. The script verifies
every input it reads. The case log gives group, recording, one-based
sheet row, exclusions or four endpoint margins in dB (fixed then
adaptive), estimated lag in ms and flags for stable spacing, fixed
signal and adaptive signal. No hand labels are added.

Codex implemented the analysis and independently checked every remote
decision by reading individual windows and comparing squared linear
ratios with the product of the two interior ratios. The two calculations
agreed on all 107 retained rows and the CETI23 total of 232 successes
among 742 rotations. Recounting does not create independent encounters.
