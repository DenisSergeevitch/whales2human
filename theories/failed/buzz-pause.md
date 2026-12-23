# Does one whale's faster clicking predict a short pause in another?

T-153 · @alex-karo · [#153](https://github.com/DenisSergeevitch/whales2human/pull/153) · 2026-12-21

**The planned rule failed.** Using the other whale's change in click
rate increased forecast error on July 1. It reduced error on July 5.
A fixed increase did better on both dates. Neither date passed the
timing check. This exploratory result concerns recorded pauses.

A feeding buzz is a rapid series of clicks. A whale can resume ordinary
clicking before its next buzz. This separates the pause here from the
wait in [#127](https://github.com/DenisSergeevitch/whales2human/pull/127).
We use the same tag groups as [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
and [#121](https://github.com/DenisSergeevitch/whales2human/pull/121).
See [T02](../current/shared-rhythm.md) and the [earlier timing failure](rapid-invitation.md).

## Why the verdict changed

My [first analysis](https://github.com/alex-karo/whales2human/blob/beca0b1143abf8e5f753b277d8d287063c0cf0fd/theories/current/buzz-pause.md)
used attachment times for elapsed seconds from recording start.
The [review](https://github.com/DenisSergeevitch/whales2human/pull/153#pullrequestreview-6431673356)
identified a timing error in the only forecast that crossed .50.
Following [@Waland2 in #148](https://github.com/DenisSergeevitch/whales2human/pull/148),
we checked all seven clocks with [Isojunno's minute records](../../SOURCES.md#s148m-norwegian-minute-records)
and the [T-119 check](../../experiments/README.md#buzz-peaks-and-pitch).
Subtract elapsed seconds from UTC in each minute. All rows for each
tag give the same start. The three 2005 starts move back two hours
together. The fit stays the same. In 2017, 182a moves back 282 s
to 16:55:53 and 186b moves forward 5 s to 23:08:58. The other two
stay fixed. We selected cases again from all marks with the same
UTC windows and forecast rule.

- On July 1, `sw17_182b_29` ended 13.7 s **after** `sw17_182a_31`
  started. It could not supply that forecast. The last eligible buzz,
  `sw17_182b_28`, ended 127.0 s earlier. Its lower rate moved .481
  to .431 for a short pause. The old .497 to .547 change is invalid.
- The end of `sw17_182b_29` still led `sw17_182a_32` by 170.7 s.
  Its higher rate moved .272 to .322 for a long pause.
- The original result was inconclusive. The old context and updated
  errors were .49743 and .48676 on 60 cases, then .56897 and .54754
  on 71. Fixed increases gave .44367 and .51532. The old rotation
  counts were 9/196 and 141/240. All results below use recording time.

## What could we predict at the start of B's buzz?

Predict a recorded pause under two seconds after that buzz. Take A's
latest buzz that ended 30 to 600 seconds before B started. Compare its
peak click rate in half-second bins with A's previous peak. Raise the
forecast by five percentage points for a rise, lower it by five for a
fall and keep it for a tie. Use only earlier measurements for prediction.
The forecast assumes the analyst knows which starts are buzz starts.
The original team could use later clicks to identify them.

Fit on three wearers from July 18, 2005. Keep each pair from 2017
together through midnight. History uses B's previous pause, click rate,
depth, movement, buzz duration and time since the end. Context adds A's
recent movement, timing, duration and depth information. The last column
reverses the update. Lower mean squared probability error is better.
Average within each B, then across wearers on a date.

| Group | Short / scored | History | Context | With rate change | Opposite |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005 fit | 31/251 | .10795 | .10608 | .11021 | .10580 |
| July 1, 2017 | 39/50 | .55422 | .53070 | .54196 | .52034 |
| July 5, 2017 | 47/72 | .54858 | .56554 | .54734 | .55917 |

The [plan](../../experiments/buzz-pause-plan.md) required a gain of
at least .002 over context and lower error than history on each date.
July 1 lost .01126 against context. July 5 gained .01820. Both beat
history. Even with hindsight the best step was zero in training and
on July 1. On July 5 a step of .597 saved .14665 against context.
We kept .05 for every test.

## Did the particular buzz matter?

| July | Short after fall / tie / rise | A buzzes | Lower / same / higher error | Rotations as good |
| --- | --- | ---: | --- | ---: |
| 1 | 19/22 · 6/10 · 14/18 | 24 | 17 / 10 / 23 | 121/143 |
| 5 | 13/21 · 3/5 · 31/46 | 31 | 37 / 8 / 27 | 139/240 |

Shift the ordered rate changes around each A tag. Keep all uses of
one buzz together. Try every pair of shifts, including the original.
Both dates exceeded the planned 5% limit. These counts measure
sensitivity to alignment. They cannot provide independent encounters.

- July 1 gave 23/31 short for B tag a and 16/19 for b. Error rose by
  .00394 and .01858. July 5 gave 15/27 and 32/45. Error rose by
  .01650 for a and fell by .05290 for b. The most used A buzz
  supplied five forecasts on July 1 and nine on July 5.
- Drop any one A buzz. Gains ranged from −.01784 to −.00490 and
  .01362 to .02242. Drop any UTC hour. Ranges were −.01784 to −.00523
  and .01574 to .02266. Moving A's clock by −10 or +10 seconds gave
  −.01237 or −.01460 and .01899 or .01711.
- Require B's prior pause to finish before A's buzz starts. Gains were
  −.01804 on 14 and .03699 on 11. B could still be hunting already.
- At a .50 threshold, **no decision changed**. Both forecasts missed
  39/50 on July 1 and 47/72 on July 5. At `sw17_186a_67` a rise at
  `sw17_186b_99` moved .184 to .234 for another long pause.

## What went wrong with the baseline?

Short pauses were much more common in the test groups. A constant
probability of .50 costs .25 on either day and beats both fitted
models. We added the following checks **after scoring**.

| Group | Always raise context by .05 | Use B's last pause alone | Last pause plus rate change |
| --- | ---: | ---: | ---: |
| 2005 fit | .10817 | .18355 | .18885 |
| July 1 | .47357 | .24629 | .25297 |
| July 5 | .51196 | .24583 | .24766 |

The last-pause forecast gives .75 after a short pause and .25 otherwise.
Adding the cue made it slightly worse on both test dates. A general
increase can correct some of the fitted model's underprediction.

Of the short pauses, 30/31 in training and **86/86 in testing** were
recorded as zero. Set zeros aside and only 11 and 25 test cases remain,
all long. Gains are −.00393 and −.00368. This selects on the outcome.
We cannot tell if a zero records an immediate return to ordinary clicks
or reflects how the analyst marked the boundary. An empty annotation
cannot establish silence.

## What counts as evidence?

We use the audited series and movement summaries of
[Isojunno and Miller](../../SOURCES.md#s101b-buzz-tables), with
[2005](../../SOURCES.md#s95t-norway-deployment-clocks) and
[2017](../../SOURCES.md#s101t-paired-tag-times) attachment labels for the original comparison.
We assign series to separate tag wearers before comparing rates.
The audit used sound and spectrograms. Peak rate uses automatic
detections. We cannot check each direct path, echo or competing pulse
from the table. No case failed the one-second start and end copy check.
Millisecond rounding does not establish clock accuracy. The 30 s
buffer cannot establish range, arrival or hearing. Prey, dive phase,
equipment and annotation practice could differ between groups.

| Group | Audits | Outside | B history | No A | A history | Boundary | Rate | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 586 | 0 | 56 | 200 | 79 | 0 | 0 | 251 |
| 182 | 230 | 81 | 35 | 38 | 25 | 1 | 0 | 50 |
| 186 | 466 | 170 | 20 | 153 | 34 | 4 | 13 | 72 |

These are first exclusions. Both histories need a previous end within
600 s. Boundary includes incomplete follow-up inside the time window.
No further cases lacked pause or movement values or had a pause beyond
the next marked start. We count marked buzzes, with no estimate of
individual click counts. Two reused test groups cannot establish
replication.

OpenAI Codex selected the test, wrote and ran the analysis for
@alex-karo. A separate calculation used calendar times, decimal
seconds, a search by ordered end times and augmented least squares.
It matched all 373 sets of four source keys and all three main
probabilities within 1e-10. It also reproduced both rotation counts, the fixed
increases and the threshold counts.
This checks the calculation on the same recordings.

**Next test.** On new paired tags, verify A's clicks on B's recording.
Have an independent analyst mark B's first ordinary click after each
buzz without seeing A's rate. Check zeros against the audio. Compare
with B's own recent pause frequency before testing any rate update.

[Plan](../../experiments/buzz-pause-plan.md) · [Replay](../../experiments/README.md#buzz-pauses) · [Log](../../LOG.md#contributions)
