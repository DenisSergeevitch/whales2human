# A pulse match can point to the wrong whale

@Waland2 with OpenAI Codex · 21 December 2026 · exploratory follow-up to
[T-785](https://github.com/DenisSergeevitch/whales2human/pull/785)
and [T-166](remote-voice.md) · [Plan](../../experiments/unfamiliar-plan.md)
· [Replay](../../experiments/README.md#recent-callers)

**Retire the proposed recognition rule.** We found 60 occasions
across six wearers when we could check an incoming caller against a
second tag and score the next turn. The wearer called next after
9 of 28 apparent matches to a recent caller and 4 of 32 misses.
**All nine matches preceding a wearer turn disagreed with the
second tag.** Deleting the credited caller from every reference
list left the forecast just as good. In the [two excerpts](#where-the-six-correct-names-occurred)
with correct names, the wearer never started next, even after a
miss. We cannot tell whether the whales recognized each other.

Two kinds of timing enter the tests. The gaps **between clicks** in
a short series (a coda) give its rhythm and duration. The gaps
**between pulses inside a click** can help distinguish sound sources.
We tried both, with a 30-day lookback and no entries from the
query day. “Missing” means absent from a particular set of human
labels. Changing which calls were labeled can change that answer.

## Who started the next coda?

We used [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
and [Beguš et al.](../../SOURCES.md#s58b-spectral-labels) on Dominica
Sperm Whale Project tags. Following [T-166](remote-voice.md), match
a nonwearer call on B's tag to one unique wearer call on a different
tag by click count, gaps within 2 ms each and relative clock offset
within one second. Require four or more candidate pairs per tag
direction to estimate the offset, leaving the pair out. Veto competing
wearer credits, require the other tag's wearer name to agree across
tables and count a source call once. This uses neither pulse agreement
nor who started next to find a copy.

Only 13 of 132 linked calls came from a name on the eligible list for
the preceding 30 days. All 13 were Fork on 31 March 2015, recorded
on Pinchy's tag. No receiving tag had both a returning and a missing
source. We could test what a **pulse match** predicts. The effect of
actual return is inseparable from which animals and tags were present.

Take the median internal pulse spacing of the first three clicks on
B's recorder. For each other named whale take the median of daily
medians from the previous 30 days, requiring at least five usable
codas on an enrollment day. Call it a match if the closest reference
is within .05 ms. Even if the name is wrong, our prediction was that
B would be more likely to take the next turn.

Wait 400 ms after the last click on B's tag. Given an immediate
next marked start in this excerpt within six more seconds, forecast
whether it is B's. The baseline uses both roles' prior pace, cue
length, duration, first and last gaps, and B's pressure and its
two-second change from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture).
Multiply the baseline odds by 1.5 on a match and divide by 1.5 on a
miss. Train on other development dates only. April is a previously
studied replay. All views of one day stay together.

| Date and receiving tag | B next after match | B next after miss | Baseline error | Pulse error |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119a | 1/7 | 2/5 | .12766 | .13903 |
| 19 Mar 2015 · 078c | — | 0/1 | .00311 | .00144 |
| 31 Mar · 090a | 0/6 | 1/4 | | |
| 31 Mar · 090b | — | 0/21 | | |
| 31 Mar together | 0/6 | 1/25 | .03616 | .03421 |
| 1 Apr · 091a | 3/7 | 1/1 | | |
| 1 Apr · 091b | 5/8 | — | | |
| 1 Apr together | 8/15 | 1/1 | .23707 | .19438 |
| **Pooled counts, equal-date Brier error** | **9/28** | **4/32** | **.10100** | **.09226** |

Related studies ask about [caller size](size-reply.md) and
[identifying unfamiliar five-click callers](https://github.com/DenisSergeevitch/whales2human/pull/592).
Here we test a match to **prior days** as a forecast of the next
marked speaker. The data overlap.

The three receivers with both match states all went against the
pooled comparison. The many misses on 090b and matches on 091b
make the overall rate hard to interpret. Directly checking the
assignments gives **0/6** wearer turns after correct matches, **9/22**
after false matches and **4/32** after no match. The six correct
matches are one whale on one tag pair. Zero out of six cannot
establish avoidance.

The [79-turn timing test](duet.md#did-another-whales-call-predict-b-taking-the-next-turn)
used a different signal and eligibility rule. The two sets share
one recording day (31 March 2015). No cue or next-start row
from that test appears as a cue, linked copy or next start here.
Different rows from overlapping recordings can still be related.
Keep the scores separate.

### What broke the interpretation

- On 1 April the caller on 091b was labeled TBB. All eight matches
  picked Tweak. On 091a the caller was labeled Sam and seven
  matches picked Atwood. Neither source had been enrolled. For
  example, S19A row 2737 on 091b links to 2667 on 091a. The wearer
  started next at row 2738. Take the header as row one throughout.
- Lower Brier error is better. Reversing the vote gave .11393.
  Requiring the runner-up to be ≥.10 ms away gave .09254. Removing
  the true caller with the benefit of the source label gave **.09223**.
  This last check deliberately makes correct identification impossible.
- The .00874 improvement cleared .005 but ranged from −.00258 to
  +.01544 after omitting one test date. It reversed without 1 April.
  Rotate matches within each receiving tag, linked source and excerpt.
  Votes varied in 3 of 19 blocks. **86 of 176** possible shifts, counting
  the original, did at least as well. The planned limit was 5%.
  This tests the alignment of votes with turns under local circular
  shifts. It cannot eliminate all changes in behavior within a block.

| Check | Turns | B next after correct / false match | Baseline → pulse | Shifts as good |
| --- | ---: | --- | --- | ---: |
| ≤.2 ms gap discrepancy and ≤50 ms clock residual | 36 | 0/6 and 6/17 | .07852 → .06431 | 14/40 |
| Next start ≥1 s after forecast | 55 | 0/6 and 6/19 | .06632 → .06227 | 106/160 |
| Next start itself linked on two tags | 46 | 0/5 and 6/16 | .12598 → .11194 | 16/108 |
| Keep printed pulse precision | 60 | 0/6 and 8/21 | .10100 → .09576 | 258/528 |

T-166 rounds each interval to the nearest nanosecond. Only row 2763
changed when we kept all printed digits. Its gap to Tweak is
.05000015 ms before rounding. Moving the original gate inward by
one nanosecond gives the same change. Moving it outward has no effect.
Neither version establishes a benefit from identifying the caller.

**Coverage.** Of 3,933 series, 57 failed length and 170 failed
timing or role checks. Among wearer marks, 109 had disputed credit
and 120 lacked an agreed name, leaving 1,179. For other marks,
2,133 had no twin, 20 had ambiguous matches, nine lacked good
credit and four lacked clock support. Among the 132 linked series,
26 overlapped the cue start, 27 had the next start underway,
11 reached an excerpt edge, four were too late, three had uncertain
history and one an uncertain next mark. All 13 wearer outcomes had
a focal mark in the second table, three without a name on 119a.
There are 60 distinct next starts, **31 also used as later cues**.

The forecast is conditional on annotation and an available turn.
The clock check uses the surrounding exchange retrospectively.
Neither a matched tag nor a 400 ms margin demonstrates hearing,
a direct acoustic path or the start of a decision. The receiving
recorder supplies the local click times, so we do not infer arrival
from the other tag's clock. We cannot infer silence outside a mark.
The tables may share evidence used to assign the caller.

### Where the six correct names occurred

On 31 March 2015, Pinchy's tag (090a) recorded 13 calls linked
to Fork's tag (090b). Row 2075 overlapped an earlier mark. Rows
2155 and 2162 ended excerpts. The [post hoc recount](../../experiments/README.md#march-blocks-and-clocks)
kept all ten eligible forecasts. A correct name means agreement
with the second tag's attribution.

| Excerpt on 090a | [S19A](../../SOURCES.md#s19a-retagged-deployment) cue rows | Pinchy next after correct match | Pinchy next after miss |
| --- | --- | ---: | ---: |
| `sw090a003_21341` | 2150–2153 | 0/1 | 0/3 |
| `sw090a003_21380` | 2156–2158, 2160–2161 | 0/5 | — |
| `sw090a004_29912` | 2231 | — | 1/1 |

**Both excerpts with correct matches fall in the first window
below.** Pinchy was next on **0/9** eligible turns there. Removing
the credited caller changed just those six correct votes across
the full 60. The later miss links row 2231 to 2518. Pinchy's
marked start at 2232 followed the forecast by 0.859 s.

We grouped turns by receiver, credited source and excerpt.
Across all dates, only **one of 19 blocks** had both wearer and
nonwearer starts next. In that block (`sw119a001_2890`, 29 April
2014), the wearer started next after 1/7 matches and 1/4 misses.
All seven matches disagreed with the source tag. Shifting votes
can change the score even when the outcome stays constant,
because baseline probabilities differ by turn.

**Finding the recordings.** Use local seconds on each tag. The
last column is the difference between linked *cue onsets* in
the two annotations, in seconds.

| `sw15_090a` | `sw15_090b` | Eligible cues on 090a | 090a minus 090b |
| --- | --- | ---: | ---: |
| 21325–21425 | 19875–19975 | 9 | 1449.7137–1449.7166 |
| 29900–29940 | 28450–28490 | 1 | 1449.6632 |

Adding each tag's listed start time puts the same events almost
an hour apart (3599.66–3599.72 s). See [#345](https://github.com/DenisSergeevitch/whales2human/pull/345)
and [#979](https://github.com/DenisSergeevitch/whales2human/pull/979).
For 170 shared coda keys on this date, [S58B](../../SOURCES.md#s58b-spectral-labels)
repeats the tag-on times and yields the same elapsed times to
within 1 ns of the printed values. That agreement measures table
consistency. It cannot calibrate either clock.

The [S06 deposit](../../SOURCES.md#s06-depth-and-posture) has 10 Hz
sensor records for both tags. All 30 WAVs are from an array on
13 April 2018. The [S07 clips](../../SOURCES.md#s07-wham-clips)
lack deployment clocks. We found no synchronized stereo for these
windows. To check the labels, mask names, votes and outcomes,
verify the sample clocks and direct arrivals against echoes, and
locate sources independently before comparing attributions.
That would check the measurement. Testing behavior still needs
new encounters.

## Does an unfamiliar rhythm mean the caller is missing?

The earlier [30-day test](duet.md#what-held-over-days)
asked about a particular rhythm. Six of its seven missing 1+1+3
groups actually had **a different rhythm on file** in the same unit
one or ten days earlier. Only the 1 February 2005 group lacked all
recent labels. The six groups represent three whale-days. For 5R1,
one of four absences had a recent entry in another type. These are
changes of question, leaving the type-specific scores intact.

| 1+1+3 date | Groups absent for this type | Prior entry in any type |
| --- | ---: | --- |
| 1 Feb 2005 | 1 | None |
| 4 May 2008 | 1 | 3 May, including 5R1 |
| 11 Feb 2010 | 3 | 1 Feb, including 5R1 |
| 4 Mar 2010 | 2 | 3 Mar, including 7D1 |

We used the recording keys from [Diamant et al.](../../SOURCES.md#s82r-recording-identifiers)
and checked them against [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues).
These are shared field records. Of 4,930 historical entries, 3,311
lacked a four-digit name. All 1,619 named entries (23 names) agreed
on key, name, date, social unit, click count and gaps. Membership
uses all these names. For profiles we removed six disputed calls
(different names, same date, each gap within 2 ms), one exact
repeat and 47 noise labels, leaving 1,565. We excluded 31
recording groups with no recent same-unit names and two with one.

At the end of each remaining date × unit × recording, ask if any
eligible call comes from a name missing on days 1–30 before.
We get the unit and assigned call types but no speaker count,
names or grouping for the query. For each prior name use its latest
eligible date for that type and click count. Average centered log
gaps and log duration. Flag if **any** call has no such reference
or its nearest distance exceeds .10. The squared distance adds mean
squared error in centered log gaps to squared log-duration error.
The comparison just asks if a type is missing.

| Alarm | Hits /16 | False alarms /32 | Sensitivity | Specificity | Balanced |
| --- | ---: | ---: | ---: | ---: | ---: |
| Missing type alone | 11 | 9 | 68.0% | 83.1% | **75.5%** |
| Add spacing | 15 | 24 | 90.0% | 23.9% | 56.9% |
| Add duration | 15 | 20 | 90.0% | 37.5% | 63.8% |
| Add both | 16 | 26 | 100% | 21.7% | **60.8%** |

Average recordings within date for each class separately. Then
average dates, then the two rates. There were 10 dates with
missing names and 18 with only returning names, 26 dates in all.
Unit F accounts for 13/16 and 22/32 recordings respectively.
We required 75% on each rate and ten points better balanced
accuracy than missing type alone. Removing any date from scoring
left a deficit of 11.8–18.5 points, any unit 12.9–18.5 points.

- The 48 recordings contain 85 labeled caller groups and 953 calls.
  Seven recordings contain only missing names (8 groups, 79 calls),
  nine both (18 groups, 259 calls) and 32 only returners (59 groups,
  615 calls). Six of 11 missing whale-days had older entries.
  The alarm flagged 139/201 calls from missing names and 376/752
  from returners. Of the latter 752, just 251 received a correct
  name. The 62 accepted calls from missing names got wrong names.
- In seven of nine mixed recordings both classes triggered alarms.
  Comparing the fraction flagged per caller, the missing name
  ranked higher 60% of the time vs 72.5% for missing type alone
  (ties half, equal recordings within four dates). Only three
  recordings had both classes in the **same** type. Two involved
  type 699, labeled noise in S01. In the other, 1+1+3 on 1 February
  2005, the rule flagged **3/12 missing vs 10/12 returning**.
- Longer recordings invite extremes. Draw one call uniformly per
  recording, keeping its original target. Expected balanced accuracy
  was 62.2% vs 65.6% for missing type. With three without replacement
  or all if fewer, 63.0% vs 72.3%. Ranking recordings by the fraction
  flagged gave date-weighted AUC .713 vs .799.
- Ignore the 103 calls without a matching type and 47 recordings
  remain. Even choosing the cutoff afterwards, the best specificity
  at ≥75% sensitivity was 21.7% against the original labels. Rebuild
  truth on supported calls alone and the limit was 45.8%.

### Could any weighting rescue the rule?

We gave timing a considerable advantage after seeing the results.
Allow **any** shared decision boundary where a rejected reference
stays rejected as either error increases with the other held fixed.
Keep missing types as automatic alarms and the same profiles and
any-call rule. The best improvement was **five points**, half the
target. Without 3 March 2010 it was **zero**.

There are only five extra positive recordings to catch. Choose one
triggering call for each desired hit, or skip it. Reject all its
references and every pair of errors at least as large on both
coordinates. The union of those rejections is allowed and suffices
to retain the hits. Any other rejections can only incur costs for
that selected set of hits. Enumerating these choices gives the exact
in-sample optimum. For example, catching the 11 February 2005
recording starting at key 902 forces at least 13 additional false
alarms. A single common cutoff of .6322023 (use the unrounded value
in the replay) already attains the primary optimum.

| Type assignment | Calls tested | Type only | Fixed timing | Best possible | Gain without 3 Mar |
| --- | ---: | ---: | ---: | ---: | ---: |
| S82R | 953 | 75.53% | 60.83% | 80.53% | 0 |
| Both retain, S82R types | 890 | 78.31% | 60.83% | 80.81% | 0 |
| S01 types | 905 | 77.61% | 60.83% | 77.61% | 0 |

The two extra hits are both ID 5561 on 3 March. Key 1454 has
two gaps shorter than 7 ms and is type 699 in S82R. S01 labels
all 36 named examples of that type as noise. At key 1474 the
1.524 s coda shares S82R type 8I with two references lasting
.354 and .366 s (1209–1210). S01 puts the query in 8R and
the references in 8i. A clustering label alone cannot establish
recording quality. This result leaves open type-specific thresholds,
better measurements and rules that need agreement across calls.

## What if we get a whole deployment and more acoustic detail?

We granted the strong hint that all query calls in a group came
from one tag wearer. Require agreement on 1+1+3 and complete pulse
and [spectral measurements](../../SOURCES.md#s182c-click-spectra).
Of 758 candidate codas, seven disagreed on type and one lacked
measurements. Only one deployment with an eligible query and at
least two recent names **in the same unit** remained, a return.
Pooling units gave ten tests with at least two earlier profiles.
Eight other deployments lacked that many references.

| Cue | Closest name right /3 returns | Right below every absent score | AUC for detecting absence |
| --- | ---: | ---: | ---: |
| Timing | 1 | 0 | .267 |
| Pulse spacing | 3 | 0 | .833 |
| Spectrum | 2 | 1 | .633 |
| All three | 2 | 1 | .800 |
| Unit missing from prior list | — | — | .900 |

AUC asks how often the nearest distance was larger for a missing
name than for a return, weighting dates equally per class, ties half.
Three return dates represent only **two** whales, Fork twice and TBB
once. Seven absent queries span five dates. At .05 ms, pulse
spacing accepted two returns and two absent names. Sam's pulse
median matched Atwood's exactly at the stored precision. Any
nonnegative cutoff accepting a return also admits Sam.

On the only shared date, 31 March 2015, the combined score put
absent Pinchy **closer** to Fork (.323) than returning Fork was to
its own profile (.444). Pulse spacing alone ranked them correctly.
Requiring three calls per profile lost TBB's return and gave .850
for the combination vs .900 for unit alone. Restricting to at
least one same-unit profile left three returns and two absences.
Timing and pulse each ranked these five perfectly, but four queries
had just one candidate and timing chose Sam for TBB in the fifth.
The pulse gate kept two of three returns and rejected both absences.
A promising comparison to repeat, with too little coverage for a
verdict. These are wearer recordings. Tag placement and the
transmission path may affect the spectra.

## One changed partner in Mauritius

A separate archive search by the second Codex agent found two
labeled exchanges with usable plots of the gaps between clicks.
Use only the [18 May 2023 panel](../../SOURCES.md#sm18-mauritius-enrollment)
as the gallery. Delphine and Chesna are labeled there. Two days
later the [20 May panels](../../SOURCES.md#sm20-mauritius-changed-partner)
show Delphine with Caroline. Caroline is absent from this one
reference clip. [Viethen](../../SOURCES.md#sm19-intervening-exchange)
already reports her on 19 May. This deliberately narrow comparison
does not enlarge the 30-day sample.

Keep isolated, eight-click codas. Four earlier Delphine codas give
a single mean reference. The later plot labels all six tests as
cluster 8.7. We saw the colors and shapes before extracting scores.
At .10 the rule accepted just **one of four Delphine calls and one
of two Caroline calls**. Always accepting gave four and two.
Granting two isolated eight-click Chesna codas as another reference
left the combined decisions unchanged.

| GX011684 coda | Assigned source | Distance to Delphine | Conservative range at ±2 pixels per gap |
| --- | --- | ---: | ---: |
| 710 | Delphine | .061 | .000–.164 |
| 713 | Delphine | .233 | .160–.318 |
| 718 | Delphine | .242 | .161–.338 |
| 719 | Delphine | .206 | .131–.295 |
| 723 | Caroline | .148 | .061–.249 |
| 724 | Caroline | **.053** | .000–.137 |

Even the upper limit for #724 is below the lower limits for #713
and #718. No distance cutoff can separate the speakers here.
At ±1 pixel #724 stays below .10 and #723 stays above. #710 is
uncertain. At ±2 pixels both Caroline decisions are uncertain.
The three large Delphine misses persist. Dropping any one reference
leaves all six central decisions unchanged. Spacing alone gives
the same decisions. Duration alone accepts one Delphine and both
Caroline calls against Delphine alone.

[Source attribution](../../SOURCES.md#sm26-speaker-method) used
within-click pulses. We kept them out of this comparison. Timing
may enter the original segmentation. We cannot independently
localize these sources or confirm a visual check on each call.
[Partner age and relationship](../../SOURCES.md#sm24-partner-context)
also change, from mother and juvenile to two adults. A shift
with context could look like a change of caller.

## What evidence would change the conclusion?

Follow the **same recipient** across several encounters containing
both independently identified returners and callers absent from
a frozen, well-covered reference period. Include similar-sized
whales using the same rhythm. Keep raw synchronized channels to
check direct arrivals, alternative sources and behavior already
under way. Score unknowns as well as accepted names on a fresh
date. Only then compare the recipient's next turn with and without
the caller measurement, keeping its own recent behavior and shared
context in both forecasts.
