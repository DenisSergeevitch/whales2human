# Can the first three clicks tell us when the other whale will call again?

**A local catalogue helped time the caller's own ending. Using that estimate
to predict the other whale's next start raised error on 10 of 12 scored
dates in the EC1 sample.** Repeating the tagged whale's last interval
gave smaller errors. Restricting the sample to [catalogued exchanges](#does-the-clan-label-matter)
changed the early result to a small gain. All five later dates still lost.

T-611 · [#611](https://github.com/DenisSergeevitch/whales2human/pull/611)
· @Waland2 with OpenAI Codex · exploratory · **retire this prediction**
· [Plan and decisions](../../experiments/dialect-clock-plan.md)
· [Reproduce the numbers](../../experiments/README.md#t-611-regional-endings-and-returns)

## Two exchanges on 1 April 2015

A coda is a short series of clicks. Suppose A is calling near B. At the
third click of A recorded on B's tag, how long until B starts another coda?
Both recorders have matching sequences for the examples below. Times are
milliseconds after click three. Each locator gives the previous B, incoming
A and next B in [Assayag et al. (S19A)](../../SOURCES.md#s19a-retagged-deployment),
counting the header as row 1.

| Tag 091b | Tag 091a | Time left for A, forecast / observed | B if it repeats its pace | B observed | B history → with local ending |
| --- | --- | ---: | ---: | ---: | ---: |
| 2740/2741/2742 | 2670/2671/2672 | 147 / 138 | 300 | **353** | 2,790 → 2,746 |
| 2758/2759/2760 | 2688/2689/2690 | 144 / 141 | 3,119 | **3,546** | 2,750 → 2,698 |

In both exchanges B had been starting about four seconds apart. By
the third click, 3.74 s of that interval had already passed in the first
exchange and only 0.85 s in the second. A's ending was almost identical.
Moving the forecast earlier helped by 44 ms in the first and hurt by
52 ms in the second. These are selected examples from one day.

## The regional prediction

This follows [shared rhythm](../current/shared-rhythm.md) and
[B's own timing](recipient-clock.md). [#274](https://github.com/DenisSergeevitch/whales2human/pull/274)
asked about the pause after a completed call. Here the forecast starts
during the opening. The target differs from [copying a rhythm](regional-rhythm.md)
and [which voice goes next](local-turn.md). We measure **when** B next
starts, conditional on a recorded return more than 0.1 s and at most
6 s later.

The two gaps between three clicks form an opening. Look up its 31 closest
historical openings by distance in log gaps. Take their median remaining
time to the last click, capped at click ten because the Dominica catalogue
stores nine gaps. A three-click coda has zero time left. Nine incoming
calls in development and one later exceeded ten clicks. This test says
nothing about the time beyond the cap.

- For the Eastern Caribbean, [Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues)
  supply 4,930 calls through 2012. The two clan labels EC1 and EC2 give
  4,109 usable EC1 calls on 78 dates and 814 EC2 calls on five dates.
  Seven EC1 openings had a gap under 15 ms.
- For the Pacific, [Hersh et al. (S02)](../../SOURCES.md#s02-pacific-codas)
  supply 20,844 of 24,237 calls through 2012. Exclude 136 with fewer than
  three clicks and ten with a short opening gap. Pool 20,698 calls across
  clans, with 220 date labels and 36 calls dated only to 1992.
- All returns come from Dominica in 2014–16. We set EC1 as the local
  reference on the 13 dialogue dates. S01 catalogue keys matched
  2,311/2,423 development rows and 580/589 later rows, all EC1.
  The separate 103a date matched EC2 on 134/134 rows. These are context
  labels. Repertoire size, year, annotation and recording method also
  differ. The two Eastern Caribbean clans share a region. The Pacific
  pool is a geographic comparison, with no Pacific recipients tested.

The **history** forecast uses elapsed time since B started and last clicked,
its prior interval and a missing indicator, last click count and duration,
both roles' start counts in 20 s, both of A's gaps and B's depth, pitch
and their two-second changes. Use ridge regression with training-set
standardization, a free intercept and penalty 0.1 on squared slopes
against mean squared error.

The **ending** forecast fits the same model to wait minus expected
remainder, then adds the remainder back. At a fixed fitted residual,
each extra 100 ms of expected sound shifts B's prediction 100 ms later.
Calibration can absorb some of that shift. The two forecasts share
the same observations at click three. The catalogue supplies a nonlinear
function of the two gaps. Clip both waits to 0.1–6 s. See the
[original plan](https://github.com/Waland2/whales2human/commit/2a566752255e9ea0bfa5418f7059f688d9d3398f)
for the failure rule and all candidate requirements.

## Results by date

Train on six development dates and predict the seventh in turn. For the
[spent dates](../../experiments/README.md#which-recordings-count) and
103a use all seven for training. This is replay on reused recordings.
Average absolute error within date, then equally across scored dates.
A positive saving favors the EC1 rule. Round after subtraction.

| Date | B tag | Returns | History (ms) | With EC1 (ms) | Saved (ms) |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 4 | 1,001.91 | 1,023.14 | −21.24 |
| 2014-04-24 | 114b | 8 | 695.21 | 723.13 | −27.92 |
| 2014-04-29 | 119b | 1 | 1,684.09 | 1,686.78 | −2.69 |
| 2015-03-02 | 061b | 80 | 1,594.58 | 1,578.84 | +15.74 |
| 2015-03-19 | 078a | 17 | 1,589.76 | 1,572.10 | +17.66 |
| 2015-03-26 | 085a | 33 | 1,106.58 | 1,119.08 | −12.50 |
| 2015-03-31 | 090b | 4 | 1,717.38 | 1,755.50 | −38.12 |
| **Development** | **7 dates** | **147** | **1,341.36** | **1,351.23** | **−9.87** |
| 2015-04-01 | 091b | 13 | 1,336.93 | 1,360.34 | −23.40 |
| 2015-04-07 | 097a | 6 | 1,368.72 | 1,370.00 | −1.29 |
| 2015-04-10 | 100b | 11 | 1,126.38 | 1,135.82 | −9.44 |
| 2016-04-24 | 115b | 3 | 1,204.39 | 1,231.80 | −27.42 |
| 2016-05-12 | 133b | 0 | — | — | — |
| 2016-05-13 | 134a | 5 | 1,573.86 | 1,588.56 | −14.70 |
| **Spent replay** | **5 scored** | **38** | **1,322.05** | **1,337.30** | **−15.25** |

Both sets cleared the planned minimums (60 returns and four dates with
at least three each, then 12 returns on two dates). A nonpositive saving
in either set retires the rule. We needed at least 10 ms improvement
in **both** to keep it. The EC1 rule won/tied/lost 76/1/70 times and
14/0/24 later. Pooling returns gave **+4.65 ms** in development because
2 March supplied 80 of 147. The pooled saving later was −15.04 ms.

**EC2 context, separate.** One return on 12 April 2016 (103a,
S19A 3100/3101/3102). A stopped at click three. EC1, EC2 and Pacific
predicted 456, 839 and 533 ms more. B returned after 2,963 ms. Absolute
errors for history, EC1, EC2 and Pacific were 497, 463, 514 and 511 ms.
The two B calls also failed the pulse check below. One case cannot
test whether the benefit switches with clan.

## Does the clan label matter?

The only incoming calls in the EC1 sample without an S01 catalogue key
match were the ten longer than the cap. In a [post hoc check](../../experiments/dialect-clock-plan.md#which-calls-have-direct-catalogue-support)
we kept the original forecasts and required **all three** rows to match
the date and clan. Errors in ms, again giving each date equal weight.

| Exchanges kept | A error EC1 / Pacific | B history → EC1 | Saved | Dates improved |
| --- | ---: | ---: | ---: | ---: |
| 135 development | 49.42 / 325.75 | 1,364.73 → 1,362.40 | **+2.33** | 3/7 |
| 36 replay | 63.47 / 351.19 | 1,319.79 → 1,335.74 | **−15.96** | 0/5 |

On 31 March the omitted 18- and 20-click calls (S19A 2298 and 2302)
cost 151 and 53 ms. With those two omitted, that date's saving went
from −38.12 to +25.71 ms on just two returns. The small early gain
misses the 10 ms criterion. It does not carry over to the later dates.
This check selects on completed calls and also changes the length mix.

## Trying to break the result

All entries are equal-date mean absolute errors in ms. The rows marked
\* were added [after seeing development](../../experiments/dialect-clock-plan.md#first-decision-and-challenges-before-the-spent-replay)
and before the [replay freeze](https://github.com/Waland2/whales2human/commit/b57b6dd9eeedb7504911a440ae8064e86f2c1cd4).

| Target and forecast | Development | Replay |
| --- | ---: | ---: |
| A remaining, EC1 / EC2 / Pacific | **77.41** / 353.64 / 310.77 | **68.77** / 244.50 / 345.64 |
| A remaining, EC1 median / two more average gaps \* | 110.37 / 361.86 | 149.80 / 120.72 |
| B wait, history / EC1 | 1,341.36 / 1,351.23 | 1,322.05 / 1,337.30 |
| B wait, EC2 / Pacific | 1,337.29 / 1,406.15 | 1,313.79 / 1,436.31 |
| B wait, training median \* | 1,326.94 | 1,379.23 |
| B wait, repeat prior interval / plus EC1 correction \* | **922.35** / 932.68 | **755.05** / 756.16 |
| Same, where prior interval observed \* | 901.37 / 912.54 | 648.76 / 649.84 |
| B wait, given actual capped A ending in advance \* | 1,377.89 | 1,341.46 |

- **A or B?** EC1 timed A well. The EC2 substitute made smaller B
  errors than EC1 in both sets. No substitute was chosen on the results.
  Only 13/147 and 0/38 B starts preceded A's capped end. Even the
  deliberately unfair last row using future information lost to history.
- **B's own rhythm.** Subtract elapsed time from B's last interval.
  Use the training median wait when no prior interval is available.
  Carry over the exact change between unbounded history and EC1
  forecasts, then clip. It hurt even restricting to observed intervals
  (127 returns on seven dates and 33 on five). This stronger comparison
  was identified in development.
- **Dependence.** Removing each date and refitting gave savings from
  −36.45 ms (omit 2 March) to −6.21. Holding out all dates of a wearer
  together gave −13.27. Dropping one date with forecasts fixed gave
  −14.46 to −5.16 and later −18.74 to −12.21. These ranges measure
  influence. Five named wearers contribute in each set, with one
  shared between sets.
- **Alignment.** Circularly shift the EC1 correction within each recording
  while keeping B and the history forecast fixed. In 999 draws, 910
  in development and 321 later did at least as well (add-one tails
  .911 and .322). Nine of 35 development recordings and two of 13
  later had only one score and cannot shift. This checks alignment
  with the target, without testing biological independence.
- **Timing.** Require over 300 ms lead and the rule still loses by
  4.82 ms on 136 returns and 15.25 ms on all 38 later. Require B to be
  the very next onset and it loses by 12.71 ms on 119 and 14.56 on 34.
- **Sensitivity.** In hindsight even the best shared multiplier from
  zero to one on the correction is zero in each set. Perfect agreement
  with the full updated forecasts could save at most 40.44 and 51.35 ms.
  A clean synthetic effect cuts error from 200 to 0 ms and constant
  waits reverse that result. But add the EC1 remainder minus 274.60 ms
  (historical median) to the real waits, clip, keep eligibility fixed
  and refit. The rule **still loses** (1,332.19 → 1,339.97 and
  1,308.71 → 1,322.93 ms). This stress test retains any existing
  dependence. The procedure can miss an added effect in these data.
  The failure cannot establish that B ignores A.

## Which exchanges counted

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) local role 1 for
the wearer B and require the focal flags to agree. A can pool other
whales. Check all views first in S19A and the overlapping S01 dialogues.
Block calls credited to two wearers on a date with equal length of at
least four clicks and every gap within 2 ms. Each release gave 47 links
involving 90 rows in development and 11 involving 19 later. Select one
tag per date. Match S01 starts within 0.1 ms to restore recording
boundaries for `sw061b00`. Keep the more detailed 100b keys.
Separately requiring both B calls long enough for the four-click check
kept all 147 early returns and 35 later on four dates. The later saving
was still negative (−12.21 ms).

Try the immediate next onset after each B start only once. Require a
valid A opening, a B start in the previous 20 s, no tied or intervening
onset through click three and no active B or B click in the last 100 ms.
Reject marks within 2 ms of another call's click at the opening or target
start, and possible echoes of the previous B within 1 s matching both
gaps to 2 ms. Use the first subsequent B within the same recording,
even if it must be rejected. The rows below are mutually exclusive
after the anchor count.

| Counts on selected views | Development | Replay | EC2 |
| --- | ---: | ---: | ---: |
| Recordings / annotated codas / reconstructed marks | 101 / 2,423 / 13,854 | 42 / 589 / 3,292 | 14 / 134 / 659 |
| **B starts considered** | **848** | **148** | **47** |
| Blocked B start | 47 | 11 | 0 |
| No immediate A | 308 | 42 | 22 |
| Invalid A or B too old | 7 | 1 | 0 |
| Tied or intervening onset | 100 | 20 | 3 |
| Blocked history | 12 | 4 | 0 |
| B active or too recent | 148 | 18 | 14 |
| Competing A marks / echo | 9 / 0 | 1 / 0 | 1 / 0 |
| No later B marked | 15 | 10 | 3 |
| B within 100 ms / after 6 s | 8 / 37 | 0 / 1 | 0 / 3 |
| Blocked or competing B target | 6 | 2 | 0 |
| Sensor coverage | 4 | 0 | 0 |
| **Returns / recordings with scores** | **147 / 35** | **38 / 13** | **1 / 1** |

The triples use 392, 96 and 3 distinct rows. A target can become the
next anchor. Invalid rows (12, 158, 0) include incomplete intervals and
all 157 rows on 133b with missing focal flags. Reconstructed marks count
positive prefixes, including incomplete calls. [Jacobs et al. (S06)](../../SOURCES.md#s06-depth-and-posture)
provide processed pressure and pitch at 10 or 12.5 Hz. Assume sample
zero aligns with `TsTo` zero. Take the last sample at or before click
three and two seconds earlier. Require finite coverage from then through
B's start. Apply the [T-37](../current/entry-motion.md) 30 s release
buffers on development tags. We have no equivalent flags for later
tags. Annotation, whole-call quality and follow-up are retrospective.
Missing marks cannot establish silence or the probability of a reply.

## Did the two releases mark the same clicks?

Five calls in six development exchanges have different click counts.
Here are the row pairs in S19A / S01 dialogues, both with header 1.
The primary score always uses S19A.

| Tag | Rows | Clicks | Affected role |
| --- | --- | --- | --- |
| 106a | 3228 / 3132 | 23 / 9 | A |
| 114b | 3415 / 3321 | 6 / 5 | Returning B and next anchor B |
| 119b | 3608 / 3514 | 5 / 6 | A |
| 061b | 1238 / 1251 | 10 / 5 | Previous B |
| 085a | 1882 / 1913 | 11 / 5 | Returning B |

For example, S19A 3415 has a third gap of only 3.9 μs. On 119b the
first two gaps agree, but S01 adds a final gap of 6.95 s. This is
also the only 119b exchange, so the paired match there depends on
which release we use. [After seeing these differences](../../experiments/dialect-clock-plan.md#quality-check-after-writing-the-report)
we kept only triples with unique same-tag onset matches within 0.1 ms,
equal wearer status and counts and every gap within 2 ms.
On 141 returns over six dates error still rose (1,248.29 → 1,257.96 ms).
All 38 later triples agreed. The EC2 day is absent from the S01 dialogues.
This audit leaves training and earlier histories as scored. The two
releases share recordings and do not independently verify boundaries.

## Could these be the same whale?

Only two development cues and six later had one matching, undisputed
focal view on another tag. Here the result goes the other way. Error
fell from 1,976.86 to 1,953.30 ms on two early dates and from 1,712.18
to 1,712.05 on one later date. In a [post hoc check](../../experiments/dialect-clock-plan.md#replay-decision-and-source-audit),
both surrounding B calls matched nonfocal calls on that second recorder
in six of the eight cases (one on 119a, five on 091a). Require the
same count and gap rule, one match each, and relative start lags within
100 ms. [The 29 April credits are uncertain](../current/voice-marker.md).
A matching sequence on two tags cannot localize the sources or prove a
direct path to B's ear.

Also check the spacing of pulses **inside** clicks, after forecasting.
With at least three usable measurements per coda, require the two B
medians within 0.10 ms and A over 0.10 ms from both. Savings were
−8.69 ms on 95 returns across six dates and −10.63 on 25 across four.
The B medians differed too much on 4 and 3 returns, and A was too close
on 48 and 10 others. [Pulse estimates vary by recorder](../../discoveries/pulse-views.md).
Neither check establishes identity, hearing or a response.

[Independent code](../../experiments/dialect_clock_check.py) worked
backwards from successive wearer starts, read decimal timestamps,
searched the historical calls separately and solved augmented least
squares. It matched all 186 triples, waits, ending estimates, observed
remainders and forecasts within 0.000001 ms. That tolerance measures
numerical agreement only.

**Next test.** Use fresh, synchronized paired recordings with independent
caller locations, pulse and arrival checks, and several dates in each
preassigned clan. Compare similar openings for which the two repertoires
predict different endings, holding B's elapsed time and recent cycle
close. First demonstrate sensitivity to planted delays at that scale.
Until then, a difference in how clans **respond** remains unresolved.
