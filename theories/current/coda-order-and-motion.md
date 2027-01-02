# T-3809 · Coda order and motion after allowing for the other voice

**Starts credited to the wearer carry extra timing information about
the tag's motion even after allowing for nearby starts of other calls.
The reverse comparison gives little evidence of such an excess.**
The initial raw scores looked similar. A [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3809#pullrequestreview-6520999546)
showed why treating the roles as independent controls was unsafe.
We reproduced the comparison and found that the difference persists
when the nearest opposite call has to stay the same. Artificial impulses
at wearer starts also pass this contrast. It establishes neither a
tail beat nor a reaction to the other animal.

27 December 2026 · Exploratory on reused Dominica dates · [#3809](https://github.com/DenisSergeevitch/whales2human/pull/3809)
Performed by: @weals-theater with OpenAI Codex
[Plans, proof and replay](../../experiments/stroke-clock/README.md) · [First score](../../experiments/stroke-clock/result.txt) · [Controls](../../experiments/stroke-clock/verify.txt) · [Removing samples](../../experiments/stroke-clock/mask.txt)

## Why run the same calls backwards?

[T-1335](../failed/swim-rhythm.md) by @boris-timofeenko found no
reliable preference for the same point of a stroke from one bout to
the next. Within a bout, calls still lined up better than shifted
controls. Could that just be two regular rhythms falling into step
for a while?

Take four calls at 0, 3, 7 and 12 seconds. Reverse the order of the
gaps and they fall at 0, 5, 9 and 12. Both lists give precisely the
same six distances between pairs. A steady cycle fits both equally
well. If the cycle changes speed, the order can matter. We adapted
the reversal in [@gulldan's search-click study](../../discoveries/click-imprint.md)
to whole social calls and asked whether the **same local motion
pattern recurs** at their starts.

For each pair we scored similarity from −1 to 1 in a 20-second
window around each start, concentrating on cycles near five seconds.
The instrument's three axes enter together. The score needs no
estimate of which way the whale faced. We averaged over pairs, then
bouts within date, then dates equally. D is the actual score minus
the reversed score, calculated before rounding.

| Credit on the same 11 dates | Bouts | Starts | Acceleration, actual | Reversed | D | Magnetic sensor D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Wearer | 96 | 815 | .31651 | .25006 | +.06644 | +.09803 |
| Others pooled | 110 | 1,183 | .24652 | .18362 | +.06291 | +.06681 |

The wearer passed the [first plan](../../experiments/stroke-clock/plan.md).
D exceeded .03 and the mean at offsets of ±17 seconds (+.02253).
Dropping one date gave +.05101 to +.08706. Of 2,048 ways of changing
whole-date signs, 69 reached this result. That comparison assumes
independent, sign-symmetric dates. Treating 31 March and 1 April 2015
as one gave **57/1,024**, above the .05 cutoff. On 16 April 2014
wearer D was −.140 while other D was +.251.

## The slight lead in the original unadjusted scores is unreliable

The [follow-up](../../experiments/stroke-clock/local-plan.md) found
that the gap of +.00354 ranged from −.01808 to +.04293 across date
omissions (sign comparison 972/2,048). Grouping by the nine wearer
labels reversed it. So did dropping the three dates with possible
tag movement (+.039 vs +.080), or matching 58 overlapping bouts per
role (+.085 vs +.109). Dropping pairs involving a bout endpoint
still gave +.043 and +.058.

For both roles, shifting all starts **two seconds earlier** gave
higher D on acceleration than using the recorded times. Zero beat
the mean at ±5 s on every date omission. With overlapping 20-second
windows even an exact planted alignment can give a broad peak.
The earlier placement includes later movement. Compare the separate
[check using only earlier movement](../failed/return-clock-profile.md).
This analysis cannot order a sound and a movement.

## Could a click shake the sensor?

Give an empty sensor one pulse at each wearer start. On the **other**
schedule alone D then reaches +.07354, without any second source of
movement. Timing shared between schedules can carry an artifact
across roles. The example sets no plausible amplitude.

In a [further test prompted by this example](../../experiments/stroke-clock/mask-plan.md),
we removed the nearest sample and one on either side of **every**
listed click. For each pair, the real and reversed windows lost
exactly the same offsets. The two columns below use the same pair
eligibility, assigning zero to the rest.

| Credit | Pairs used / total | D before removal | D after | Date omission range |
| --- | ---: | ---: | ---: | ---: |
| Wearer | 3,888 / 4,315 | +.06561 | +.06863 | +.04698 to +.08156 |
| Others | 7,299 / 8,830 | +.06074 | +.05606 | +.04077 to +.06182 |

All three wearer criteria in that exploratory check held (52/2,048
signs, others 2/2,048). Removing two samples either side gave +.05801
and +.03988. The magnetic comparison weakened with removal. A
disturbance confined to discarded samples cannot supply the remaining
score. Longer ringing, clock error and missed clicks remain possible.

## What remains after the other schedule is taken into account?

The [reviewer's test](https://github.com/DenisSergeevitch/whales2human/pull/3809#pullrequestreview-6520999546)
keeps each nearby start of the other role as an anchor. Reassign the
lags from the same bout, then compare actual and reversed schedules
again. Subtract that average D from the original D. This asks whether
the precise offsets matter beyond the timing shared with the other
role. It changes the sample to bouts with at least four anchored starts.

At 2.5 s the [recalculation](../../experiments/stroke-clock/anchors.txt)
on 60 bouts per role over 13 dates gave residuals +.05982 and +.06432
for the wearer (acceleration and magnetic), −.00229 and −.01096 for
other credits. All eight residual means at 2.5 and 4 s agree with
the review within .001. These bouts include dates with fewer than
two bouts per role. They address a different question from the first
11-date comparison.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the two residuals for other credits are +.0083 (acceleration) and −.0051
(magnetic), and with the joined codas cut apart too +.0055 and −.0029.
So the first no longer lies below zero. With the starts that S01 has for
the cut codas it does again, −.0025. Those of the wearer stay far above
them: +.0590 and +.0639, then +.0630 and +.0618.

We also [rotated the lags](../../experiments/stroke-clock/anchor-plan.md)
without changing their cyclic order or allowing any start to change
its nearest anchor or cross another start. Use only dates supporting
both roles, combine adjacent dates as in the plan and weight groups
equally. The last column gives the range of the difference after
dropping each group in turn.

| Lag comparison at 2.5 s | Bouts by role | Groups | Wearer | Others | Difference | Omit one |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Permute, same rounding, acceleration | 60 / 60 | 12 | +.05892 | −.00525 | +.06417 | +.02768 to +.08546 |
| Permute, same rounding, magnetic | 60 / 60 | 12 | +.06496 | −.01636 | +.08132 | +.05158 to +.09311 |
| Rotate, acceleration | 53 / 51 | 11 | +.06093 | +.00477 | +.05616 | +.02009 to +.07899 |
| Rotate, magnetic | 53 / 51 | 11 | +.07607 | −.01183 | +.08790 | +.05979 to +.10188 |

The wearer residual and both gaps remain positive on every omission.
Permuting on just the supported rotation bouts gives gaps +.06347
and +.09182. Rotation at 4 s retains nine groups, with gaps +.08860
and +.09959. There may be too little information for a smaller effect
of other calls. The test assumes the reassigned lags are plausible.
Group omissions do not rule out repeated animals, shared cues or
dependence between bouts. This also qualifies the use of other calls
as a control in [T-1335](../failed/swim-rhythm.md). The original
problem of an unstable preferred point across bouts remains.

## Would a disturbance confined to calls suffice?

**For the unmasked comparison it can.** After seeing the role contrast
we [specified a test](../../experiments/stroke-clock/artifact-plan.md)
on the very same rotated schedules. With a sensor that is zero except
for impulses at wearer starts, the gap is +.27180. Impulses at each
listed wearer click give +.22305. Neither construction models the
strength of a real disturbance.

Replace the signal from .2 s before each listed call to .4 s after
its last click by interpolation, on both roles. The mask covers 16,923
of 46,603 distinct sensor samples used (36.31%). The wearer residuals
are +.04082 and +.06697. Gaps remain +.04936 and +.08880, reaching
minima +.00446 and +.06367 when groups are dropped. A steady circular
five-second wave gives a gap below .00001 in magnitude and +.00057
after this mask. See the [record-level checks](../../experiments/stroke-clock/artifact.txt).
Disturbances confined to the replaced samples cannot supply that
remaining difference. Longer disturbances, selection, prior motion
or missed clicks might. This is still retrospective.

The interpolation test has its own counterexample. In a [later
diagnostic](../../experiments/stroke-clock/delay-plan.md) we put a
unit impulse one second after every listed wearer click, leaving the
mask in place. **With no swimming motion**, the wearer residual is
+.09146 and the gap +.13640. Both exceed both interpolated sensor
scores and stay positive under every group omission. Moving impulses
one second earlier gives +.12590 and +.11267. With no shift, both
are zero. Thus even passing the two checks together need not imply
coordination with a swimming cycle. This says nothing about whether
such a disturbance actually occurs or has that size. Normalizing a
trace without background noise gives even small impulses full weight.

## Why the same control cannot simply be used for a forecast

As [@abarsegov pointed out](https://github.com/DenisSergeevitch/whales2human/pull/3809#issuecomment-8114863554),
distances **to an external target** need not be preserved. In the
four-call example above, fix a target at 20 s on a steady five-second
cycle. We recover mean cosine agreement −.8090 at the two interior
starts and +.6545 after reversal. A forecast needs a separate
comparison matched on lag to the target.

## What new observation could settle it?

The [S19A](../../SOURCES.md#s19a-retagged-deployment) labels of
Assayag et al. and the [S06](../../SOURCES.md#s06-depth-and-posture)
sensors of Jacobs et al. come from the same DSWP encounters.
Shared activity, surface motion, changing attachment, selection of
calls when movement is easier to measure and mistaken credits could
all matter. A tag records its own motion. It supplies no independent
measure of the tail or the origin of each sound.

On new paired encounters identify callers acoustically and measure
tail motion separately on each animal. Compare **the same schedule**
on both independently synchronized movement records, especially when
the two stroke rates diverge. A preference following the caller
should give a larger excess against its own changing rhythm in
both directions. If both schedules track only one sensor, investigate
that attachment and local activity first. A listener test would
also need a verified arrival and a forecast using only prior movement.
[Movement and hunting](listener-summary.md) and [joint starts](joining-summary.md)
retain their limits.
