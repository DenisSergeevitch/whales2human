# One direction fits three sideways signs on 62 of 70 Blake recordings

2 January 2027 · [#5889](https://github.com/DenisSergeevitch/whales2human/pull/5889)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/5433b7825271b3a3fba3fae885ca990e49ac19c0)
· [Code](../../experiments/three-course-signs/analysis.py) · [Results](../../experiments/three-course-signs/result.txt)

**With each night counted once, the fit rate was 86.39%.**
Assign the same number of plus signs at random to the very same
bearings and it was 78.14%. Independent signs give 75%. Thus even
after accounting for how often tracks turn the same way in the
recorder's frame, which sign goes to which bearing matters in this
sample. Choosing the first available trio instead of the one with
strongest minimum speed reduced the advantage over the first control
from 8.25 to 2.80 percentage points.

## Why three at once

A bottom recorder measures the sideways component of movement from
each track's bearing. Two nonparallel projection lines can always
be explained by one velocity, however conflicting the two numbers
may look. For three, even the **signs** can disagree with every
common direction.

Give each bearing a sideways arrow. Reverse it for a negative speed.
One direction fits all three signs if it makes an acute angle with
each arrow, so all three arrows must fit in an open semicircle.
The margin is half the amount by which the largest circular gap
exceeds 180°. A common compass offset or a mirror image preserves
that test. We also swept the cells between the six sign boundaries
and, after scoring, checked the linear dependence of the three
projections. The checks agreed.

In window 16 of the file starting at 03:59:58 UTC on 15 April 2020,
tracks 0, 2, 3 have speeds −.774, +.213 and −1.606 m/s.
Their margin is **−21.77°**. No single direction has all three signs.
In window 5 of the 15 June file starting at 23:39:58, tracks 0, 2, 4
give +82.12°. All three signs are negative. The control that fixes
the number of positive signs keeps this easy fit.

## What survived

| One trio per file | Files | Nights | Compatible | Same plus count | Independent |
|---|---:|---:|---:|---:|---:|
| Main, 868 m | 70 | 9 | 86.39% | 78.14% | 75% |
| Require margin above 5° | 70 | 9 | 77.09% | 73.14% | 67.94% |
| All three speeds at least .5 m/s in magnitude | 54 | 8 | 91.14% | 80.12% | 75% |
| Earliest eligible instead | 70 | 9 | 79.20% | 76.39% | 75% |
| Lander at 900 m | 64 | 10 | 87.02% | 76.98% | 75% |
| Right-angled array | 63 | 9 | 85.53% | 77.24% | 75% |

For the main test 29 of 273 files with tracks fell on excluded dates
or nights. Of the remainder 98 had three simultaneous tracks, 76 had
all three eligible links, 70 had speeds and bearings and all 70 still
contributed after depth checks. Of 3,231 eligible triple-windows we
took one per recording by the largest minimum absolute speed. This
can also select noise. Forty-six selected trios had both signs.
Every night deletion left an advantage of at least 6.15 points over
the fixed-count control. Five nights favored the measured assignment,
three tied and one went against it. Nearby nights and repeated
recordings may share animals, water movement or detector bias.
Neither control is a calibrated probability of chance agreement.

## Limits and reuse

This supports the constrained sign comparison in the plan. It adds to
[#1254](../../discoveries/shared-course.md) and
[#2229](unseen-turns.md) by asking for simultaneous compatibility
of three projections. Many directions can fit. A favorable result
cannot settle [shared drift](adeon-angular-drift.md), exclude prey
or current, identify three animals or tell who heard whom.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Reused AMAR705 in [#3034's reconstructions](../../experiments/adeon/from-sound/README.md).
Run `python3 -I experiments/three-course-signs/analysis.py`
from root with Python 3.12. The three reconstructions reuse the same
sound. An independent check needs simultaneous headings of three
verified animals and local water velocity.
