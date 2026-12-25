# T02 · Should the next interval move toward a second train?

@vezmenov · [#456](https://github.com/DenisSergeevitch/whales2human/pull/456)
· [Plan and decisions](../../experiments/four-channel-plan.md)
· [Replay](../../experiments/README.md#four-channel-pace)

**Do not use the quarter step.** For overlapping trains the
strong-peak test is inconclusive. Only two new dates met the
three-case minimum, both with larger errors. Across earlier
turns the same forecast failed on 144 targets over three dates.
The most useful warning comes from 1995. Shifting just one
microphone by a second left as many apparent overlaps as the
original alignment.

## Data outside the recent tag recordings

Use William Watkins and colleagues' [S63W](../../SOURCES.md#s63w-watkins-database)
recordings curated by WHOI with the New Bedford Whaling Museum.
Thanks to @vsem-azamat for locating the archive in
[#63](https://github.com/DenisSergeevitch/whales2human/pull/63).
I searched the inventory for demultiplexed coda cuts with four
channels, without looking for any of the annotated targets of
that recount. No joins to published coda labels. Time in these
files is playback time at nominal sampling rate. Common tape
speed errors can scale intervals.

There are 39 synchronized groups (156 distinct FLACs) across
nine dates, about 100 minutes counting each group once. Every
cut on 2 April and 14 October 1990 is development, including
three additional 90010 cuts. I had seen peaks and delays in
90007007. The other seven dates (25 groups) are outside the
44 channel files used in #63. They were kept apart until the
detector, forecasts and deletion tests were fixed. A cut can
contain several animals, and a date several cuts from the same
exchange. The selection favors coda activity. No evidence that
these are seven independent social groups.

- Exclude the group starting 90039002. Its header says 43,900 Hz.
  The three other files say 40,000. The separate channels are
  **exact** copies of four interleaved streams in 90039001,
  starting at zero-based samples 3 to 6, stride 4, for 3,306,175
  frames each. The catalog duration agrees with 40 kHz. At that
  rate this group adds zero primary scores in either test. At
  the weaker setting it gives 21 prior cases, 96.307 → 96.379 ms,
  counted separately. The same check on 90007006 uses offsets
  4 to 7, matching all 5,547,569 frames per channel.
- On 84018007–9 nominal metadata rates of 160 kHz conflict with
  the four 40 kHz headers. Durations support the headers. The
  duration field for 90046007 differs from the audio by 10 s.
  Its cut endpoints agree with the audio. Neither group supplies
  a score at either threshold. For 9006500C the file and duration
  field agree but the cut endpoints span nine seconds less. I used
  the file clock. It supplies one weaker prior case, no strong
  case. Its neighboring cuts are over nine seconds away on
  either reading. Discarding the initial two seconds
  also removes a .938 s intersection between cuts on tape 90065.
  This cannot exclude repeats elsewhere across tapes.

## Forecast before the next reference peak

Detect peaks separately on each channel. After a causal 2 kHz
high pass require a local maximum of trailing half-millisecond
RMS within ±10 ms, over six times the median in the preceding
complete two-second block. Use channel one as reference. Require
three consecutive marked peaks B with gaps 60–450 ms. On each
other channel require a unique corresponding triple within
±75 ms whose three delays span at most 2 ms. Use each median
delay to check for intervening peaks matching all channels.
Discard ambiguous triples. See the [scorer](../../experiments/four_channel.py)
for the full selection.

Take the latest A triple ending between B1 and B3 with at least
20 ms lead on B3. Require disjoint peaks and A and B median
delays differing by at least 8 ms on at least two channels.
No selection by how similar A's rhythm is to B's. Issue at
B3 +85 ms, allowing for the delay search and peak decision.
Predict the reference gap from B3 to the next peak matching
B's delays within 2 ms. Require complete search coverage and
that this gap exceed 85 ms and be at most 450 ms. The estimand
is conditional on a detectable continuation. An earlier arrival
at the whale is possible. No silence or hearing inference.

Predict B's mean of its last two intervals, or move a quarter
of the way to A's corresponding mean. Floor each forecast at
85 ms. Score mean absolute error in ms, averaging cases within
date then dates equally. Shared tempo, a missed click or two
paths from one source could all mislead this test.

## Development and changes before transfer

Of 5,892 strong reference peaks, 1,356 had unique triples.
Only one yielded an overlapping comparison. Its error rose
from 8.788 to 31.681 ms. A weaker mark may precede the target.
The differences in delays relative to channel one were 1684,
1691 and 1693 samples. Dropping channel one left only .225 ms
of separation on the other three. This prompted the deletion
control below.

I added a separate **prior** comparison, changing A's last
mark to 20 ms–8 s before B1. Of 24 opportunities, 15 had a
continuation. Error fell from 68.138 to 62.217. Two A triples
supply all 15, one eleven times and one four times. Rotating
A inside each cut does nothing. B's last interval gave 44.537,
extrapolating half the latest change gave 41.524. This set the
development-selected rivals to B mean for overlap and half-trend
for prior. The tests can reuse B targets. Never sum them.

## Seven held dates

Among 65,212 strong reference peaks, 64,269 had no triple and
127 had multiple. Counts are before and after the partner and
follow-up checks. A scored row is one next interval, often
sharing a prefix with a neighboring row.

| Date | Groups | Unique B | Overlap candidates → scored | Prior candidates → scored |
| --- | ---: | ---: | ---: | ---: |
| 1972-08-06 | 2 | 169 | 11 → 7 | 107 → 78 |
| 1984-03-20 | 2 | 43 | 0 → 0 | 0 → 0 |
| 1984-03-21 | 2 | 70 | 0 → 0 | 0 → 0 |
| 1990-10-15 | 1 | 81 | 0 → 0 | 0 → 0 |
| 1990-10-19 | 6 | 170 | 6 → 1 | 69 → 16 |
| 1990-10-22 | 7 | 79 | 0 → 0 | 0 → 0 |
| 1995-04-27 | 5 | 204 | 69 → 24 | 136 → 50 |

Of 816 triples, 730 lacked an overlapping A, 45 had no next
match, seven had one before 60 ms and two more by issue. Prior
lost 504, 132, 26 and nine respectively and one at the cut edge.
No further losses to ties or reused target marks.

| Test and date | Improved / scored | Distinct A | B mean | Quarter step | Last | Half-trend |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overlap 1972 | 0/7 | 6 | 25.198 | 81.274 | 23.750 | 40.030 |
| Overlap 1990 | 1/1 | 1 | 13.313 | 7.400 | 113.175 | 213.038 |
| Overlap 1995 | 11/24 | 20 | 99.633 | 106.516 | 113.326 | 145.873 |
| Prior 1972 | 20/78 | 17 | 20.548 | 38.364 | 19.148 | 21.848 |
| Prior 1990 | 11/16 | 14 | 43.918 | 52.532 | 59.330 | 76.436 |
| Prior 1995 | 32/50 | 29 | 102.408 | 93.439 | 109.275 | 142.806 |

On 7200900L at sample 1410470, A averaged 432.225 ms and
B 130.900. The quarter step predicted 206.231. The next B
gap was 117.150. Both histories were available before issue.

Use dates with at least three scores. Require three such dates
and 20 targets. Overlap gives 62.416 → 93.895 on 31, below
date support. Prior gives 55.624 → 61.445 on 144. The latter
beats the selected half-trend (80.363) but loses to the planned
B mean. Savings after omitting 1972, 1990 and 1995 are +.177,
−4.424 and −13.215. The whole-date sign-flip upper tail is 6/8.
Retire this prior-turn version by the frozen rule, with no
claim that an effect has been excluded.

## Attempts to explain the losses

- Rotating intact A histories independently within cuts, including
  zero shifts, gives upper tails 1 and .848 for overlap and prior
  (999 draws plus observed). Two singleton cuts in the first
  comparison. Reversing the step gives errors 73.751 and 73.818.
  Moving toward the development median B pace instead gives
  72.518 and 59.338.
- Prior with no reused reference marks gives 64.773 → 68.601
  on 39. Requiring all channels to see the target after issue
  gives 54.271 → 58.292 on 139. Requiring completion of A before
  any B1 gives 55.911 → 61.089 on 139. No pair had both gaps
  within 2 ms of each other. Removing earlier weak matches gives
  53.361 → 59.526 on 142.
- Requiring 8 ms separation on **all three** lags relative to
  one reference actually favors the prior step (59.322 → 57.394
  on 101). But a single reference error can change them all.
  Include zero for the reference in the vector of A minus B
  delays. Drop each channel in turn and require the remaining
  range to stay ≥8 ms. On 62 prior cases this gives 54.075 →
  76.348. On 18 overlaps it gives 69.891 → 72.065.
- Lowering the threshold to 3× after the development miss gave
  seven development overlaps, improving 159.302 → 137.538,
  rotation tail .490. On the other dates 76 overlaps score, two
  below the date minimum. The remaining 74 across three dates
  give 73.183 → 87.677. Dropping 1972 flips saving to +4.558.
  For 363 prior cases on five dates, 63.104 → 66.883. Dropping
  1972 flips saving to +1.027. These are sensitivity checks.

## One suspect channel can survive four-channel matching

Displace channels two through four by +1, +3 and +7 s around
each cut. Neither strong-peak test scores a single case. Yet
shifting **only channel one** by +1 s leaves 25 scored overlaps
and 31 prior cases across held dates. Three aligned channels
can supply real structure and the fourth can match by accident.

After scoring I found strong peaks near 60 Hz. In every 1995
group, two channels have a majority of successive intervals
within .5 ms of 1/60 s. In 95001002 this is 21,380/23,240.
None of the other dates has a channel passing that majority
check. The mechanism behind the periodicity is unknown.

I repeated the reference displacement by ±1.007, ±2.021 and
±3.043 s to avoid exact cycles. In 1995 the resulting counts
span 15–38 overlaps versus 24 aligned and 22–46 prior versus
50 aligned. For 1972 all six shifts give zero overlaps and
at most one prior versus seven and 78. These counts challenge
the channel assignments. They cannot tell which individual
matches are false.

A second implementation rebuilt the peak and path decisions
from the audio with a direct-form filter, a separate lag search
and integer loss arithmetic. It verifies all scored rows, flags
and the two main errors per date under both settings. The next
test should separate paths without using a common reference,
check the malformed or periodic channels first and require
a continuation visible on an unused sensor. No evidence here
establishes individual whales, a response or a joint decision.
