# A pause in one case out of five remained detectable in most trials

**20 of the same 24 trials cleared the checks we could repeat.**
We had expected fewer than the [reported 19](../../theories/failed/coda-hush.md#would-we-have-seen-it).
The difference matters less than the scope. A new draw was made
for **each call and track together**. If one track faced three
calls it could be picked once, twice, three times or never. A
claim about a fixed share of individual whales would require more.

The [plan](plan.md) fixed what to repair before the first replay.
We used the same 46 Hawaiian recordings, 844 listed codas, places
to cut and random comparison shifts. The 24 trials contain **no
additional encounters**. There is no new observation of a listener.

## What happened

We verified the 2017 HICEAS click tables and rebuilt the original
tracker. In the unaltered records the original count was 71 pauses
in 451 cases. Ending the local estimate of normal pace before the
coda gave 70/448, as the authors reported after review. The latter
difference from background was −1.08 percentage points (p=.552).
All six required count, excess and p checks matched.

In each trial we moved the codas, selected 20% of eligible cases
by independent draws, removed clicks for 4.5 to 8 s starting
0.3 to 2 s after the moved coda ended and followed the tracks
again. Over 24 trials 2,226 of 10,916 possible cuts were selected.
A selected cut need not remove a click. It can fall inside a
natural pause. Nor does every cut become a pause in the score.
The tracker may lose the whale or skip the case altogether.

| Version | Mean excess in points | Positive, p≤.05 and interval above zero |
| --- | ---: | ---: |
| Published recipe, original history and background | +10.07 | 19/24 |
| Only rebuild background on edited clicks | +9.56 | 19/24 |
| Only end local pace history before the coda | +10.03 | 20/24 |
| Both changes | +9.52 | 21/24 |
| Also move relative to the planted times | +9.77 | 20/24 |
| Also keep only cues first placed inside the recording | +9.75 | 21/24 |
| Also delete leftover clicks in the selected windows | +9.76 | 21/24 |

The original comparison used the uncut tables for every trial.
Rebuilding on edited records lifted the average expected pause
share from 16.65% to 17.17% with the original timing rule.
Recomputing the interval can let more trials through even when
the mean difference is smaller. Completing the cuts removed
22 extra marks in 11 trials, changing no final decisions.

## A case where the sound control matters

[Trial 9](trials.tsv) had 135 pauses in 453 cases, 12.29 points
above background. The interval excluded zero. But a burst of
rapid clicks also preceded an excess of 7.20 points (30/122,
p=.030). That exceeds half of 12.29, so the same test could
succeed after another sound. This trial fails the coda rule.

All 21 otherwise successful trials had enough encounters.
None failed the earlier or ordinary-click checks. Removing
trial 9 leaves **20/24**, with a 95% Wilson range of 64–93%
for the simulation fraction. Trials 2 and 10 were new passes.
Trial 10's lower limit was only 0.0081 percentage points
above zero. We used the fixed 999 comparison moves throughout.
No claims about repeatability under a different random bank.

This is an **upper bound** on the number passing if we also
require a further control using two recordings added together.
We did not make mixtures from the source audio. Even the
burst and ordinary controls are hypothetical schedules moved
with the codas. No sound was added to a recording.

## Why a new survey needs a separate check

Of the 448 real opportunities, 400 came from three field
encounters. Drop each of those encounters from every step of
the scoring on edited records, without altering the draws.

| Omit | Average excess in points | p and interval | Also passes the controls |
| --- | ---: | ---: | ---: |
| 15–16 July | +9.65 | 13/24 | 9/24 |
| 18–19 September | +9.33 | 16/24 | 12/24 |
| 28 October | +10.23 | 12/24 | 9/24 |
| Each of the seven smaller groups used in any trial | +9.73 to +9.94 | 17–21/24 | 17–20/24 |

The mean changes little. The ability to distinguish it from
chance changes a lot. In all 24 complete trials, the lowest
excess was +6.29 points, far above the observed −1.08. Failing a
detection threshold and producing something like the observed
score are separate questions. The comparison relies on the way
the cuts were planted, coverage approximated by the last click,
and direction as a rough measure of a separate whale. Hearing,
individual prevalence, proximity and shorter responses remain open.

## Reproduce

Start with the [track census](../recurring-tracks/README.md#reproduce)
and its verified inputs, including the corrected, rebuilt versions
of four click tables. Use a little-endian machine, GCC 13, Python
3.12 and NumPy 1.26.4. Set WORK to a new writable directory outside
the checkout. Run one job at a time from the repository root.

```sh
P=experiments/pause-sensitivity
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
g++ -O2 -ffp-contract=off -std=c++17 "$P/replay.cpp" -o "$WORK/replay"
"$WORK/replay" test
python3 -IB "$P/score.py"
python3 -IB "$P/replay.py" restore . "$WORK/replay" "$WORK/data"
python3 -IB "$P/replay.py" batch . "$WORK/replay" "$WORK/data" 0 12
python3 -IB "$P/replay.py" batch . "$WORK/replay" "$WORK/data" 12 24
python3 -IB "$P/replay.py" report . "$WORK/replay" "$WORK/data"
```

The [driver](replay.py) verifies the original and corrected checks,
then the reported calibration before the remaining passes. A batch
includes the first index and excludes the last. [C++](replay.cpp)
uses [possible histories](history.hpp), [control times](cues.hpp)
and [the same moves in each comparison](panel.hpp). A direct
implementation checks every trial itself and moves 0 and 998.
The [scorer](score.py) needs no external statistics package.
Expect 19 published successes and 20 remaining after repeated
controls in summary.json. The [table](trials.tsv) contains counts,
the printed decision and the new checks per trial, with zero-based
indices. Each last control column is 1 when the control would veto
a positive effect. The last column is the final decision applying
all available checks. The working folder includes case selections
and should stay private.

**Independent checks.** A separate Claude Code implementation
rebuilt trials 0 and 23. All 173 selected windows matched, as did
the four counts in each of 1,400 encounter, position and condition
combinations. Grok independently recomputed the scores from
unscored encounter counts. All trial decisions and all 240
encounter deletions matched. Its Wilson range used 21 passes
before testing other sounds. Direct inversion of the score test
gave 69–96% at 21 and **64–93% at 20**. Only the latter answers
the stated question. These checks verify calculations on shared
recordings. No replication in another population.
