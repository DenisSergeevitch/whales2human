# T-4955 · Reproduce two-stage rhythm reading

[Interpretation](../../theories/current/rhythm-read.md) · [#4955](https://github.com/DenisSergeevitch/whales2human/pull/4955)
· @eugeneasib with OpenAI Codex · [Source and use](../../SOURCES.md#s4955m)

Run from the repository root with CPython 3.12.16, NumPy 2.3.5 and
SciPy 1.17.0. No data downloads, model weights, training or manual labels.
Each script writes to standard output. The scores use float64 after the
float32 mixtures. Last digits of scores may vary with arithmetic libraries.

```sh
python3 -IB experiments/rhythm-read/run.py
python3 -IB experiments/rhythm-read/check.py
python3 -IB experiments/rhythm-read/timing.py
python3 -IB experiments/rhythm-read/bypass.py
python3 -IB experiments/rhythm-read/alias.py
```

1. [First plan](plan.md), [known pilot variants](development.md),
   [generator](scenes.py), [screen and reader](screen.py), [replay](run.py)
   and [output](results.txt). The 3960th calibration scores for Energy,
   Scan and Anchored are 109.51116700, 4.02942292 and 3.03215083.
   Expect nine passing bounds, zero nominal screen switches per family
   and 3,172 / 3,167 pairs read correctly. The explicit stress at 16
   samples leaves zero correct pairs. [check.py](check.py) independently
   traverses the graph and applies sparse linear maps. It imports the
   generator alone, reads no saved results and evaluates the raw reader
   on passes only. The main program calculates tentative votes in a batch
   and discards all votes from failed windows.
2. [New timing plan](timing-plan.md), [replay](timing.py) and [output](timing.txt).
   A local maximum spans 41 samples. The original, Local and extra raw
   floor thresholds are 3.04657101, 9.53699493 and 3.92338523. Eight
   bounds pass. The P5 lower bound is 0.490772. The rule needed at
   least 2,102 out of 4,000. It obtained 2,065. For one missing interior
   pulse the Guard totals are 24 / 24,000 and 18 / 24,000. Six versions
   share each background. The inference uses 4,000 per-scene averages.
3. [Bypass plan](bypass-plan.md), [replay](bypass.py) and [output](bypass.txt).
   This uses the same calibration and shifts as step 2 and a new noise
   and pulse panel. Seven bounds pass. New single-order readings are
   8.50% and 9.225%. Their upper limits are 11.05% and 11.77%.
   Leaving out any one mode keeps each point estimate above 5%.
4. [Structural example](alias.py) below. This was developed after scoring.

5. [Delay test](steer.md), [plan](steer-plan.md), [replay](steer.py),
   [counts](steer.txt) and [second implementation](steer_check.py).
   These 20,000 additional backgrounds have a separate set of 13 bounds.
   Both planned gains missed their targets.

Each of the first three experiments has its own nine simultaneous one-sided bounds, with
coverage of at least 95% under the independent-background model,
conditional on calibration. We make no joint 95% claim across experiments.
Modes 0–3 are ordinary, weak, impulsive and echo. Omission rows recompute
on 3,000 backgrounds at the original thresholds. All 20,000 distinct
generated backgrounds across those first five panels were used. No row or
pulse represents an encounter. Counts of one-order readings measure
discordance. A difference in preference for a particular direction is a
separate question.

## Why the first screen can agree

Beam alignment moves each direct sample by the integer channel delay
minus the channel number. Relative to its slot offset, the direct term
lands in 601…869 and the echo in 657…889. Moving a pulse from one
order to its partner therefore only moves amplitudes inside connected
sets. The endpoint windows and the normalization prefix do not change.
In exact arithmetic the entire vector of component sums is unchanged
for that family, including its six within-family mixtures. A reader
using only those sums cannot distinguish all eight possibilities.

There are 2,268 components of size up to ten. For the 15-sample
template at each original trial start the 45 component indices across
three slots are distinct. Under white unit noise this explains the
variance normalization. The generator is colored, so thresholds come
from actual synthetic controls. The maximum absolute Anchored score
gaps were below 0.00000025 in both families. We test decisions separately
because float32 rounding occurs before pooling.

The four-sample stress stays within the original graph even when it
misses the carrier phase. The 16-sample stress can fall outside.
There was one W2 switch in the latter. The timing follow-up extends
the graph to cover that range. Extra shifts, mixed forms and single-slot
omissions are derived from the same pulse increments as the corresponding
complete form. The reader never gets their known positions or labels.

## One pulse can contribute twice

For W2 at start 620, shifting the first slot by +8 and the second by
−8 gives centers 1188 and 1892. All 15 corresponding component indices
are identical. Their normalized projected correlations are therefore
equal for **every** signal. Among 231 candidate starts, such a repeated
sequence of component indices is available for at least one pair of
slots at 98 starts for W2 and 123 for P5. These are counts of possible
alignments, not frequencies of the selected maxima.

The example fixes prefix RMS at one, puts the template at both endpoints
and adds a single interior pulse at 1188. The screen score 11.49159245
clears 9.53699493. With empty raw slots tied, the unguarded reader picks
W+ under its fixed tie rule. The weakest raw score is zero. Guard refuses
the label. This deliberately constructed case is outside the simulator.
It establishes a failure mode without attributing the omission rates to it.

## Provenance and checks

The same contributor's [#4950 generator](https://github.com/eugeneasib/whales2human/blob/1d14238d760e442240d57f253ed6daebf09d16ae/experiments/rhythm-fold/scenes.py)
had SHA-256 `f93990315d9b6aea2dd019fd73f84d9722e1464646555b97f373bc8b32073717`.
The revised generator adds schedules while keeping the noise and pulse
draws. Its SHA-256 is `c323040bb4a5751c11b8ed18fc6101fa73d2395393a0f782026452f8bc6fed98`.
On the old evaluation seed the four original schedules and background
matched byte for byte for i=0…9 in all four modes. Separate calculations
also checked the two follow-ups against their plans, including an
independent reconstruction of the second panel from random draws.
These numerical checks reuse the simulations. They provide no field replication.

[Earlier work on missed insertions](https://github.com/DenisSergeevitch/whales2human/pull/4446)
by @weals-theater motivates retaining every screen miss. Their
[ordinal check](https://github.com/DenisSergeevitch/whales2human/pull/3805)
also distinguishes a nearby mark from the right position. @AlexandrYZ
[shifted detector bins](https://github.com/DenisSergeevitch/whales2human/pull/3376)
by 0.25 ms on fixed mixtures. Our four-sample stress moves pulses instead.
The [natural-mark follow-up](https://github.com/DenisSergeevitch/whales2human/pull/3386)
was inconclusive. These comparisons use published summaries only.

## Level-dependent thresholds

[Floor comparison](floor.md) and [inner reference](inner.md) give the frozen criteria, exact commands and limitations. The first adaptive threshold passed its 19 new bounds, then failed the changed-level check. After this failure the interior rule passed six descriptive conditions on new backgrounds. Run `floor.py`, `floor_check.py`, `stress.py` and `inner.py` with `OPENBLAS_NUM_THREADS=1 python3 -IB`. The two pilot replays use old synthetic backgrounds.
