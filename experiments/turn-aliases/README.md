# T-4007 · Can ideal tag readings decide which turn was smaller?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex · [PR #4007](https://github.com/DenisSergeevitch/whales2human/pull/4007)

**Two motions can give the same pressure, three-axis magnetic readings
and three-axis accelerations throughout a turn, yet fall on opposite
sides of a control.** A rate gyro could separate them. This is a
kinematic counterexample. We did **not** establish that both movements
fit the recordings.

[First plan](plan.md) · [Proof](proof.md) · [Supplemental plan](support-plan.md)
· [Direction check](angle-check.md) · [Next measurement](../../theories/current/turn-aliases.md)

In [T-429](../../theories/current/stillness.md), @lazarevtill found
less rotation 2–4 s after a coda marked as another whale's. Rotation
also dipped before it. One of two positive tests became inconclusive
after [compass repair](../../discoveries/compass-repair.md).
[A comparison within exchanges](../../theories/failed/turn-timing.md)
failed. See [movement and hunting](../../theories/current/listener-summary.md)
and [other forecasts](../../theories/current/listener-map.md).

The question here precedes any test of a listener. An accelerometer
feels both gravity and translation. [Zhang et al.](https://doi.org/10.1371/journal.pone.0261800)
discuss this in cetacean posture estimation
([SFRAME](../../SOURCES.md#sframe-methods)). We ask whether the field
vector and **perfect depth** always fix the ambiguity in a short turn.

## 1. Exact result on constructed motions

With a fixed known magnetic field, depth acceleration and the two
measured vectors determine the vertical component of specific force
and its horizontal component along magnetic north. They can leave
the transverse component's **sign** unknown. Each choice can give a
proper rotation. The challenge is to maintain both motions through
time and make their positions and velocities rejoin.

[The construction](proof.md) gives opposite transverse accelerations
whose difference integrates to zero in both velocity and displacement.
Both movements start and finish at the same respective positions and
velocities. They have identical speeds throughout and the same
continuous readings, down to the length of the force vector.
All three comparisons below use the angle between postures at
seconds 2 and 4, divided by two.

| Apparent turn | Control | Actual turn in motion 1 | Actual turn in motion 2 |
| ---: | ---: | ---: | ---: |
| 3.30°/s | 3.70°/s | 4.78°/s | 1.82°/s |

The apparent and control rates illustrate the published scale.
Speed stays between 1.493 and 1.509 m/s, the forward axis within 7.85°
of velocity, acceleration below 0.201 m/s², jerk below 0.822 m/s³
and angular speed below 11.28°/s. These are bounds for the example.
There is no fitted swimming or tag-attachment model. A second Codex
agent independently checked the geometry, integrals and bounds.
[Numerical replay](motion.txt) also checks 6,001 instants.

## 2. Sensitivity of the recorded comparison

Here we use **observed postures** as the centre of the two rotations,
without claiming the resulting paths reproduce the measured channels.
We first reproduced the original 302 and 297 sets and 44.7% and 42.5%.
Then we rebuilt the two panels with the sensor and release corrections
below. Each call is compared with nearby moments matched on depth,
vertical direction and previous rotation. A score below 50% means
the marked calls tend to have smaller changes in log rotation rate.

We kept the matched sets fixed. At each retained call a four-second
perturbation turns the frame about the field. For one sign use the
larger post-call turn of the two choices. For the other trajectory
reverse every such choice. The sign uses the observed turn, so this
is an adversarial test. A single trajectory per tag covers **both**
panels, their preceding movement and all matched moments, including
those shared by different calls. No comparison gets its own copy of
a sample. Other choices could give more extreme scores.

| Panel | Baseline | Amplitude in example, m/s² | Larger-turn choice | Reversed choices | Always positive | Always negative |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3, planned | 42.45% | .20 | 58.62% | 40.67% | 48.28% | 51.53% |
| 3 | 42.45% | .10 | 50.27% | 39.09% | 44.35% | 45.22% |
| 3 | 42.45% | .05 | 45.78% | 40.59% | 43.15% | 43.69% |
| 1 | 45.43% | .20 | 64.31% | 45.01% | 54.30% | 54.65% |
| Both | 43.95% | .20 | 61.48% | 42.85% | 51.31% | 53.10% |

The primary prediction held. At .20, corresponding to peak turns of
1.482° in the construction, the two panel 3 scores were on opposite
sides of 50% after removing **any** one of 12 date units
(57.34–60.59% and 39.33–41.93%). Dropping dates linked by wearer
labels gave 57.34–60.07% and 39.80–41.24%. At .10 the first range
included 49.63%. At .05 both scores were below 50%.
On 2 March 2015 alone there were 116/288 calls. A maximum rank
difference occurred at S19A line 3546, with just two controls. It went from
below both to above both. [All ranks and date totals](ranks.txt)
include the two sensor-sign choices. Removing the three disputed
tags gave 58.58% and 40.97% on 281 calls at .20.

## 3. Why the sensitivity exercise cannot disprove the field result

After constructing the motions and before scoring the field comparison
we added [one necessary test](angle-check.md). Could acceleration
even be bounded by .21 m/s² at these sampled times? Keep the two
measured directions exact but allow the accelerometer gain to change
freely at every sample. Ignore pressure and continuity. Then the
apparent elevation must stay within **1.227°** of the true field
elevation. Require this at both endpoints or throughout the complete
set of scored endpoints, including matched histories and controls.

| Panel and times checked | Sets | Pass at −38° | Best constant elevation per tag | Best separately per set |
| --- | ---: | ---: | ---: | ---: |
| 3, call at +2 and +4 | 288 | 136 | 190 | 273 |
| 3, entire set | 288 | 25 | 59 | 98 |
| 1, call at +2 and +4 | 292 | 145 | 201 | 273 |
| 1, entire set | 292 | 41 | 95 | 119 |

[Counts by tag](support.txt). No vector was missing. The field
elevation of −38° follows the [Dominica estimate](../../discoveries/compass-repair.md).

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/4007#issuecomment-8123220784),
we recounted the `set` rows at −38° by tag. In panel 3, **19 of the
25** passing sets came from the leading deployment (19/116 there, **6/172** elsewhere).
On 12 of 18 tags no set passed. In panel 1 the split was 39/122 on
the leading deployment and 2/170 elsewhere. Even on the leading deployment this checks only a necessary
condition for the proposed motion.

Different columns use different freedoms. Even the last one does not
supply a trajectory. Rejections could reflect real acceleration,
calibration, filtering or field changes. The low acceleration example
is **not a general explanation** of these data. The original measured
dip and the earlier doubts about its cause remain.

## Material and replay

* [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs et al.
  and DSWP, [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2),
  2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  We corrected and resampled published movement, computed relative
  turns and simulated twists. [S19A](../../SOURCES.md#s19a-retagged-deployment),
  Assayag, Gero, Paradise and Diamant, retagged DSWP table
  [aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate data terms unclear. Use local copies only. All observations
  reused. No independent whales, arrivals or hearing established.
* [T-429 selection](../stillness.py), [earlier calls](../heard_call.py)
  and [S06 reader](../../tools/s06.md) by @Danikanik, including
  corrections by @abarsegov, @sergey-nechaev and colleagues.
  Apply faults, end, compass and posture, first blaming the
  accelerometer, then the magnetometer. With the corrected records
  panel 1 had 304 sets and panel 3 had 295. Excluding 12 and seven
  respectively on unrepaired 115b left 292 and 288 across 19 tags.
  No other set touched a screened jump. Their 1,605 and 1,306
  control slots used 1,512 and 1,231 distinct moments respectively
  within panel. Omission units join 31 March and 1 April across
  midnight. The separate linked comparison uses the six remaining
  wearer groups in T-429's grouping. No missing label implies silence.
  Selection uses four seconds of future wearer marks.
* Python 3.11+, NumPy and SciPy (tested with 2.3.5 and 1.16.2).
  Work from the repository root. Place the 22 movement files in
  `DATA/S06` and S19A at `DATA/S19A/retag.csv` as in the
  [pinned manifest](../heard-call.sha256). The data commands
  check all hashes. Use the original reader files from
  [bcb66bea4](https://github.com/DenisSergeevitch/whales2human/tree/bcb66bea46b8e55d1636ce7c582a23686d9afc1d)
  if they have since changed. Correction notes go to standard error.

```sh
python3 -I experiments/turn-aliases/motion.py
python3 -I experiments/turn-aliases/score.py DATA
python3 -I experiments/turn-aliases/support.py DATA
```

[Motion](motion.py), [set builder](panels.py), [rotation checks](compare.py),
[rank analysis](score.py), [support check](support.py). The two
rotation calculations use quaternions versus matrices, closed-form
versus numerical twist, and direct window lookup versus a discrete
pulse table. They share the T-429 roster. Both ranks and the baseline
agree. The angle test also checks dot products against a cross-product
calculation and a sweep against exhaustive endpoint counts.
