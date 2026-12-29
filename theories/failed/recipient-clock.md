# T02 · Does the last click predict the other voice's next start?

**Using the actual ending made the forecast slightly worse on all
three later dates.** A much simpler rule gave every call a duration
of one second. In 543 intervals between starts by the same local
voice, that rule scored 3.1763 against 3.1835 after adding the actual
ending. Lower is better. Retire this update. Whether one whale
responds to another remains open.

The new question is why a peak can survive shuffling yet add so little
to a prediction. Of 97 delayed pairs with comparable histories, shifts
predicted 59.8. Comparing at the same time since the second voice's
own last start gave 93.0. **The comparison itself matters.** Selecting
the same intervals but looking at a random moment gave 76.1.

@khakhulin with OpenAI Codex · [#359](https://github.com/DenisSergeevitch/whales2human/pull/359)
· [plan](../../experiments/recipient-clock-plan.md)
· [replay](../../experiments/README.md#the-other-voices-own-timing)
· [shared rhythm](../current/shared-rhythm.md). Exploratory. All ten
dates had been studied. No new encounters or discovery claim.

## Why an apparent reply can survive a shuffle

A coda is a series of clicks. Call one marked stream A and a different
one B. Suppose both start every four seconds, B a quarter second after
A. If A lasts one second, the **next** B starts 3.25 seconds after A
ends. The streams can run separately. Exactly the same marks result
if each subsequent B is triggered 3.25 seconds after the preceding A
ends. Timing alone cannot distinguish these mechanisms.

In the [synthetic check](../../experiments/recipient_checks.py) ten ticks
per stream give nine delayed pairs against 2.13 after shifting B.
Matching elapsed time since B's last start gives nine. Now let A's
intervals increase from 4 to 20 seconds in steps of two and make B
follow each of the first nine A ends at the same delay. We still get
nine pairs, while the elapsed-time comparison gives **0.25**. A
departure from the old schedule can separate the predictions.

## Related tests

[#69](https://github.com/DenisSergeevitch/whales2human/pull/69)
compared equal delays with the returning voice’s own rhythm.
[#178](https://github.com/DenisSergeevitch/whales2human/pull/178)
asked whether a late call delayed the next start.
[#218](https://github.com/DenisSergeevitch/whales2human/pull/218)
kept starts fixed and moved labels. Here we keep the labels and
compare the same elapsed time within other intervals of B.
These timing analyses share recordings.

## Recounting the peak

Following @Linklow's [#138](https://github.com/DenisSergeevitch/whales2human/pull/138)
and @TeaOwl's [#213](next-turn.md), count B starts more than 2.5 and
at most 3.5 seconds after A's last click E. For each A and each other
role, shift B together 200 times around the recording as in #213.
The 107 pairs involve 106 opportunities with hits and 105 distinct
target rows. Starts can be counted more than once. These are counts
of annotations, with no requirement of an uninterrupted turn.

For each opportunity measure how long ago B last started. Look that
far into each *other* B interval in the recording that still has B's
next start ahead of it. Count delayed starts there and average within
the opportunity. Require a prior and later B start and 3.5 seconds
through the final marked click at both points. This retrospective
comparison can use later intervals. It never enters the forecast.

| Date | All opportunities | All observed / shifted | Matched | Observed | Shifted | Random moment¹ | Same elapsed time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 Apr 2016 | 144 | 23 / 12.840 | 69 | 19 | 8.220 | 11.35 | 16.56 |
| 20 May 2018 | 333 | 64 / 44.830 | 231 | 61 | 37.160 | 48.75 | 56.80 |
| 23 May 2018 | 144 | 20 / 17.035 | 96 | 17 | 14.430 | 15.96 | 19.67 |
| Total | 621 | 107 / 74.705 | 396 | 97 | 59.810 | 76.06 | 93.03 |

¹ Added after scoring. Keep identical comparison intervals. Average
over all placements within each that allow 3.5 seconds of follow-up
to the last mark, with one vote per interval. Weight by available
time instead and the expectation is 59.85. Thus both interval weighting
and placement within those intervals affect the difference. Even
the choice of eligible intervals depends on the observed elapsed time.

Of 621 opportunities, 66 lacked a prior start, 82 a later start, one
ran into the edge and 76 had no other usable interval, checked in
that order. The remaining 396 had 1–56 alternatives each (median
13.5, 28 had just one). The full excess of 32.295 pairs splits into

- **+3.970** observed minus the elapsed-time comparison on matched cases
- **+33.220** elapsed-time comparison minus shifts on those cases
- **−4.895** observed minus shifts on the 225 unsupported cases.

The middle term exceeds half the full excess as planned. Its signed
ratio to the full excess is 1.029 and can exceed one because the
unsupported term is negative. Omitting one date gives 0.954–1.124,
one recording 0.865–1.315. These ranges measure sensitivity to deletions.
They cannot establish a fraction of behavior explained. With only three dates the residual
even changes sign by date. On seven earlier dates the matched residual
was much larger, 630 observed vs 502.67 at the same elapsed time and
234.48 shifted. The busiest date contributed 385 of those 630 pairs.

## Where the comparison fails

- When B had already started during A, the matched count was 30 vs
  33.24 at equal elapsed time. When its last start preceded A it was
  67 vs 59.79. The comparison can absorb genuine coordination too.
- Using only the closest comparison in time gave 99 vs 97 observed.
  Excluding comparison points within 0.50 seconds of any other role's
  end left **95 vs 83.55** on 385 opportunities (58.66 shifted).
  Removing both disputed May sheets instead gave 82 vs 78.53 on 331
  (52.37 shifted).
- Counting only B's first subsequent start gave 90 vs 83.19 on the
  matched set, 49.96 shifted. The earlier shortage in
  [#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
  also remains partly unexplained. At 0.25–2 seconds (left endpoint
  excluded) the matched count was 73 vs 89.06, 105.675 shifted.
  The April contrast was slightly reversed, 5 vs 4.73.
- After scoring, use only B intervals with both the next start and
  the comparison window complete by E. Drop the requirement of a
  later B at the anchor. On 372 such opportunities we see 91 vs
  83.71, 56.11 shifted. On the 345 also in the primary set we see
  91 vs 78.03 using earlier intervals and 80.84 using both directions.
  The remaining gap is a reason to keep testing.

## A separate forward test

At the start of every quarter second from B's own start, predict a B
start in the next quarter second. Stop at its first return or ten seconds.
Each interval contributes once to the score, regardless of how many A
windows overlap. The [return clock](../current/return-clock.md)
in [#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
tested how recently another role entered, conditional on a wearer
return in (0.5, 6] seconds. We use all local roles and ask what
the ending adds once the onset is known. No role is treated as
a verified wearer. This also differs from @vezmenov's [#200](https://github.com/DenisSergeevitch/whales2human/pull/200),
which applied fixed multipliers at a single prediction time to 61 later
returns. Here the update is learned from earlier dates.

The history model uses elapsed time, B's preceding gap, recent activity
of B and of other roles, and whether another role started close to B.
Add a flag when the next bin's midpoint is in the delayed window after
any other onset plus one second. Finally add the flag based on the
actual last click. Only information dated by issue time enters the
model. The actual ending is already over 2.375 s old. Recognizing a
final click within two seconds is assumed and unverified. Even the
fact a start belongs to an annotated coda may be unavailable live.

| Date | Intervals | History | + onset timing | + actual ending | Change from onset |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 80 | 3.29814 | 3.31780 | 3.33012 | +0.01232 |
| 24 Apr 2014 | 26 | 2.34865 | 2.39027 | 2.39569 | +0.00543 |
| 29 Apr 2014 | 38 | 2.73005 | 2.71890 | 2.70395 | −0.01495 |
| 02 Mar 2015 | 1204 | 3.08818 | 3.08655 | 3.07970 | −0.00685 |
| 19 Mar 2015 | 140 | 3.06503 | 3.05686 | 3.04203 | −0.01483 |
| 26 Mar 2015 | 330 | 3.10709 | 3.09908 | 3.09377 | −0.00531 |
| 31 Mar 2015 | 239 | 3.08347 | 3.07439 | 3.07640 | +0.00201 |
| Earlier mean | 2057 | 2.96009 | 2.96341 | 2.96024 | −0.00317 |
| 12 Apr 2016 | 94 | 3.08228 | 3.07554 | 3.08854 | +0.01299 |
| 20 May 2018 | 315 | 3.32486 | 3.32222 | 3.32798 | +0.00576 |
| 23 May 2018 | 134 | 3.13692 | 3.13117 | 3.13412 | +0.00295 |
| Later mean | 543 | 3.18135 | 3.17631 | 3.18354 | +0.00723 |

Sum binary log losses in nats within each interval, average within
date and give dates equal weight. Fit ridge logistic regressions on
six dates to score the seventh and on all seven to score the later
three. The fitted ending coefficient was positive (+0.380), but wins
on 4/7 and 0/3 dates missed the required 5/7 and 3/3. The rule needed
at least 0.005 lower loss against both alternatives. It lost to onset
timing, the prespecified failure. The onset cue's small later advantage
over history reversed in development.

On the later dates dropping one recording at a time left the ending
penalty at +0.00491 to +0.00968. Dropping the disputed sheets left
+0.01016, training without 2 March left +0.00472, substituting the
training median length left +0.00881 and limiting each cue to B's
first return left +0.00364. After scoring, replacing the onset cue
entirely with the ending also lost (3.18363 vs 3.17631).

In the 1,564 later bins flagged by the ending, the three models
predicted 97.0, 103.3 and 117.3 starts. There were **88**. In the
516 bins flagged only by the ending there were 21 starts vs 35.8
predicted by the full model. In the 508 flagged only by onset timing
there were 31 vs 27.4. In S04 sw140b_Coda_25, 3.75 seconds after row
50's start, row 51 raised the estimate from 18.6% to 23.9% and row
53 began in that bin. At 4.50 seconds after row 65, row 66 raised it
from 20.4% to 26.7% and row 68 started later. These illustrate the
largest upward changes in each outcome among ending-only bins.

## Evidence limits and next test

- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.,
  Project CETI and the Dominica Sperm Whale Project. One view per
  development date as in [#129](../current/role-free.md), no spent
  F04 dates. Of 2,491 marks, five lacked positive duration and 294
  in 56 recordings failed the role or span rule. That left 2,192
  marks in 47 recordings and 6,281 opportunities, 3,350 matched.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al.,
  sw103a only, and [S04](../../SOURCES.md#s04-may-recordings),
  Gubnitsky et al., the 27 launch sheets excluding duplicate views.
  Twelve sheets (275 marks) lacked exactly the labels 0 and 1. Seven
  April recordings (23 marks) and one May sheet (six marks) failed
  the two-role or 30 s padded span rule, leaving 588 marks in 21
  recordings. As in [#108](https://github.com/DenisSergeevitch/whales2human/pull/108)
  the disputed sheets are sw140b_Coda_27 and sw143a_Coda_8.
- The forecast excludes 135 earlier and 45 later final starts without
  another mark of that role. No zero or negative intervals occurred.
  Of 42,817 earlier and 11,608 later bins, 1,825 and 474 contained
  returns. Another 232 and 69 intervals ran beyond ten seconds. The
  forecast is conditional on a later mark in the recording.
- Codex wrote the plan, analysis and separate verification. A [separate
  calculation](../../experiments/recipient_audit.py) with direct differences reproduced all 6,902 opportunities,
  including both windows and all rotations. It checked all 54,425
  bin labels and flags, then refit the models with Newton’s method.
  Predicted probabilities
  agreed within 0.000002. Recalculation checks arithmetic only.
- Whale and Focal codes are local streams. They can pool animals or
  depend on timing. We did not resolve echoes, identify individual
  whales, check direct sound paths, or measure travel time. Timestamp
  rounding to nanoseconds is computational precision. A gap in these
  annotations cannot establish silence, exposure or a deliberate reply.

The decisive test is a new encounter with independently located
callers, continuous coverage and verified arrivals. Freeze predictions
before B returns. Concentrate on times when A changes its pace and a
fixed delay from A predicts a different start from B's ordinary rhythm.

A [follow-up audit](first-return-mask.md) traced each shift to the
original timeline on the development dates. Joining the last start
back to the first reduced the expected number of quick first returns.
The later-date forecast above was unchanged.
