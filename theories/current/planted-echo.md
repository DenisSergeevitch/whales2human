# The ground reader gains more when the inserted early echo is stronger

2 January 2027 · T-5902 · @weals-theater with OpenAI Codex · Exploratory calibration

**The extra gain is 7.32 percentage points in round one and 5.79
in round two.** Both pass the planned comparison. Much of the
difference comes from the click-only reader losing whole calls as
the echo gets stronger.

[@Tenischev’s #5722](../../discoveries/coda-catalogue.md) inserted
synthetic calls into recordings from the Gulf of Mexico and Pacific
Islands. The program that also uses the early return found more of
them than one based on the click alone. Both the classifier and
its threshold differ. An advantage in aggregate cannot tell whether
the **strength** of that return matters. The public simulation varied
this setting. We used its published seeds to replay that part of
the planting experiment.

## The comparison

The early copy follows the click by 2.5–13 ms. Split its attenuation
at the midpoint of the simulated 8–18 dB range. **Strong** means
at most 13 dB below the click. A hit requires recovering the whole
planted row at the method's limit of ten hunting finds per hour.
Compare strong and weak placements in the same piece of sound,
then average first within recordings and then equally over recordings.

| Round | Plants / files | Echo | Click reader | Ground reader | Advantage |
| --- | ---: | --- | ---: | ---: | ---: |
| 1 | 2,441 / 142 | Weak | 29.12% | 30.24% | +1.12 points |
| 1 | same | Strong | 23.40% | 31.83% | +8.43 points |
| 2 | 2,481 / 135 | Weak | 22.64% | 25.03% | +2.39 points |
| 2 | same | Strong | 19.17% | 27.34% | +8.18 points |

The change in advantage has 95% file intervals of **+4.23 to
+10.70** and **+2.76 to +8.83** points. Omitting any single file
leaves at least +6.50 and +5.33. Thresholds stay fixed throughout.
In round one alone, the ground reader gains 1.59 points between
echo groups and the click reader loses 5.72.

This is a feature of the paired simulation. The rounds share 82
files and some sound. In the Pacific Islands alone round one gave
+2.24 points with an interval crossing zero. Splitting on the
later simulated copy at 30–450 ms instead gave −3.42 and −1.80
points. The combined method against the click reader gave +6.10
and +6.64 on the original early split. [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)
found hunting finds can change on transfer. These comparisons
cannot validate real paths, species, callers or genuine endings.

## Why the settings can be compared

The [published scripts](../../experiments/coda-catalogue/finder-test/hide3.py)
generate 14 calls per piece. Repeating the simulation gives the
reported number of clicks and requested level to .001 dB on all
6,678 placements. The later logged draws check the intervening
[echo draws](../../experiments/coda-catalogue/finder-test/hide2.py).
There is no such check after the 14th placement, so we drop each
last one. We allow the donor start selection to use either zero or
one integer draw. Excluding 30 placements with conflicting possible
echo settings leaves 6,171 assignments before the level and pairing
screens. Two implementations agree on all four echo settings for
each retained assignment. The six published recovery percentages
also reproduce.

**Limits.** The simulation replay assumes ordinary integer choices,
no extra rejected draws and the placement draw described in the
[plan](../../experiments/planted-echo/plan.md). The unreleased donor
pools and rendered insertions cannot be checked directly. A later
sensitivity excluded all 28 pieces with any ambiguous placement.
The increases were +6.60 and +6.10 points. A stronger test would
change only early attenuation in otherwise identical insertions,
save the actual settings and assess performance on new backgrounds.

## Reproduce

[Program](../../experiments/planted-echo/analysis.py) ·
[All contrasts, controls and thresholds](../../experiments/planted-echo/result.txt).
Run `python3 -I experiments/planted-echo/analysis.py` with Python
3.12 and NumPy 2.3.5 from the repository root. The first test run
stopped at a redundant arithmetic cross-check missing a subtraction.
Fixing that check gave agreement with the paired calculation. No
scoring or selection change.

Reused #5722 aggregates and trial exports for
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) from
BOEM, Cornell and WHOI via NOAA NCEI, [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
from NOAA PIFSC (CC0), and timings from [S01](../../SOURCES.md#s01-dominica-dialogues),
Sharma, Gero and colleagues, CETI and DSWP. No audio or source rows
republished.
