# How many marks would have to be bottom echoes?

[W03 result](../../discoveries/paired-starts.md#could-the-bottom-hide-click-two) ·
[First plan](plan.md) · [Follow-ups](follow-up.md) · exploratory, one reused day

The [first plan](https://github.com/ormeilu/whales2human/blob/255928817e7f104970c4d22cb295cd2a53461e38/experiments/w03-bottom/plan.md)
predates scoring. We recorded the first brackets before coupling the
paths, then tried the two vertical examples after seeing which paths
the relaxed test allowed. All calculations preceded the draft
[#4361](https://github.com/DenisSergeevitch/whales2human/pull/4361).

## Replay

Save Sharma et al.'s [S01 dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
outside the checkout. See the [ledger](../../SOURCES.md#s01-dominica-dialogues)
for Gero and DSWP's collection and annotation, versions and Zenodo CC BY 4.0
copy. Both commands check its SHA-256. We reuse the [published ceilings](../w03-surface/README.md)
from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2. No
pressure download or manual marking. Tested with Python 3.14 and
z3-solver 5.5.0.0 for the first command, standard library for the second.

```sh
python3 -I experiments/w03-bottom/score.py /path/to/sperm-whale-dialogues.csv
python3 -I experiments/w03-bottom/check.py /path/to/sperm-whale-dialogues.csv
```

Expect 2/2 scored. Counts below are minima out of ten picks, primary / wider
surface allowance. “Fixed” keeps all labels and ordinals. “Ordered” can
change membership but preserves mark order in each source. “Free” allows
even a late reflection marked after the next click. An asterisk in the
output identifies a bottom pick. The example returned by Z3 can vary.

| S01 | Assignment | First lower bound | Coupled lower bound | Horizontal example | Best physical example |
| --- | --- | ---: | ---: | ---: | ---: |
| 1784/1785 | fixed | 1 / 1 | 1 / 1 | 1 | 1 / 1 |
| 1784/1785 | ordered or free | 0 / 0 | 0 / 0 | 0 | 0 / 0 |
| 1917/1918 | fixed | 3 / 3 | 5 / 5 | 5 | 5 / 5 |
| 1917/1918 | ordered | 3 / 2 | 3 / 2 | 5 | 3 / 2 |
| 1917/1918 | free | 2 / 2 | 2 / 2 | 2 | 2 / 2 |

## Why the bounds meet

For an emission gap g and arrival gap t, the change in path length is
at most 10g + 10t in metres for times in seconds. This holds for the
bottom image too, since reflection across a fixed plane preserves speed.
Thus c|t−g| ≤ 10(g+t), or 72/73 ≤ t/g ≤ 73/72 throughout the speed range.
The wave from A2 can reach the moving recorder directly no later than
via B if B travels below sound speed between receipt and emission.
The necessary test includes ties. It permits arbitrary surface excess
within the measured ceiling and initially any nonnegative bottom delay.
The follow-up requires each direct and bottom gap to fit the **same**
emission gap even across changes of path. Neither relaxation alone proves
that one geometry works.

For a separate exclusion check, [check.py](check.py) reads the original
timestamps in nanoseconds. At 1917/1918 direct A2 must be at or before
141 ms with fixed labels. Even the wider surface bound cannot get A1
early enough for a 200 ms emitted gap, or A2 early enough for B1.
From A2 to any later bottom pick the direct span is at most (73/72)²
times the bottom span. Bound the direct time of the previous bottom
pick this way, then add at most 73/72 times the next maximum emission
gap. The closest comparison is A5. With A2 and A4 picked on the bottom
path, the longest possible bottom span between them is
668.475 − 254.4916 + 4 = 417.9834 ms. This puts direct A5 at or before
141 + 417.9834 × (73/72)² + 200 × 73/72 < 773.453 ms. A direct or surface
pick requires at least 805.7833 − 2 − 30.011 = 773.7723 ms even under
the wider allowance. This independently forces all five. At 1784/1785
the A2 margin alone forces one.

For free assignment the checker excludes all 252 zero-bottom partitions
and all 12,600 single-bottom placements (10 choices of emission × 10
choices of mark × 126 assignments of the rest). Within each train the
other marks cannot cross because 100 × 72/73 ms exceeds even 30.011 + 4 ms.
For ordered membership it rejects 252, 2,520 and 11,340 allocations
for zero, one and two bottom picks respectively, testing two only at
the primary ceiling. It uses outward-rounded direct gap bounds without
the shape ratio, so rejection still suffices.

## Constructive check

Every reported upper bound uses a single layout per excerpt. At relative
speed zero in a group moving sideways at 1 m/s, a wave of speed
√(1500²+1) m/s travels an initial image distance L in L/1500 seconds.
The code reconstructs emissions, verifies the moving endpoint by squared
distance and checks all gaps, errors, ranks and strict receipt slack
using fractions. Floor depths printed in metres are illustrative.

The first horizontal search left 3–5 fixed on 1917/1918. The coupled
constraint closed that interval. In the free example A1 and A3 use
bottom returns about 482 ms late, A2 takes rank 1, and A3 takes rank 9
after A5. The ordered diagnostic initially left 3–5 (2–5 wider).
The [two post hoc constructions](follow-up.md) close those intervals.
With the recorder 12 m deep and floor at 126 m, A1–3 take bottom paths
and A4 takes a surface path. A2 arrives at B 0.5084 ms before B starts.
At 21 m, allowed only under the wider ceiling, the bottom is at 150 m.
B is now below A. A1 and B2 use the bottom, A4 and A5 the surface.
Subtracting the full 36 ms from A to B leaves 43.4916 ms before B starts.
Neither slack is an estimate or a maximum. Depth ceilings alone do not
establish the actual depth trajectory, seabed, detectability or caller
identity. A known direct peak or a measured bottom could rule out a fit.
