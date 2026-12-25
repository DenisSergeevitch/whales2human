# Can the opening tell us when to borrow another whale's turn?

[T-309 · #309](https://github.com/DenisSergeevitch/whales2human/pull/309)
· @weals-theater with OpenAI Codex · 2026-12-20 · exploratory

**Retire this forecast.** It missed the second tag's signed turn by
9.305° on average across dates. Predicting no turn missed by 7.771°.
Even choosing the best common weight after seeing all the answers
could only reduce the first error to 9.026°. The proposed acoustic
switch was on for 29 of 31 cases. Only two events could distinguish
using that switch from always borrowing the other tag's turn.

[Original plan](../../experiments/turn-sign-plan.md) ·
[Checks and timing of decisions](../../experiments/turn-sign-checks.md) ·
[Replay](../../experiments/README.md#signed-turns)

## What gets predicted?

Follow [T-49](../current/convergence.md) and
[#227](https://github.com/DenisSergeevitch/whales2human/pull/227).
A has the provisional focal credit and B has a matched non-focal
opening. At two seconds after the first click on B's recorder, predict
B's signed horizontal heading change Y over the next five seconds.
This differs from [axis alignment](https://github.com/DenisSergeevitch/whales2human/pull/90),
[turn size](https://github.com/DenisSergeevitch/whales2human/pull/212)
and [turn reversal](https://github.com/DenisSergeevitch/whales2human/pull/103).

Let U be A's change from six seconds to one second before the first
arrival on A. V is B's change from three seconds before to two seconds
after its own first arrival. Read ten samples ending at each endpoint,
take the circular mean and wrap differences to [−180°, 180°). The
earlier turn on A ends before the opening. The forecast uses no
later movement on A. Its sign follows the sensor convention. These
two tags do not provide bearings from one animal to the other.

If B's third and fourth gaps together are shorter than the first
two, forecast 0.75 V + 0.25 U. Otherwise repeat V. We average signed
changes, then measure absolute circular error. If a smaller prior
turn alone helps, switching to 0.75 V without A should also work.
The two consecutive changes on B share a heading measurement with
opposite signs, so measurement noise could favor such damping.

## Results in degrees

Each event counts once within its date. Each date counts equally
in the final score. Hold predicts zero change. Always uses the
same quarter weight on every event. Damp uses the same switch
but drops A's contribution.

| Date | On / cases | Repeat V | Hold | Always | Damp | With switch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 11/12 | 8.626 | 5.434 | 10.486 | 7.601 | 10.310 |
| 2015-03-19 | 0/1 | 11.981 | 10.657 | 11.363 | 11.981 | 11.981 |
| 2015-03-31 | 18/18 | 6.555 | 7.223 | 5.622 | 5.560 | 5.622 |
| Equal dates | 29/31 | 9.054 | 7.771 | 9.157 | 8.381 | 9.305 |

On the 29 active cases, the forecast beat repeat 20 times but beat
hold only 11 times. On S01 lines 2154/2439, U = −16.336°, V = +4.440°
and Y = −0.315°. The forecast of −0.754° got the sign right and
cut the error from 4.755° to 0.439°. Hold was closer still.

The forecast lost 0.250° against repeat instead of saving 0.5°.
Omitting one date gave savings of +0.466°, −0.376° and −0.842°
in date order. Dropping one event at a time gave −0.494° to +0.659°
against repeat and **−2.189° to −0.507°** against hold. Only April
had both cue states, short of the planned two dates. Of 576 cyclic
shifts within date and ordered tag pair, 144 tied and none beat the
actual saving. Only the four-event 119a→119b group could move a
label. There are only four distinct placements. The fraction .25
misses the .05 criterion and is a diagnostic on clustered events.

## Two rows explain the entire switch comparison

After scoring we examined the only cases that distinguish the
switch from always mixing. At weight w between 0 and 1, the switched
rule uses V in both. Neither residual crosses zero or the angle seam.
CSV lines include the header.

| A/B lines | V | U | Y | Always error minus switch error |
| --- | ---: | ---: | ---: | ---: |
| 3451/3545 | −0.151° | −8.587° | +1.746° | +8.43532 w |
| 1350/1501 | −1.324° | +1.150° | +10.657° | −2.47445 w |

The first belongs to a date with 12 events. The second is alone
on its date. The other 29 forecasts cancel exactly. The difference
is (8.43532/12 − 2.47445) w / 3 = **−0.59050 w** degrees. Pool
events instead and it is (8.43532 − 2.47445) w / 31 = **+0.19229 w**.
The ranking reverses for every positive weight. This limits what
these recordings can tell us about a useful acoustic distinction.

## Could a different weight help?

For each forecast write the residual as V − Y + w s, where s is
U − V in the active blend and −V in active damping. On inactive
rows set s to zero. The absolute wrapped loss is linear between
multiples of 180° in the residual. Its weighted sum reaches a
minimum at 0, 1 or one of those breakpoints. Checking their union
also gives the largest difference between two rules at equal w.

| In-sample diagnostic | Best w | Minimum error |
| --- | ---: | ---: |
| Switched blend | .051333 | 9.026° |
| Constant blend | .051333 | 8.996° |
| Switched damping | .645700 | 7.907° |
| Constant damping | .823119 | 7.560° |

With dates weighted equally across the 31 events, no common weight
gave lower error with A than with matched damping at that weight.
This comparison is sensitive to one difficult example.
The minima use the answers and give no out-of-sample performance.

## A difficult turn and the post hoc screen

On 3510/3415 U = +137.697°, V = +10.893° and Y = +1.927°.
The forecast was +42.594°, an error of 40.667°. On A the two
endpoint seconds passed the tilt check with maximum absolute pitch
14.241° and 58.294°. Between them pitch ranged from −82.138° to
+72.248°. The heading moved 99.279° between zero-based samples
10212 and 10213, just 0.1 s apart. Horizontal direction can be
unstable near vertical. These observations cannot distinguish an
actual maneuver from orientation or processing effects.

After seeing this case, applying the same 60° limit throughout
both prior intervals removed only that pair. The forecast now beat
repeat by 0.659° and damping by 0.037°, but still lost to hold by
0.507°. Even the best switched weight gave 8.253° against hold's
7.878°. Dropping the entire recording `sw119b001_1020`, also flagged
in [#248](https://github.com/DenisSergeevitch/whales2human/pull/248)
for a different row, left 24 forecasts. The quarter blend lost
to hold 9.672° to 9.210°. Here the tuned minimum of 8.771° could
beat hold. That is a new fit after removing seven observations.
No settings or source records were changed.

## Further checks

| Subset or change | Cases | Repeat | Hold | Damp | With switch |
| --- | ---: | ---: | ---: | ---: | ---: |
| No competing series through decision | 20 | 9.520 | 7.847 | 8.794 | 8.934 |
| U and V initially opposed | 11 | 10.884 | 8.028 | 9.934 | 9.748 |
| Restore disputed credits | 32 | 9.221 | 7.787 | 8.530 | 9.473 |
| B clock −0.2 s | 31 | 7.960 | 7.452 | 7.213 | 8.171 |
| B clock +0.2 s | 31 | 9.962 | 7.893 | 9.290 | 10.138 |
| V ends one second earlier | 31 | 3.702 | 7.771 | 3.570 | 4.029 |
| Matched to earlier control | 29 | 7.584 | 6.423 | 6.589 | 8.097 |
| Move both tracks 10 s earlier | 29 | 11.150 | 7.849 | 9.661 | 9.446 |

Ending V earlier removes the shared samples and changes its timing.
The 29 matched control cases span only two dates. The earlier
control applies the later sound label retrospectively.
It saves more against repeat **before** the opening, weakening a
response interpretation. Mixing by the shorter arc produced the
same predictions. Always using one eighth of A gave 9.008°. Reversing
A's sign in the switched forecast gave 9.290°.

## Coverage and verification

Reuse [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues),
[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) and
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment).
The [paired screen](../current/convergence.md#how-the-paired-sample-was-built)
starts with 3,030 series and 17,053 marks on seven development dates.
Of 267 matches, four lacked a clock anchor. Remove 28 collisions,
12 short histories and 96 close repeats. Of 127 spaced matches,
four lack corroboration, 15 have two focal credits and 55 have none.
Of the remaining 53 remove two touching 2100 or 2152 following
[#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
Abstain on nonfinite prior data, any prior endpoint pitch at least
60° in magnitude or circular resultant below .90. All 20 abstentions
had steep pitch. There were no missing or weak targets among the 31.
Both views agreed on the cue in every scored pair.

The tag match, spacing and coverage checks use the records
retrospectively. Roles may share upstream annotation. Echoes,
overlap, shared movement, tag slippage and propagation remain
possible. No verified listener, causal effect or independent
replication follows. The six spent dates were excluded.

Separate code rebuilt the matches from the input tables and
recalculated the 31 turns and errors within 10⁻⁸ degrees. A second
check used rational breakpoints. The replay tests wraparound,
independent constant rotations of both axes and truncation of
future sensor inputs after selection. A decisive next test needs
new independently localized pairs, reliable orientation throughout
each turn and both opening types within multiple ordered pairs.
