# T-1943 · When is a reply late?

2026-12-27 · @ormeilu with OpenAI Codex · [#3722](https://github.com/DenisSergeevitch/whales2human/pull/3722) · Exploratory

**The exchange clock lost on five of the six dates where the forecasts
differed.** Of 139 calls, just 15 put a marked reply between the deadlines.
Using past answers gave 221.04 deg² of mean squared error for subsequent
tag rotation, against 214.07 for half the wearer's own cycle and 221.20
for movement and call history alone. We cannot tell whether B stayed silent.

## What was predictable?

In [T-1943](unanswered-turn.md), 18 of 36 apparently unanswered codas had
a listed reply between three and ten seconds later. [Changing the weighting](../../experiments/unanswered-turn/balance.md)
reversed the raw contrast when one date was removed. Related checks cover
[future pitch](https://github.com/DenisSergeevitch/whales2human/pull/2484)
and [compass and time of day](https://github.com/DenisSergeevitch/whales2human/pull/3467).
We reused all four dates and nine more spent dates. This tests a different
explanation from [B keeping its own rhythm](../current/expected-turn.md).

Take the end of a coda attributed to the wearer A. How long did it take the
same local role B to start after A in their last two exchanges? Average those
delays for deadline R. Alternatively, put B halfway through A's own cycle,
using A's last two intervals between endings (H). At the later deadline
predict the angle through which the magnetic field in A's tag frame will
change over the next ten seconds. An absent mark by a timer's own deadline
adds 5° to the same prediction from earlier rotation, pressure, calling
activity and both timers. A late start therefore counts against the
earlier deadline even if already visible when predicting.

The measurement includes tilt, misses rotation about the field axis and
can include tag slip. It avoids dependence on a compass sign, clock hour
or future pitch. A shared dive or changes in sound detection as the tag
moves could affect both calls and movement. We have no independent B
track in this analysis. See the [movement](../current/listener-summary.md)
and [pause](../current/pause-summary.md) guides.

## Where the clocks disagreed

One tag per date, fit on other dates only. Counts R only and H only give
which deadline was missed. Errors are in deg². Smaller is better.

| Date | Tag | Calls | R only | H only | Both missed | History | R | H |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106b | 0 | 0 | 0 | 0 | — | — | — |
| 2014-04-24 | 114b | 4 | 1 | 0 | 0 | 364.09 | 412.61 | 364.09 |
| 2014-04-29 | 119a | 2 | 0 | 0 | 0 | 31.75 | 31.75 | 31.75 |
| 2015-03-02 | 061b | 59 | 5 | 2 | 25 | 249.08 | 250.93 | 243.31 |
| 2015-03-19 | 078a | 12 | 1 | 0 | 4 | 122.34 | 154.61 | 154.43 |
| 2015-03-26 | 085a | 32 | 2 | 1 | 8 | 71.99 | 91.90 | 84.91 |
| 2015-03-31 | 090a | 8 | 0 | 1 | 5 | 77.31 | 55.63 | 63.33 |
| 2015-04-01 | 091b | 7 | 2 | 0 | 2 | 121.55 | 148.92 | 127.88 |
| 2015-04-07 | 097a | 3 | 0 | 0 | 0 | 117.13 | 117.13 | 117.13 |
| 2015-04-10 | 100b | 4 | 0 | 0 | 3 | 14.73 | 47.16 | 47.16 |
| 2016-04-12 | 103a | 5 | 0 | 0 | 3 | 71.71 | 72.61 | 72.61 |
| 2016-04-24 | 115b | 3 | 0 | 0 | 1 | 1191.51 | 1048.17 | 1048.17 |
| 2016-05-12 | 133a | 0 | 0 | 0 | 0 | — | — | — |
| Equal-date error | | 139 | 11 | 4 | 51 | 221.20 | 221.04 | 214.07 |

At S19A line 3411, B started 0.52 s after A ended. R expired at 0.27 s,
H at 1.96 s. Adding 5° to 23.18° hurt against 6.28° observed. On line 1981
B started at 3.29 s, past H (2.23 s) but inside R (3.53 s). Keeping the
19.33° forecast beat raising it against 15.67° observed.

Of 1,149 wearer marks, 661 failed the prefix screen, 196 lacked enough
prior calls and 132 lacked two qualifying exchanges. All 160 remaining
had timers in range and earlier sensor coverage. Shallow pressure removed
21. No missing follow-up in any class. The 139 calls span 34 tag-bouts,
with overlapping windows. Leaving out each evaluation date in turn, R
cost 2.81 to 8.43 deg² more than H. This is a sensitivity range, not a
confidence interval. The small gain over history depends on 115b where
both clocks always agreed.

## Was the reply observable by the deadline?

S19A gives labels retrospectively. Even granting them at onset, **none
of the 62 R misses establishes silence**. Among them 32 had a close
click pair in the preceding minute or through decision, seven another A
start during the reply window, four a competing other label and six no
later start beyond R in the same REC (lines 150, 151, 1538, 2807, 3081,
3212). The union was 43. Neither another annotation nor depth guarantees
an unmasked recording. We cannot check direct arrivals, echoes, clipping,
travel or hearing. [Joint wearer credits](../../tools/coda-pairs.md)
touched zero scored prefixes. Local roles may merge voices and Focal
may reflect [loudness](../current/caller-audio.md).

Of 77 R hits, 21 included an answer still underway at R. **Post hoc**,
requiring a completed answer instead of a start changed 19 R hits into
misses (another completed answer can coexist) and eight H hits. Errors
became 236.09 for R and 213.66 for H. Even a complete mark gives no
guarantee that the caller can be identified in real time.

## Attempts to overturn the result

- Rotating R flags one position within tag-bout gave 229.29. The real
  flags beat that decoy but lost to H. On 56 calls where three seconds
  had elapsed, the fixed timer gave 104.28 versus R 95.22, H 95.01
  and history 82.41. The sample and outcome differ from #1943.
- Earlier rotation gave R 369.82 versus H 365.80. R lost more on future
  motion (6.97) than on this lead (4.02). The lead ended after A started
  twice, by up to 1.13 s. Excluding lines 206 and 3208 from evaluation
  post hoc gave 368.25 versus 363.38. The lead uses later call information
  retrospectively.
- Moving sensor windows by −0.5 or +0.5 s changed zero decisions.
  R versus H gave 241.22 versus 233.67 and 215.48 versus 208.55.
  These scenarios do not bound tag processing delays.
- Removing close clicks, disputed assignments and 061b from evaluation
  left 42 calls on nine dates and five disagreements. R 209.40 versus
  H 206.81. Omitting a date now allowed anything from a 6.75 loss to
  a 3.16 gain for R.

The fixed increment failed. This cannot exclude different sizes, delays
or responses. For a new test, seek synchronized tags with continuous
audio, independent caller and attachment checks, and prior movement
for both whales. Count both kinds of disagreement before unsealing
movement. Check detectability through both deadlines even for quiet calls.

## Replay

[Plan](../../experiments/reply-deadlines/plan.md) in `ba99761e8c`, with
[implementation note](https://github.com/ormeilu/whales2human/commit/8971e10a54)
before scoring. OpenAI Codex chose the comparison, implemented it and
wrote a separate [recount](../../experiments/reply-deadlines/recount.py)
using ordered searches, cosine angles and augmented least squares.
Both recovered the same 15 lines and errors to five decimals.

Use the [S19A retagging](../../SOURCES.md#s19a-retagged-deployment)
by Assayag, Gero, Paradise and Diamant of Dominica Sperm Whale Project
recordings (separate terms unclear) and [S06 v2](../../SOURCES.md#s06-depth-and-posture)
by Jacobs and colleagues (CC BY 4.0). Put the CSV in D/S19A and the 13
swYY_TAGprh10.mat files above in D/S06. The [scorer](../../experiments/reply-deadlines/score.py)
checks all 14 SHA-256 values before parsing. No manual matching.
Tested with Python 3.14.6, NumPy 2.5.5 and SciPy 1.18.1.

```sh
python3 -I experiments/reply-deadlines/score.py D
python3 -I experiments/reply-deadlines/recount.py D
```

Expect 139, 11 dates, 62 and 55 misses, errors 221.03783 and 214.07002.
The case lines give tag, CSV line, R, H, observed delay (seconds),
history forecast and observed angle (degrees).
