# T-300 · Which of two moments on the same whale ended in a turn?

**The more recent mark picked the wrong moment surprisingly often.**
On the Gulf tracks it favored the turn in 9 of 44 comparisons with
different marks. All nine wins came from a single turn. On the May
calf it won 8 of 16. Raising the odds of a turn after a mark one to
two minutes earlier made **all five** movement forecasts worse on
both dates. The April calf offered no turns under these guards.

An older mark looked better, but that improvement disappeared each
time we left out the upper Gulf track. We found no reliable timing
advantage. None of the marks verifies a feeding buzz from a known
whale arriving at another whale's tag.

[PR #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
· @lazarevtill with OpenAI Codex · 21 December 2026 UTC
· [Plan and decisions](../../experiments/buzz-choice-plan.md)
· [Replay](../../experiments/README.md#choosing-between-two-moments)
· [Recording audit and credits](../../SOURCES.md#s300c-which-tags-overlapped)

## Why change the question?

In [the previous test](buzz-grid.md), raising every probability
helped the May calf. A low estimate of how often this whale turns
could explain a gain. This time we compare moments on **the same
whale moving the same way**. If we multiply every forecast's odds
by the same amount, the answer cannot change.

At each pressure alarm, calculate a movement score and a second
score that raises the odds by half for a mark on one companion
stream. Later, for each turning moment and each non-turning moment
going the same way on that whale that day, divide the first moment's
odds by the sum of both. This gives a conditional probability for
the turn. It tests relative odds given one turn, not absolute risk
in real time. Average the negative natural log of that probability
over pairs within a date, then over dates with pairs. Lower loss is
better. Equal odds give .693147. The same alarms can enter many
pairs. We did not train on any of them.

We reused all 219 [Travel alarms](buzz-grid.md#how-much-evidence-is-there)
from the three examined dates. These comparisons are exploratory.
The forecast uses only the history up to the alarm. We retained
continuous pressure, the guard against a turn already in progress
and the pre-cue pace check. The last 15 s can still include a small
retreat. The turn must end the next minute ≥10 m back from its
extreme with ≥3 m back in the final 15 s. **Cross** also requires
at least 3 m more progress after the alarm and a finish at least
3 m behind the starting depth. It tests a stronger change of direction.

**Earlier** checks [t−180,t−120) seconds and **Later** [t−120,t−60).
**Stable** requires the Earlier assignment to survive every whole
second shift through ±20 s, keeping tag identities. This is a stress
test for coarse timing. It cannot validate propagation or clock offset.
Gulf marks are candidate creaks. April marks are recorded adult buzzes
of uncertain origin. May marks came from the adult tag. Blank means
no plotted mark. Exclude competing marks on both other tags.

**Brake** uses the ratio of the last minute's speed to speed in its
last 15 s. **Two** compares that final speed to the preceding minute.
**Curve** adds the fall in speed across the two halves of the last
minute. **Stop** counts stalled or backward 3 s steps. **Trace**
compares fitted slopes on the two halves. See the [fixed formulas](../../experiments/buzz-choice-plan.md).

## How many comparisons?

Each row covers five scores. Alarm counts give eligible / marked.
Turn counts give turns / marked turns. The last column counts
pairs with one mark, and how often it favored the turning member.
The other pairs count toward loss but cannot change which forecast
wins. April contributed 39 alarms, one marked for Earlier and Stable,
none for Later, and no pairs. Gulf began with 168 alarms and May 12.

| Passes | Date | Alarms | Turns | All pairs | Mark favored turn |
| --- | --- | ---: | ---: | ---: | ---: |
| 1–5 | Gulf | 159 / 33 | 8 / 3 | 221 | 47 / 79 |
| 1–5 | May | 12 / 5 | 4 / 2 | 32 | 10 / 16 |
| 6–10 | Gulf | 158 / 30 | 9 / 1 | 218 | 9 / 44 |
| 6–10 | May | 12 / 6 | 4 / 2 | 32 | 8 / 16 |
| 11–15 | Gulf | 129 / 16 | 5 / 1 | 127 | 24 / 36 |
| 11–15 | May | 7 / 3 | 2 / 1 | 10 | 3 / 5 |
| 16–20 | Gulf | 159 / 33 | 2 / 1 | 56 | 25 / 29 |
| 16–20 | May | 12 / 5 | 2 / 0 | 20 | 0 / 10 |
| 21–25 | Gulf | 158 / 30 | 3 / 1 | 72 | 10 / 16 |
| 21–25 | May | 12 / 6 | 2 / 1 | 20 | 5 / 10 |
| 26–30 | Gulf | 129 / 16 | 2 / 1 | 51 | 25 / 27 |
| 26–30 | May | 7 / 3 | 1 / 0 | 6 | 0 / 3 |

Fifteen distinct alarms met Turn before label exclusions, eleven in
the Gulf and four in May. Five met Cross, three Gulf and two May.
Each of these counts refers to windows, not independent dives.
The stricter test removes both earlier marked May turns, at 2685
and 11959 s. At 4994 and 16231 s the calf crossed back without
an earlier mark.

## All 30 passes

Loss in nats per pair. G and M give losses **saved** in the Gulf
and May. Negative means worse. Apart uses only alarms ≥300 s apart
so the histories and responses do not overlap. Dive uses only pairs
in one continuous excursion at depth ≥100 m. Sparse means inconclusive
for lack of support. The [replay](../../experiments/README.md#choosing-between-two-moments)
prints each alarm, omission and rotation count.

| Pass | Outcome | Window | Movement | Motion | With mark | G | M | Apart | Dive | Verdict |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | Turn | Earlier | Brake | 0.703451 | 0.696662 | +0.00358 | +0.01000 | +0.00547 | -0.00056 | inconclusive |
| 2 | Turn | Earlier | Two | 0.772533 | 0.769818 | +0.00426 | +0.00117 | +0.00114 | -0.00415 | inconclusive |
| 3 | Turn | Earlier | Curve | 0.801221 | 0.793836 | +0.00743 | +0.00734 | +0.00534 | +0.00091 | inconclusive |
| 4 | Turn | Earlier | Stop | 0.697923 | 0.692129 | +0.00159 | +0.01000 | +0.00439 | -0.00126 | inconclusive |
| 5 | Turn | Earlier | Trace | 0.798874 | 0.790961 | +0.00847 | +0.00736 | +0.00589 | +0.00126 | inconclusive |
| 6 | Turn | Later | Brake | 0.659624 | 0.678561 | -0.01985 | -0.01802 | -0.02195 | -0.01683 | failed |
| 7 | Turn | Later | Two | 0.654078 | 0.677663 | -0.01936 | -0.02781 | -0.02922 | -0.01313 | failed |
| 8 | Turn | Later | Curve | 0.680720 | 0.698097 | -0.00991 | -0.02485 | -0.02247 | -0.01084 | failed |
| 9 | Turn | Later | Stop | 0.656249 | 0.675017 | -0.01951 | -0.01802 | -0.02182 | -0.01661 | failed |
| 10 | Turn | Later | Trace | 0.679917 | 0.696965 | -0.00948 | -0.02462 | -0.02223 | -0.01037 | failed |
| 11 | Turn | Stable | Brake | 0.665412 | 0.655722 | +0.02133 | -0.00195 | +0.00067 | +0.00975 | sparse |
| 12 | Turn | Stable | Two | 0.679263 | 0.664969 | +0.02835 | +0.00024 | +0.00747 | +0.01091 | sparse |
| 13 | Turn | Stable | Curve | 0.673398 | 0.663709 | +0.03198 | -0.01260 | -0.00061 | +0.00978 | sparse |
| 14 | Turn | Stable | Stop | 0.665412 | 0.655722 | +0.02133 | -0.00195 | +0.00067 | +0.00975 | sparse |
| 15 | Turn | Stable | Trace | 0.665333 | 0.655783 | +0.03137 | -0.01227 | -0.00125 | +0.01036 | sparse |
| 16 | Cross | Earlier | Brake | 0.713985 | 0.732948 | +0.08246 | -0.12038 | -0.01988 | -0.02905 | sparse |
| 17 | Cross | Earlier | Two | 0.872576 | 0.892094 | +0.09289 | -0.13192 | -0.02240 | -0.02349 | sparse |
| 18 | Cross | Earlier | Curve | 0.817324 | 0.826801 | +0.10598 | -0.12493 | -0.01165 | -0.01844 | sparse |
| 19 | Cross | Earlier | Stop | 0.713985 | 0.732948 | +0.08246 | -0.12038 | -0.01988 | -0.02905 | sparse |
| 20 | Cross | Earlier | Trace | 0.805815 | 0.815548 | +0.10483 | -0.12430 | -0.01193 | -0.01841 | sparse |
| 21 | Cross | Later | Brake | 0.780976 | 0.779843 | +0.02242 | -0.02015 | -0.01310 | +0.05439 | sparse |
| 22 | Cross | Later | Two | 0.913130 | 0.914228 | +0.01709 | -0.01928 | -0.01605 | +0.05582 | sparse |
| 23 | Cross | Later | Curve | 1.037805 | 1.033807 | +0.03814 | -0.03014 | -0.01187 | +0.06117 | sparse |
| 24 | Cross | Later | Stop | 0.780976 | 0.779843 | +0.02242 | -0.02015 | -0.01310 | +0.05439 | sparse |
| 25 | Cross | Later | Trace | 1.043408 | 1.038850 | +0.03906 | -0.02994 | -0.01147 | +0.06224 | sparse |
| 26 | Cross | Stable | Brake | 0.739983 | 0.755731 | +0.09700 | -0.12850 | -0.00312 | -0.09582 | sparse |
| 27 | Cross | Stable | Two | 0.822153 | 0.834230 | +0.10764 | -0.13179 | +0.00134 | -0.09823 | sparse |
| 28 | Cross | Stable | Curve | 0.873471 | 0.883903 | +0.12092 | -0.14178 | +0.00133 | -0.09026 | sparse |
| 29 | Cross | Stable | Stop | 0.739983 | 0.755731 | +0.09700 | -0.12850 | -0.00312 | -0.09582 | sparse |
| 30 | Cross | Stable | Trace | 0.856259 | 0.866738 | +0.11947 | -0.14043 | +0.00081 | -0.08769 | sparse |

## One symbol gives opposite advice

At Gulf chart seconds **42909 and 42969** the upper whale was
descending on the same excursion. It reversed only after the second
alarm. The middle track has one candidate column at about 42813 s
in [42789,42849). That very same minute is Later for the first
alarm and Earlier for the second. With Brake alone the second
moment gets probability .457 of being the turn. Earlier moves it
to .558, Later to .359. This is one mark changing sides when we
change the lag. The underlying chart resolves about 20 s per column.
Neither the apparent win nor the loss identifies the arrival time.

## How hard was it to break?

- **Retire the five Later adjustments for Turn.** Pass 6 raised
  equal-date loss from .659624 to .678561. On just the 44 Gulf
  comparisons with different labels, loss rose from .703746 to
  .802097. All nine wins use the upper track at 52287 s. The
  five losses in passes 6–10 persist on either date alone, on
  removing any one wearer, within a single excursion and with
  disjoint histories. This rejects the forecast on these dates.
  A mark causing avoidance would be a different hypothesis.
- **The earlier advantage is fragile.** The five savings in
  passes 1–5 ranged from .00271 to .00791. None reached .01.
  Without the upper Gulf track all five became losses, from
  .01226 to .01770. Removing the four known May neighborhoods
  leaves one May pair. Weighting that pair like a full date
  makes every Earlier Turn saving negative. This shows leverage
  and leaves no convincing independent estimate.
- **Stability costs examples.** Pass 12 alone exceeded .01,
  saving .01429. Only two distinct marked turns could beat a
  blank non-turn, one per date. Our minimum was three across
  two dates. The other Stable and all Cross passes also lacked
  support. In passes 26–30 one turning alarm accounts for
  25 favorable Gulf comparisons. No marked May turn survives.
- **Displace the marks.** All nonzero whole-minute rotations
  kept each date's streams together. In pass 1, 89/269 Gulf and
  82/232 May rotations matched or beat the observed gain. In
  pass 12 the counts were 37/269 and 80/232. No pass beat 95%
  on either date. In passes 26–30 only 253 Gulf and 217 May
  rotations retained pairs. Empty rotations give no evidence.
  April has no pairs under any displacement.

## Hold the opportunities fixed

We noticed the different exclusions after scoring and
[specified one more check](../../experiments/buzz-choice-plan.md#diagnostic-frozen-after-the-30-scores)
before restricting Turn to alarms eligible for **both** lags.
The 149 remaining Gulf alarms give 150 comparisons. Earlier favored
the turn in 32/52 unequal pairs. Later did so in **0/25**. The one
Later hit at 52287 s had two marked companions in Earlier and dropped
out. Two upper-track turns, 42969 and 47151 s, changed from marked
to blank. The same 12 May alarms gave 10/16 and 8/16, with 4994
and 11959 s switching in opposite directions. Under every movement
score, Earlier saved loss on both dates and Later increased it.
Different exclusions alone cannot explain the sign change.

**Decision.** Five failures and 25 inconclusive comparisons on
already studied dates. Retain the counterexample and stop changing
the lag here. The [recording audit](../../SOURCES.md#s300c-which-tags-overlapped)
found additional recording overlap but no identified train timed
at the receiver with the required depth coverage. First seek both
clocks, continuous pressure, calibrated audio and the original
click annotations for the two additional Atlantic pairs. Match a
train across wearers while ruling out echoes and other callers.
Keep each new date whole for the [frozen forecast](../../experiments/buzz-slowing-plan.md).
Timing alone cannot establish an effect on behavior.
