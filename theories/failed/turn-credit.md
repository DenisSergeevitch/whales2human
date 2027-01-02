# A coda attributed to A did not reliably forecast B repeating A's turn

T01 · [#5795](https://github.com/DenisSergeevitch/whales2human/pull/5795) · @maximlafe with Codex · 2 January 2027 · Exploratory · [Listener guide](../current/listener-summary.md) · [Plan before measuring turns](https://github.com/maximlafe/whales2human/blob/70e98541cf755cf1848cf2047c28ddc9f276f0b8/experiments/turn-credit/PLAN.md)

Two tags record one coda. A has just turned. If the coda is credited to A, is B more likely to turn in the same direction? **The added term helped a model that already knew the credit in all three groups. B's own history did better than the full model in all three.** The small advantage over the credit model reversed with another sensor repair and with less overlap between forecasts. Retire this rule.

## Who moved?

[Two body axes can come closer when only A turns](alignment.md). [Common turns over ten minutes](coda-turn.md) can have a shared cause. Here the target involves B alone. We measure rotation over five seconds, starting three seconds after the first marked click on B. The proposed predictor is A's turn in the five seconds ending at its own first click, multiplied by one if the coda is credited to A and zero if neither wearer is credited. Every comparison has a linked call on both tags. The two conditions differ in the recorded source label. This comparison does not address silence.

To avoid fitting a [body axis from later dives](../current/prior-orientation.md), take the local vertical from one second of acceleration and magnetic north from the horizontal magnetic component. Our [signed measure](../../experiments/turn-credit/PLAN.md#measurement) is the sine of the rotation for a pure turn about the vertical. It is unitless. Keeping the sensor at a different fixed angle changes neither dot product in the formula. Changing its mounting during the turn, acceleration, tilt and field errors can affect the result. A half turn can look like no turn. The measure cannot tell us whether B faced A.

## The forecast

H uses B's last turns, depth and vertical speed. C adds movement on both tags, shared motion, click count and time from click one to three on B. R adds the wearer credit. F also allows A's earlier turn to have a different weight when A has that credit. All forecasts use the same ridge penalty. Smaller mean squared error is better. Each row was tested after excluding its whole group from training.

| Group left out | H | C | R | F | R minus F |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 April 2014 | .009413 | .016466 | .020590 | .020065 | +.000525 |
| 19 March 2015 | .056819 | .061366 | .062695 | .062181 | +.000514 |
| 31 March and 1 April 2015 | .055121 | .106732 | .107572 | .106163 | +.001408 |
| Equal groups | .040451 | .061521 | .063619 | .062803 | +.000816 |

Within groups we average dates equally, then episodes within dates, calls within episodes and directions within calls. The last two dates share one vote in case the encounter continued overnight. A gain of .000816 against R came with a loss of .001282 against C and .022352 against H. F lost to H after omitting any one test group. The fitted interaction slopes were +.203, +.041 and +.272. Rotating the credit only in the interaction within date and direction gave at least as much improvement 176 times in 999 draws. This diagnostic cannot exchange whales or remove common causes.

## How many independent comparisons?

| Dominica pair | Linked | Fault or split row | Onsets disagree | Dual credit | A credited | Neither | Episodes | Directions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 119a/b | 94 | 1 | 1 | 37 | 37 | 18 | 3 | 73 |
| 078a/c | 21 | 3 | 1 | 0 | 9 | 8 | 1 | 25 |
| 090a/b | 256 | 11 | 3 | 8 | 98 | 136 | 12 | 370 |
| 091a/b | 70 | 1 | 1 | 6 | 60 | 2 | 3 | 64 |

The four pairs supply 441 of 461 S19A links. Exclusions are sequential. No further links failed the gap, label, clock coverage or sensor screens. In the 368 remaining calls, 736 rows contain 3,950 marked clicks counting both views. The 204 single credits give one direction each. The 164 with neither credit enter both ways with half weight. There are **19 episodes**, one of them the whole second test group. Episodes join adjacent calls up to 60 s apart. The 532 directions are strongly dependent. On 1 April only two calls have neither credit.

The [links](../../tools/coda-pairs.md) use coincident clicks and retrospective clocks. We use both local arrival marks, rejecting starts that disagree with the link shift by over 20 ms. Propagation, echoes, recorder clocks and late identification of links remain uncertain. The [credit can reflect loudness](../current/caller-audio.md) and 51 links credited both wearers. Neither credit does not prove a third whale called. These are conditional forecasts on reused dates. A mark on B's recorder does not establish perception by B.

## Attempts to break the result

* The R minus F gain was −.000136 at the earlier control and +.001145 and +.000403 when both movement records were shifted by −0.5 and +0.5 s. See the pressure qualification below. With the [alternative 119b repair](../../discoveries/compass-repair.md) it was **−.002197**. Assigning the reversed axis to the magnetometer instead of the accelerometer can reverse the sign of a turn.
* Keeping calls at least eight seconds apart left 144 calls and gain −.000225. Restricting to links with equal counts and all gaps within 2 ms left 269 and gain −.000743. Requiring both conditions for each date and B retained all cases.
* On 1 April, S19A lines 2683/2753, A's prior turn was +.502. B's next turn was −.017. R forecast +.691 and F +.768. The largest saving came on lines 2244/2531 with **neither wearer credited**. There the added term is zero. Refitting shifted the other coefficients and moved the prediction from +.111 to +.016 against −.348.
* Adding half of A's earlier turn to each credited target, clipped to ±1, increased the R minus F gain to +.004866. H still beat F by .015667. Even this planted response failed the full decision. The result cannot rule out a biological effect.

## Checks added after scoring

**What improved?** Freeze the fitted R coefficients. Fit only the interaction to its clipped training residuals with the same penalty, then clip the updated forecasts again. This cost .000654. Starting from H, adding only this term cost .000207. Adding the earlier turn regardless of credit saved .000419 against H. It is unsafe to attribute the full refit gain to a response to the credited call.

**What changes when only the closest click matches count?** In the main fit, adding count and the first two gaps to the movement context increased error on every date. The secondary comparison reversed on the restricted links. We varied selection separately in training and evaluation. Each cell below gives error without these two sound features minus error with them. Weights are recomputed within the chosen sample.

| Training | Test all | Test restricted |
| --- | ---: | ---: |
| All links | −.010710 | −.012603 |
| Equal count and gaps within 2 ms | +.068642 | +.066322 |

The sign followed the training sample. On all test links, the restricted training raised error without sound from .050812 to .116883. With sound it went from .061521 to .048241, still above H trained on all links (.040451). Requiring eight seconds between training calls also flipped the comparison on all test links (+.003901). A different selection can make the baseline much worse.

**Pressure.** The plan read stored pressure. No main pressure feature included a [listed false sample](../../tools/known-faults.csv). Two calls touched the extra one-second margins of the 119b repair. Interpolating with [s06.mend](../../tools/s06.py) gave R minus F +.000824. Dropping both calls gave +.000562 and F still lost .024054 to H. The earlier control touched a false sample in one call. The bridge could require a later endpoint there. Prefer dropping the three calls touching its margins, giving −.000110. Dropping affected calls in the +0.5 s check reversed that gain to −.000105. The [audit](../../experiments/turn-credit/check.txt) retains each version.

Next test an independently localized caller with a continuously tracked listener. Hold the movement forecast fixed before adding call information. Record received level and source separately, so a change in orientation that makes the call louder cannot stand in for source identity.

## Replay

From the repository root, put the linked retagged table at `$D/retag.csv` and the eight files in [input.sha256](../../experiments/turn-credit/input.sha256) in `$D/S06/`. Use an absolute D and Python 3.12.3 with NumPy 2.6.0 and SciPy 1.17.1.

```sh
d=experiments/turn-credit
python3 -I -B "$d/turn.py" "$D" | diff - "$d/results.txt"
python3 -I -B "$d/check.py" "$D" | diff - "$d/check.txt"
```

Expect empty differences. Both programs verify nine input and three repository hashes. The check shares link selection, recomputes 1,064 sets of sensor windows using decimal times and projection, tests 90 synthetic turns, rebuilds nested weights and checks predictions by augmented least squares within 1e−10. No manual reassignment.

Credit the Dominica Sperm Whale Project. [S06 v2](../../SOURCES.md#s06-depth-and-posture), Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, CC BY 4.0, supplied A, M and pressure. [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, supplied times, intervals and labels, linked only. [S3092L](../../SOURCES.md#s3092l-cross-tag-links) by @lemonleks supplied links. [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev supplied exclusions. [S06 corrections](../../tools/s06.md) credited there provide the release, fault and mirror checks. No recordings or source tables redistributed.
