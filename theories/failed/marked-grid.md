# Does it help to know which click started a series?

T02 · [#794](https://github.com/DenisSergeevitch/whales2human/pull/794)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Plan](https://github.com/weals-theater/whales2human/commit/3b8b65cc961c21c2f7192ae53934d86fac3c880f)
· [Replay](../../experiments/README.md#fixed-clock-for-wearer-marks)

**The opening helped on six of seven later dates. It failed the test
on May 23.** On May 20 most of the apparent help depended on knowing
which click opened a series before the hypothetical third-click rule would flag it.
We retire the forecast. The May 23 loss itself depends on one clip.

[Update, 25 December](#one-second-without-voice-labels). The original
clock already rules out a recent wearer start. Keeping that information
out of the decision to forecast changes the sign of an opening cue.

## A clock that keeps going

In [#740](https://github.com/DenisSergeevitch/whales2human/pull/740)
changing comparison times reversed which of two cues scored better.
[#760](https://github.com/DenisSergeevitch/whales2human/pull/760)
used movement at comparison times. [#562](https://github.com/DenisSergeevitch/whales2human/pull/562)
delayed the cue but required a later return. We include the last
eligible moments even if no further series appears in the table.

At every multiple of 200 ms on the tag clock (file clock in May),
issue a forecast if the most recent marked wearer start is 1–8 s old.
Predict a **new wearer mark** in the next 200 ms. A cue means some
other voice started a series at least 200 and under 800 ms ago.
That places any predicted entry between 200 ms and one second after
the cue reached this recorder. The comparison already knows recent
click counts on both sides, including whether the cue band contains
any nonwearer click, prior activity, the wearer's previous gap and
where it is in that cycle. Only the added flag identifies a start
in that band. Coefficients can change across models.

These forecasts assume immediate access to exported role and start
labels. Assigning those may require later sound. Nonwearer pools other
voices. [#762](https://github.com/DenisSergeevitch/whales2human/pull/762)
found little cross-tag evidence for identifying the second animal.
We have no independent listener assignment or caller movement. Shared
activity, continuation of ongoing calls, echoes and selective annotation
could all matter. A missing mark cannot establish silence.

## Frozen transfer

Fit each penalized logistic model once on 16,789 clocks with 675
positive labels from seven 2014–15 dates. The onset slope was +.7488.
Use one recorder per date in [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project).
Then apply the timing models unchanged to the selected 2018 clips
in [S04](../../SOURCES.md#s04-may-recordings) from Gubnitsky and
colleagues. All dates were used in earlier research. This is an
exploratory transfer across recordings.

Gain is reduction in mean binary log loss, **nats per 1,000 clocks**,
averaging dates equally in summaries. Positive is better. The earlier
comparison places the flag one second further back. Delay requires
click three plus 100 ms by the deadline, holding the original model
fixed. Hits count positive labels on flagged clocks.

| Test day or tag | Clocks | Positives | Flags | Hits | Opening gain | Earlier gain | Delayed gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 091a | 1,091 | 48 | 50 | 12 | +0.803 | +1.033 | +0.550 |
| 097a | 311 | 12 | 17 | 2 | +1.707 | +0.935 | +1.871 |
| 100a | 510 | 21 | 29 | 1 | +0.456 | +0.242 | +0.866 |
| 103a | 1,185 | 28 | 32 | 1 | +0.316 | +0.285 | +0.857 |
| 115b | 160 | 5 | 12 | 0 | +0.289 | +0.786 | +0.629 |
| 133a | 672 | 23 | 7 | 0 | −0.162 | +0.099 | +0.468 |
| 134a | 306 | 15 | 22 | 6 | +4.509 | +1.952 | +0.751 |
| **Later S19A** | **4,235** | **152** | **169** | **22** | **+1.131** | **+0.762** | **+0.856** |
| May 20 | 2,648 | 107 | 206 | 28 | +1.892 | +0.914 | −1.619 |
| May 23 | 2,125 | 69 | 91 | 9 | **−0.247** | +0.226 | −0.172 |

Five later dates had at least ten flags and ten positives each.
The opening cleared the 0.2 gain and five-date thresholds. Its gain
was +0.568 to +1.347 leaving out any test date, with a descriptive
95% date bootstrap of +0.256 to +2.378. With lagged depth and rates
from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al. v2)
the gain was +1.102, all required samples present. Replacing 091a
and 100a by their b tags gave +0.970 on timing alone. Moving the grid 100 ms gave
+0.711. The plan also required positive transfer **on both May dates**.

| Loss per 1,000 clocks | Later S19A | May dates |
| --- | ---: | ---: |
| Training prevalence | 159.733 | 156.647 |
| History without recent nonwearer click counts | 121.943 | 136.195 |
| Same history plus opening | **120.146** | **134.108** |
| Click baseline | 121.598 | 135.090 |
| Click baseline plus opening | 120.467 | 134.267 |
| Click baseline plus earlier flag | 120.837 | 134.520 |
| Opening moved within recording label | 122.856 | 136.921 |
| Moved with both nonwearer click counts fixed | 120.554 | 135.354 |

The simpler history plus opening had lower loss than the full model
in both panels. Moving only the opening flag within a recording label
can place a start where there is no click. In an
[additional check](https://github.com/weals-theater/whales2human/commit/47da40e2176605284e908736450b57ce74d8738d)
we kept the same numbers of other clicks in the two bands (capped
at five) and averaged all nonzero rotations in each group. Only
216 of 4,235 clocks could change, with **six positives**. This left
just 0.087 between the original and the rotated loss. Most forecasts
were identical by construction. Neither comparison is a significance test.

## Selection and coverage

Of 198 later focal rows, 152 positive clocks met the age rule.
No positives occurred in the 186 clocks with a focal click in the
last 200 ms. At the other clocks the gain was +1.159. Keeping the
same predictions and filtering **after** scoring gives the following.

| Selection | Clocks | Positives | Mean gain on represented dates |
| --- | ---: | ---: | ---: |
| A later wearer mark exists | 3,990 | 152 | +1.384 |
| Last wearer mark | 245 | 0 | −1.104 |
| Next wearer start within 6 s of previous | 2,472 | 147 | +1.830 |
| Longer wait or terminal | 1,763 | 5 | −0.403 |
| Any start in the same REC from horizon through t + 10 s | 3,287 | 130 | +1.376 |
| Remaining clocks (six dates) | 948 | 22 | −0.052 |

The last-wearer intervals contributed −0.103 per 1,000 on the full
denominator. Omitting them and reaveraging raised the estimate by
0.253, from 1.131 to 1.384. If any of the 926 unbracketed
zeros could be positives, the fixed-prediction gain could lie anywhere
between bounds of −3.156 and +4.204. These bounds vary labels only.
Actual omissions could change subsequent clocks and their inputs.
Even a later mark does not prove continuous annotation.

Of 3,933 S19A rows, 157 with no role were on unused 133b. Fourteen
rows have partial click histories. Use the recorded prefix. The
[release screen](../../experiments/dive.py) cut 674 training clocks.
For May, 8 of 27 launch sheets had nonbinary or missing labels
(243 rows). We also excluded 140b clip 27 and 143a clip 8 (116 rows)
as in #562. Seventeen files contained 399 rows, 228 focal.
Audio bounds cut 32 and 101 clocks respectively. Dates, including
all microphones, stay together. Files can share context.

## Where transfer breaks

On May 23 in sw143a_Coda_7 after worksheet line 18, t = 71.4 s,
the opening flag was off. A new wearer series started on line 19
in the next 200 ms. Its probability dropped from 2.18% to 1.32%,
costing 0.501 nats. This is the largest May loss. Dropping this file
alone reverses that day's result to +0.120 per 1,000. The worst
later S19A example was line 2656 after 2654 at 14,612.6 s on 091a
(1.60% to 1.07%).

[Checks added after seeing the scores](https://github.com/weals-theater/whales2human/commit/f2029b7c501fa527c06271d5c3b6213e54ccd356)
leave the decision unchanged.

- Waiting for a third click removed 78 flags including 5 hits on
  later S19A, 115 including **21 of 28 hits** on May 20 and 65
  including 7 of 9 on May 23. With all other predictions fixed this
  cost 3.511 per 1,000 on May 20. Retraining with the delay gave
  gains of +0.491, +0.298 and +0.119 respectively, below the earlier
  flag in all three comparisons. All other inputs retain their labels.
- Shifting the May grid 100 ms gave +2.069 and −0.943. Omitting
  one training date at a time gave +1.083 to +1.155 on later S19A,
  +1.738 to +2.509 on May 20 and −0.538 to −0.142 on May 23.
- Equal-length recorded focal prefixes across same-day tags within 2 ms on
  every recorded gap implicated 45 training and 8 later rows.
  None appeared within the 17 May scoring sheets alone. Searching all 30 May
  sheets, including three other views **only for screening**, implicated
  nine scoring rows in 140a clips 15 and 16 via 140b clips 19 and
  21. Rebuilding clocks
  without disputes and refitting without them gave +1.163, +2.046
  and −0.237. This screen uses completed series. It cannot verify
  all other assignments.

The [first implementation](https://github.com/weals-theater/whales2human/commit/a3c63fc3b3b570601e339b790e4a27d8ab7a2a70)
gave +1.116 on later S19A. It stopped when a small positive gap
rounded to zero, for example 0.4 microseconds on line 3462. We now
check positivity in the source and retain ties after rounding. May
scores were unchanged. A separate implementation from the plan
agreed on all 9,008 baseline and opening losses within 3 × 10⁻¹²
nats per clock. This checks arithmetic on the same observations.

A new test needs continuous recordings with independently assigned
callers, known annotation coverage and detection times stamped
without access to later clicks. Compare the opening with click counts
and earlier activity on matched clocks where the opening can vary.

## One second without voice labels

[#2884](https://github.com/DenisSergeevitch/whales2human/pull/2884) · @weals-theater with OpenAI Codex · 25 December 2026
· [Plan, replay and contrasts](../../experiments/delayed-roles/README.md)

**Which forecasts we issued changed what an opening predicted.**
Suppose a series started half a second ago and the recorder has yet
to tell us who made it. The old clock issued a forecast only if the
wearer had gone a second without starting a series. Just seeing a
forecast would tell us that this new series was somebody else's.

Keep the previous wearer start known a second ago. Forecast every
200 ms while that anchor is 1–8 seconds old, even if the wearer
just started again. Predict the next 200 ms as before. On the same
seven later [S19A](../../SOURCES.md#s19a-retagged-deployment) dates,
we restore **753 ticks and no positive labels** to the original
4,235 ticks with 152 positives. In the 17 [S04](../../SOURCES.md#s04-may-recordings)
files we restore 862 ticks and **one** positive. That one, 101.0 s in
sw140b_Coda_25, ends in the overlapping rows 52 and 54 already
[flagged by @Waland2](may-opening.md). Keep it. Annotation gaps and
how series are defined could both suppress short returns.

The original +1.131 reproduces with its original information. Now
remove all recent voice labels from both models. Use earlier rhythm
and pooled click counts, then add just a flag for **any** marked
opening 200 to under 800 ms ago. Cross the training and scoring
rules as a follow-up. Gains are nats saved per 1,000 forecasts
against the corresponding baseline, with dates equally weighted.

| Training clocks | Opening slope | Old eligibility | All eligible now | May 20 all | May 23 all |
|---|---:|---:|---:|---:|---:|
| Require no newer wearer start | +0.990 | +0.911 | −4.633 | −4.535 | −3.061 |
| Allow a newer wearer start | −0.345 | −0.031 | +0.146 | −0.034 | +0.509 |

Once the flag can include the wearer's own start, a new series can
also mean the wearer is already busy. Adding just the information
that the wearer started in the cue band saves **7.924** on the
seven dates. Adding the other voice after that saves **0.374**,
positive on four dates. The latter adds 1.046 on May 20 and loses
0.683 on May 23. These are comparisons of forecast inputs. A whale
may know a great deal about its own activity.

**Can the first click help when roles arrive late?** Split openings
by how close the pulse spacing inside that click is to the wearer's
earlier measurements. The comparison already has pooled pulse counts.
This saves **1.503** on five positive dates out of seven. It meets the
score and sensitivity rules, but none of three planned comparisons
passes the corrected sign test. Give both models the wearer's recent
starts and clicks and the gain falls to **0.136**. That small remainder
[changes sign](../../experiments/delayed-roles/README.md#what-the-role-controls-say)
when the test grid shifts by 100 ms (−0.085). There is still
room for another voice to help. Its actual label adds **0.588** to
that richer comparison.

A stricter check found that only [three positive forecasts on two dates](../../experiments/delayed-roles/README.md#which-click-carried-the-pulse)
could distinguish the chosen opening pulse from a random choice
among clicks while keeping the number of openings fixed. All three
favored the marked pulse. This is a small target for independent
verification. The May transfer has no equivalent pulse test here.
The earlier failure stands.

For a new recording, log when a start becomes detectable and when
its source becomes known. Issue forecasts on a schedule fixed before
either label, retain intervening starts and compare first with a
wearer-only detector. Seek independently assigned pairs where several
different pulse measurements precede the target. See the
[joining guide](../current/joining-summary.md#next-test).
