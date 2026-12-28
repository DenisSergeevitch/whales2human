# Does an early turn pull a partner forward after a steady run?

**Five of five May returns came closer to the forecast when it
moved earlier. A clock ignoring the cue did better on average.**
The fixed period gave 435 ms mean absolute error against 516 ms
following and 869 ms continuing the returning role's earlier pace,
with the two dates weighted equally. All five cues were early.
None passed a later acoustic check for distinct, consistent voices.
Inconclusive for coordination.

[T02](shared-rhythm.md) · [#3679](https://github.com/DenisSergeevitch/whales2human/pull/3679)
· @dKosarevsky with Codex · 27 December 2026 · exploratory.
[Plan before scoring](https://github.com/dKosarevsky/whales2human/blob/c339bf206/experiments/steady-jazz/plan.md)
and [post-score challenges](../../experiments/steady-jazz/plan.md).
These are other recordings than [#3672](https://github.com/DenisSergeevitch/whales2human/pull/3672),
which had only eight steady histories with both returns on 2014–16
tags. Other studies had already used these later encounters.

## What counts as a break?

A and B are annotation labels. At A's start, B has already been
waiting since its last series. Predict the time left until B's
next start within ten seconds. Require two to five previous A
intervals, all within half a second of their median. A then misses
its predicted start by over half a second but less than half a
period. Move B's forecast by half that signed miss. The fixed
clock uses a 4.2865875 s period from [#3670](https://github.com/DenisSergeevitch/whales2human/pull/3670)
and the time already elapsed since B. It still yields different
waiting times. See [the joining guide](joining-summary.md) for
limits on attributing nearby starts to a listener.

| May clip and sheet rows A→B | A early by (s) | B pace error | Follow error | Fixed error |
| --- | ---: | ---: | ---: | ---: |
| 140b 11 · 27→30 | 0.788 | 1.108 | 0.714 | 0.795 |
| 140b 12 · 10→11 | 0.676 | 1.513 | 1.175 | 0.708 |
| 140b 12 · 11→13 | 1.254 | 0.646 | 0.019 | 0.283 |
| 140b 25 · 8→9 | 0.985 | 2.549 | 2.056 | 0.040 |
| 143a 7 · 38→41 | 0.652 | 0.285 | 0.041 | 0.413 |

On May 20, following cut error from 1.454 to .991 s, behind
fixed at .456. On May 23 the single score improved from .285
to .041, ahead of fixed at .413. Dropping clip 25 also reverses
the fixed advantage. On both days together the opposite shift
gave 1.264 and a shared local period .601. All waits exceeded
150 ms. No block contained two scored shifts for the same
ordered roles, so the planned rotation is uninformative.

Only the second row has steady histories on **both** sides.
Only rows three and five have at least three prior A intervals.
Two observations share row 11 in the same clip. There was no
consistent subsequent correction. For the four next full B
intervals, unchanged, follow and opposite errors were 2.874,
2.964 and 2.784 s. A's next interval scored 1.173 unchanged and
1.001 following on the five, but 1.170 vs 1.195 across nine
steady A cases without requiring B.

## Does the size of the miss matter?

These challenges were chosen **after** the five wins.

- Simply moving every forecast half a second earlier also won
  five times (585 ms). Of 120 permutations of the five shifts,
  24 tied the original and none improved it. All that matters
  for this ranking is assigning the smallest shift to the one
  May 23 case. In the first four, even the largest shift falls
  short of the observed advance. This is a sensitivity calculation, not a significance test.
- Using B's last interval gave 2.298 s error. Applying the same
  half shift to the fixed clock raised its error to .674 s.
  Pooling cases gave .801 following vs .448 fixed, and keeping
  four disjoint windows gave .678 vs .464.
- The one late cue (143a 5, row 8) had no B mark within ten
  seconds. Even granting it any wait in that window, the gain
  over B's pace ranges from .200 to .385 s, but over fixed from
  −.370 to +.021 s. It cannot deliver a 50 ms advantage over
  fixed on this set. This holds histories fixed, as in the
  [earlier bound](https://github.com/DenisSergeevitch/whales2human/pull/3672#issuecomment-8106922610).
- On the four original 60 kHz recordings the absolute differences
  between median pulse intervals for the roles were .018, .022,
  .043, .033 and .064 ms in table order. None reached .10 ms.
  This [fallible measurement](audio-ipi.md) can neither certify
  two sources nor show the same whale produced both calls.

## Coverage and deletion challenge

The [May worksheets](../../SOURCES.md#s04-may-recordings) use a
wearer flag that [tracks level](caller-audio.md) and pools the
other callers. Use 27 clips, three further views for screening
only. Eight sheets lack roles and two have disputed assignments.
The 17 remaining sheets have 399 rows, 223 switches within ten
seconds and 138 with two histories. Of 30 with steady A, six
departed from pace, five scored. Including the two disputed
clips gives six wins in seven cases. Dropping the extra quality
flags leaves the original five. Without steadiness 29 of 47
improved (.076 s saved), still behind fixed.

Of 399 single-row deletions, 37 removed at least one score,
two replaced a target and two created new scores. Deleting
140b 11 row 22 replaces cue 27 with 29. Deleting 143a 7 row
44 creates two cues, 50 and 52. This simulates a vulnerability
to [missing marks](missing-codas.md). It does not show these
particular calls were missed.

The [remote collection](../../SOURCES.md#s62r-remote-codas) has
33 recordings from 2022–23. After [85 duplicate exclusions](fourth-remote.md)
1,099 rows remained. Applying the [pulse method](remote-shortage.md)
to the audio assigned 328 marks to qualifying centres. Only four
files had two or more centres (203, 222, 223, 225). Unknown
marks interrupt history. Of 25 switches, only one had two
qualifying histories. Its A was unsteady. No paired score,
including under the ties-only screen or any single deletion.
There were three own-only scores, all late on 2023 clips.
Following won once and cost 35 ms on average.

The two May dates may be one encounter. Many remote files lack
exact dates. We never pool the sources or treat recordings as
independent animals. Neither source can meet the five-group
support rule. No direct-path, hearing or silence claim. Seek
continuous localized pairs with both early and late deviations,
particularly where both histories are steady and where the fixed
clock and signed correction disagree.

## Replay and limits

Gubnitsky, Mevorach, Gero, Gruber and Diamant, Project CETI,
the Dominica Sperm Whale Project and the University of Haifa
annotation team. Credits, links and terms under [S04](../../SOURCES.md#s04-may-recordings)
and [S62R](../../SOURCES.md#s62r-remote-codas). Separate data
terms unclear. No audio or worksheets redistributed.

From the root with Python 3.14, xlrd 2.0.2, NumPy 2.3.5,
SciPy 1.16.3 and SoundFile 0.13.1 with libsndfile, using an
outside directory. No manual scoring.

```sh
D=../jazz18
python3 -I tools/originals.py get "$D" '^experiments/inputs[.]sha256: S04/.*[.]xls$'
python3 -I tools/originals.py get "$D/S04" '^experiments/sensor-shape[.]sha256: sw140b_Coda_(19|21|26)[.]xls$'
python3 -I tools/originals.py get "$D" '^experiments/paired-opening[.]sha256: .*(xls|WAV)$'
python3 -I tools/originals.py get "$D" '^experiments/may-audio[.]sha256: S04/(sw140b_Coda_(11|12|25)|sw143a_Coda_7)[.]flac$'
python3 -I experiments/steady-jazz/run.py "$D"
python3 -I experiments/steady-jazz/challenge.py "$D"
```

Loss rows give cases, follow wins, then own, follow, mirror,
shared, fixed and rotated errors in seconds. Challenge order is
own, follow, constant advance, last interval, fixed, fixed plus
shift. An independent scan in integer nanoseconds with CDF
bisection reproduced the five pairs, losses and deletion counts.
After a full-array run exhausted memory on the remote files,
the replay filters in blocks with continuous state in each
direction. Against the original filter the maximum sample
difference was zero on all four May files. Both runs agreed on
the remote counts through file 222 where the first run stopped.
