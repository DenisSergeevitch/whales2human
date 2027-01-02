# T-5881 · Would a short pause or a rare large change escape an average?

2027-01-02 · @eugeneasib with OpenAI Codex · [#5881](https://github.com/DenisSergeevitch/whales2human/pull/5881)
· [Plan](../../experiments/listener-recovery/plan.md)
· [Complete results](../../experiments/listener-recovery/results.txt)
· [Inputs, corrections and replay](../../experiments/listener-recovery/README.md)

**None of five comparisons established an excess at the sound. The
short-pause tests also missed about seven in ten simulated studies
at the planned 20% assignment.** These are checks on previously studied
recordings. They leave open whether individual whales responded.

[The movement audit #5598](own-minute.md) showed that a response already
under way could be removed as the animal's own history. Its planned
verdict was undecided. We test another way a response could be lost.
A short interruption followed by a return may change a minute average
very little. Rare large changes can also be difficult to see in a mean.
We measured both possibilities in public acoustic summaries. This does
not rerun the six Dominica dates or establish that a recipient heard
a signal. See the [listener guide](listener-summary.md) and
[slow-click guide](slow-click-summary.md).

## Two regions of the Gulf of Maine

On [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), I reproduced
the original one-minute changes, −0.995 and −0.842 percentage points
([#5591](listener-horizons.md)). I then counted a specific sequence
in another recorded direction. Two active five-second bins precede
the start of a slow-click bout. Two low-activity bins follow, with
activity back in at least one of the next two. A bin is active at two
or more detections. Quiet can include a single detection. The control
applies the same rule 30 seconds earlier.

* Entrance, 1,017 cases in 53 weeks. **16 after the cue versus 15 at
  the control.** Giving each week one vote, +0.16 percentage points
  (95% interval −0.91 to +1.23). Removing one week can reverse the sign.
* Interior, 380 cases in 79 weeks. **6 versus 7**, −0.85 points
  (−2.51 to +0.80). Removing shared entrance dates left 3 versus 7.
* If the return requirement is removed, there are 67 versus 56 gaps
  and 17 versus 10. The weekly estimates are +2.76 and +1.04 points.
  Both intervals include zero and one interior week can reverse the
  sign. This planned diagnostic is a lead to check for masking and
  longer gaps. Delaying the post window or counting doubled detections
  did not establish a common pattern.

## Gulf of Mexico

In [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
we used the [corrected #2886 tables](../../experiments/gulf-mended/README.md).
Of 84 previously evaluated encounters, 47 supplied comparison moments,
in 41 linked date groups. We looked at 282 echo lines around 178 coda
beginnings. We compared them with quiet moments of the same encounters.
An extreme change exceeds the 90th percentile after accounting for
previous activity in the training records. Estimates give one vote to
each group of linked dates.

| Extreme change | At onset | Quiet | Difference in points, 95% interval |
|---|---:|---:|---:|
| Weaker echo over 30 s | 9.78% | 9.51% | +0.28 [−6.03, +6.58] |
| Larger absolute slope change over 2 min | 9.02% | 10.56% | −1.55 [−6.59, +3.50] |
| Greater shift toward sinking over 2 min | 10.80% | 9.48% | +1.33 [−5.18, +7.83] |

The last contrast was larger **two minutes before** the coda (+5.14
points). The slight excess of weak echoes reversed when the eight groups
overlapping training dates were omitted. No positive contrast met the
one-sided .01 cutoff, placebo and deletion requirements. The slope
of a reflected path can also change as range changes. These measurements
cannot identify a turn, a dive or an individual by themselves.

## Would the test notice a response?

In each setting we ran 4,000 simulated studies with retained tracks
fixed. We imposed a 10-second gap with probability 20% on directions
active beforehand. Later activity was left as observed. Only 101 of
1,017 and 62 of 380 cases could acquire a new gap-and-return event.
The tests triggered in **1,112 and 1,097 studies** (27.8% and 27.4%).
Under the signed null they triggered in 33 and 31. Removing the largest
week left 27.2% and 25.4% recovery. The rates are for individual
panels. No joint detection probability is claimed.

For the echo comparisons, resampling the original paired training
injections at 20% assignment gave 0.65% recovery for a 15-second
silence and 9.30% for a change in slope of 0.4 ms/s. The silence
score barely moved across its threshold, with 81 crossings upward
and 64 downward in 1,322 paired lines. A reverse-direction exercise
gave 17.53% for ascent. There was no direct sinking injection.
All are well below the 80% target. These results concern this particular
threshold and sampling model. They cannot bound the fraction of whales
that answered or overturn the original mean comparisons.

## What could decide this?

The two archives have different signals and different units. A direction
can mix whales. A loud click can hide weaker ones, and an echo can fade
when a whale changes orientation. Neither archive provides a verified
listener identity and a confirmed received signal in these tables.
A caller and a putative listener could also respond to the same event.

On fresh encounters, assign the second track using only sound before
the cue. Have a separately synchronized receiver follow the same track
through the gap. Score the duration until activity resumes, including
longer gaps and loss of coverage separately. First test whether planted
gaps survive detection and tracking under matched noise and masking.
A pause confined to one receiver would weaken the behavioural reading.
No discovery or translation check changes.
