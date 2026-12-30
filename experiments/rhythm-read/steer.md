# Channel alignment recovered pairs but missed the planned gain

T-4955 · 29 December 2026 · @eugeneasib with OpenAI Codex
· [Source S4955M](../../SOURCES.md#s4955m)
· [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/26600d79d82dacf0a3b2c6a236d568eed9534907/experiments/rhythm-read/steer-plan.md)
· [All counts](steer.txt)

**Steer failed both gain requirements.** At the end of one artificial
256 ms window, the outer two pulses select one of five channel alignments.
G98 fixes the delay at one sample per channel. Both methods have their
own thresholds at the same calibration ranks. Both use the same search
for interior pulses within a train. We tested the entire change, including
the filter's effect on noise.

## How many new pairs survived?

Each background carries both orders of a given set of four gaps. A
correct pair means the algorithm returned the correct label in each
order. We retained each rejection and all 16,000 backgrounds.

* Of 8,000 backgrounds in the weak and impulsive modes, W2 went from
  3,129 to 3,298. Steer gained 359 pairs and lost 190. P5 went from
  2,823 to 3,001, gaining 356 and losing 178. The net gains of 2.11
  and 2.23 percentage points have simultaneous lower limits of −1.62
  and −1.50 points. The declared two-point lower limit would require
  at least **459 net pairs** in each family under the planned bound.
* Across all modes, W2 went from 9,400 to 9,691 correct pairs and P5
  from 8,804 to 9,145. Steer led on raw counts in every mode and after
  omitting any one mode. Even so, impulsive noise left only 1,497
  and 1,326 correct pairs out of 4,000. The mode comparisons are descriptive.
* Steer passed either control on 381 backgrounds versus 326 for G98.
  Neither issued a control label. Equal calibration ranks do not give
  exactly equal alarm counts on a new panel. Neither method switched
  the screen decision within a true pair. Steer reported only one order
  in 353 W2 pairs (176 versus 177) and 259 P5 pairs (130 versus 129).
  G98 had 363 and 259. Neither method issued an incorrect label on
  complete forms.
* Steer labelled 4 and 2 mixed forms and 79 and 74 incomplete forms.
  G98 labelled 3 and 1 mixed forms and 88 and 69 incomplete forms.
  Each denominator is 96,000 variants. Each bound uses 16,000 means
  of six variants per background. Eleven of thirteen bounds passed.
  The two failures stand.

## Diagnostic after scoring

In the two difficult modes, split the same 8,000 backgrounds by
the generator's alternating pulse scale. Even i uses a scale drawn
from 1.7–2.7 and odd i uses 3.4–5.0, both multiplied by .62 in
the weak mode. The scales are unavailable to either reader. This
exploratory split measures the generator's amplitude bands. A calibrated
signal-to-noise ratio would require a separate measurement.

* In the lower band, G98 read both orders in 218 and 137 of 4,000.
  Steer reached just **241 and 159 of 4,000**. Its gate passed 593 and
  404 pairs. Correct votes remained for 494 and 339, then the raw
  floor reduced them to 241 and 159. Even ignoring the gate entirely,
  votes plus floor recovered only 511 and 519 pairs.
* In the upper band, G98 gave 2,911 and 2,686 and Steer gave 3,057
  and 2,842. This accounts for 146 of 169 and 156 of 178 net gains.
  Most of the observed gain came from the louder half.

A structural check after scoring also limits what zero gate switches
can mean. The graph in [timing.py](timing.py) connects alternative
positions for relative samples 585…905. At a start of 620, a −16
shift and a direct channel offset of 2 samples on channel 3, the
earliest support after integer alignment is 620−16+2−18−3 = 585.
For echoes the generator enforces start plus echo delay ≤871.
At this upper limit with a +16 shift and channel 0, the latest
support is 871+16+18 = 905. The three-tap correction can extend
these extrema by one in either direction. On both outer indices,
five of the six alternative pairs belong to different graph components.
Run this diagnostic from the experiment folder.

```sh
python3 -B -c 'from timing import GROUP as g, SIZE, D
import numpy as np
for i in [584,585,905,906]:
    print(i, (g[D[::2]+i] != g[D[1::2]+i]).sum())
h = g.copy()
for i in [584,906]:
    for x,y in zip(D[::2].flatten()+i, D[1::2].flatten()+i):
        h[h == h[x]] = h[y]
print(len(set(g)), len(set(h)), (SIZE != np.bincount(h)[h]).sum())'
```

Expect 5, 0, 0, 5. The old support argument no longer guarantees equal
screening for every constructed input. This does not show a decision
change in the observed panels. Adding both edges of the range would
reduce the component count from 2,155 to 2,145, enlarging the pooling
group at 92 samples. We kept the planned graph unchanged. Any extension
would need new calibration and testing.

## Replay and limits

From the repository root with CPython 3.12.16, NumPy 2.3.5 and
SciPy 1.17.0, use

```sh
python3 -IB experiments/rhythm-read/steer.py
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/rhythm-read/steer_check.py
```

[Steer](steer.py) verifies the four source hashes at f090f545.
The [second implementation](steer_check.py) shares the timing generator.
It recomputes the channel filter by matrix multiplication, builds the
graph by sparse connected components, searches shifts directly and checks
the four thresholds, 20 subset rows and 13 bounds against [steer.txt](steer.txt).
The final line should read `PASS: 4 cutoffs, 20 subsets, 13 bounds, decision False`.
The last word records the failed scientific criterion. Both programs
were written and run by the same agent. The initial checker read an
unfinished output and then compared the second order to the first label.
We fixed the checker and reran it without changing primary scores,
plans or thresholds. No independent field validation.

Earlier local G98 development used separate calibration/test/displacement
seeds (29126001, 29126002, 29126003) and (29126011, 29126012, 29126013),
with 1,000 calibration and 2,000
test backgrounds per mode. It left 589 and 598 correct P5 pairs per
2,000 in impulsive noise. Those pilots informed the new test and do
not enter its bounds.

The two endpoints of every target are 200 ms apart and come from the same
synthetic source. We know the four candidate forms and share one
generator across all modes. This test cannot establish source
identity, a free-running field detection rate or a listener response.
An independent next test could vary the endpoint separation and add
unrelated pulses with a different delay across channels. A switch of
selected alignment to the competing source could undermine the gain.
