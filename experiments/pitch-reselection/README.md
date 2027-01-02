# Replay a planted change in pitch on continuous records

[T-4008 audit](../../theories/failed/pitch-reselection.md) ·
[Plan](plan.md) · [First run](output.txt) · [Follow-up question](background.md)
· [Second calculation](check.txt)

From the repository root with Python ≥3.11, NumPy and SciPy
(tested with 3.12.13, 2.3.5 and 1.17.0), run

~~~sh
python3 -I experiments/pitch-reselection/audit.py DATA
python3 -I experiments/pitch-reselection/check.py DATA
~~~

Both commands verify the inputs offline. Allow for rounding in the
last printed digits. There is no random sampling or manual selection.
Expect 1,048 actual, 1,032 earlier and 292 disjoint cases, the last
unchanged after all eight phase interventions. The direct fit checks
use absolute tolerance 1e−8. The second program should reproduce the
eight turnover rows and gains and give .0418912 and .0263342 for the
two background terms. The first takes longer because it fits the
controls and deletion tests too.

## Data and coverage

Put these files under DATA, outside the checkout. Use the
[SHA-256 manifest](../same-call/inputs.sha256). All dates were
used in [#4008](https://github.com/DenisSergeevitch/whales2human/pull/4008).
Both sources rely on Dominica Sperm Whale Project fieldwork.

- S06/ contains each tag below followed by `prh10.mat`.
  Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
  Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen,
  [S06](../../SOURCES.md#s06-depth-and-posture), 2024,
  [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0.
  Use corrected pitch and depth from [the reader](../../tools/s06.md)
  including @sergey-nechaev's [posture repair](../../discoveries/drifting-posture.md)
  and @yesetsissenov's [wear bounds](../../SOURCES.md#s1821w-wear-estimates).
- S19A/dswp-2014-2016-retagged-maor-2025.csv gives Tag, TsTo and Focal.
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant,
  [S19A](../../SOURCES.md#s19a-retagged-deployment), 2026,
  revision aab40e2. Separate dataset terms unclear. Link only.
  No click rows or sensor traces included here.

The year and day of year in each tag define the date. Keep every other
view with its date, and all dates with the same group number together.
The interval is the inward-trimmed wear screen in seconds, end excluded,
before the [additional file, fault and calibration cuts](plan.md).
The final column is a sensitivity check on the same recordings.

| Tag | Group | Wear screen | Actual | 30 s earlier | Disjoint | Actual after d=.5, φ=0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw14_106a | 0 | 9955–29970 | 12 | 12 | 4 | 12 |
| sw14_114b | 1 | 30–23309 | 15 | 11 | 3 | 14 |
| sw15_100b | 1 | 30–33887 | 77 | 71 | 20 | 76 |
| sw16_133a | 1 | 30–22192 | 12 | 12 | 6 | 12 |
| sw14_119a | 2 | 727–33333 | 23 | 25 | 6 | 23 |
| sw15_091b | 2 | 5403–29470 | 50 | 45 | 16 | 50 |
| sw15_097a | 2 | 30–23030 | 20 | 17 | 4 | 20 |
| sw15_061b | 3 | 30–26708 | 423 | 449 | 110 | 429 |
| sw15_078a | 4 | 30–35508 | 67 | 60 | 20 | 69 |
| sw15_085a | 4 | 30–34123 | 110 | 100 | 38 | 110 |
| sw15_090b | 4 | 30–32393 | 177 | 168 | 45 | 178 |
| sw16_103a | 5 | 30–22088 | 62 | 62 | 20 | 64 |

Of 3,933 rows, 2,955 were on these views, 1,900 labelled other,
1,393 unique after the previous-second screen. Coverage excluded
34 actual and 33 earlier windows. Prior movement excluded another
311 and 328 respectively. All dates qualified. The greedy rule then
skipped 756 overlapping opportunities. No date was held back for
future confirmation.

## What to compare

[audit.py](audit.py) caches anchors, sensor calibration and coverage
because the interventions change only finite values of pitch. It adds
waves to the continuous traces, fits all 24 frequencies again, checks
eligibility, rebuilds both panels and refits by group. The early
placement can itself include an earlier plant. The comparison with a
fixed panel changes outcomes while using the original frequencies
and scales. The intermediate comparison keeps the same IDs but
recomputes histories, frequencies, scales and outcomes.

In [output.txt](output.txt) quadrants 0–3 are multiples of π/2.
Only gains are in percent except the lines labelled “omit gains”,
which are fractions. “C ideal background cross sum total” gives C(a),
C(b), the interaction, C(a)+C(b) from opposite signs, and C(a+b).
The two date breakdowns are disjoint and then all reselected marks
for d=.5, φ=0, with H, M and J losses in that order. “in out freq”
counts newly accepted, dropped, and common marks changing frequency.

[check.py](check.py) shares the pinned reader and coverage-qualified
anchors. It removes the fitted line first and chooses the frequency
explaining the most remaining energy by orthogonal projection. It
selects disjoint marks again, constructs the shift via sine and cosine,
and fits all targets together with an explicit unpenalized intercept,
penalty rows and pivoted QR. Compare [its output](check.txt) to the
first program's normal equations, which also have a real-coordinate
least squares check. Omission −1 means all groups. The independent
reconstruction covers the eight resets and disjoint loss decomposition.
It shares the source join and does not repeat the additive controls.
