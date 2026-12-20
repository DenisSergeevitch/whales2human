# T-15 · When the counts differ, which voice predicts the next call?

**Repeating the tag wearer's own count got 104 of 114 right. Copying the
other voice got 82.** In 76 cases both rules made the same correct guess.
The informative cases are the 38 disagreements: the wearer repeated its own
count 28 times, matched the other six times and did neither four times.
Retire this exact copying rule on these annotations, not the possibility of
coordination.

Consider lines 64–66 of Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue CSV (header = 1).
The wearer put five clicks into half a second. The other voice put in three.
The wearer went back to five. All three openings were clear of competing
marked trains. The opposite happened on lines 210–212: one, two, two.
There the prior wearer's second click was just 5.6 ms beyond the cutoff.
All three *whole* calls had five clicks. This is a timing test, not a
claim about matching total length.

## What was predictable

[Plan](../../experiments/count-plan.md) at `0342769`, before scoring ·
[Replay and every miss](../../experiments/README.md#t-15--copy-the-early-click-count) ·
@nickspopov · [#15](https://github.com/DenisSergeevitch/whales2human/pull/15). Exploratory extension of [T02](../current/shared-rhythm.md) and
[W03](../../discoveries/paired-starts.md). Like [#6](https://github.com/DenisSergeevitch/whales2human/pull/6), [#10](https://github.com/DenisSergeevitch/whales2human/pull/10), [#12](https://github.com/DenisSergeevitch/whales2human/pull/12),
this reuses development recordings, not independent evidence. The target
here is the exact number of marked clicks through 500 ms, onset included.

Use the existing local roles (1 = presumed wearer as in W02, >1 = other),
not timing similarity to assign voices. Sort by TsTo within tag. After a
wearer start followed 1–8 s later by an other start, freeze the count at
other onset +500 ms. Sum only within-call intervals up to that boundary.
Both forecasts condition on the **next annotated start** being the wearer,
more than 600 ms and at most 8 s after the other start. Score the same
half-second prefix there. This predicts neither entry nor absence. The
forecast needs no future count; eligibility, source audit and annotation
boundaries are retrospective. No fitting or tuning. No spent dates used.

From 3,030 marks on 13 tags, 1,897 other starts. Sequential exclusions:
1,261 without adjacent prior wearer, 327 prior outside window, 15 without
next mark in time, one tied triple, 75 intervening other starts, 92 wearer
starts already underway or too early, 12 disputed triples. Flag both views
of any same-date cross-tag equal-length train with every gap within 2 ms
(544 marks; conservative even for short patterns). The remaining 114 triples
use 307 distinct marks with 1,670 clicks on eight tags. Targets are unique;
histories overlap. Dates, not clicks or tags, are the uncertainty units.

## Attempts and challenges

| Date | Triples | Disagree | Copy hits | Own hits |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 2 | 3 | 1 |
| 2014-04-24 | 7 | 6 | 2 | 6 |
| 2014-04-29 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 66 | 23 | 45 | 60 |
| 2015-03-19 | 11 | 1 | 11 | 10 |
| 2015-03-26 | 18 | 5 | 13 | 18 |
| 2015-03-31 | 9 | 1 | 8 | 9 |

- **Primary** (`63f2ca2`): enough disagreements and dates under the plan,
  but −19.30 percentage points, failing even the direction criterion.
  Dropping one date gives −22.33 to −14.58 points; without March 2,
  37/48 vs 44/48. Two dates favor copying and four favor persistence
  (two-sided exact sign p = 0.6875 assuming independent fair date signs).
  Too few dates to establish a population disadvantage.
- **Local repertoire:** within tag and fixed minute of cue onset, rotate
  other counts by every nonzero offset, keeping wearer histories and
  outcomes fixed. In bins with at least two triples: 60/84 copy hits vs
  61 expected under rotation and 78 for persistence. The other count often
  matches even out of order. This control preserves local frequencies,
  not exact activity or posture. All triples share REC internally. Excluding
  any other train spanning any part of a prefix leaves 29/48 vs 42/48.
- **Post hoc** (`1248ee1`): initial input validation stopped at a singleton
  on line 187; retained single marks as starts and counts of one before
  scoring. Removing singletons and cases within 2 ms of timing or count
  boundaries gives 79/109 vs 100/109. Restricting instead to single-tag
  dates gives 58/84 vs 78/84. No forecast threshold changed.
- **Recount:** a separate SQLite ordered self-join with integer time units,
  cross-tag anti-join and prefix sums matched all 114 line triples and all
  three counts per triple. Same analyst and data; not replication.

Partial annotations cannot verify complete prefixes, silence, identity,
echoes or direct paths. The 100 ms buffer is on the recorder clock, not a
measurement of travel time or proof that the cue arrived before a decision.
Movement and shared state could drive both counts. This comparison tests
replacing persistence, not all possible added information. Next, on new
synchronized tags with continuous waveform coverage, verify direct arrivals
and compare a history, motion and activity forecast with and without the
other count on held-out encounters.
