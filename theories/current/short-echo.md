# T02 · A clock for the CETI example, but no disjoint pair

**Treat the 85-second example as overlapping CETI23-016.** Subtract
155 seconds from the [S120](../../SOURCES.md#s120-dominica-pulse-intervals)
arrival times to locate the clicks in [S220C](../../SOURCES.md#s220c-ceti-example).
In 75 of 76 scored windows the strongest raw sample lies within
0.25 ms of that prediction. Five pairs of regular histories ended
close enough for a possible timing forecast. All five shared a
direct pulse. There is no independent B forecast to score here.

@vezmenov · [#220](https://github.com/DenisSergeevitch/whales2human/pull/220)
· [plan and revisions](../../experiments/short-echo-plan.md)
· [replay](../../experiments/README.md#short-echo).
This is a recording link and an inconclusive [rhythm](shared-rhythm.md)
test. [#126](coda-sonar.md) found a different offset on CETI23-225.
The new match supplies timing evidence for one February excerpt.
It cannot date every pulse independently or assign a click to a whale.

## Which recording?

The Project CETI example is called Codas.wav in the first
[Zenodo release](../../SOURCES.md#s220c-ceti-example) and
Clicks_example.wav in GitHub. All bytes match. Nine one-second
windows starting at seconds 2, 12, …, 82 had no exact match
on 34 channels of 33 [remote clips](../../SOURCES.md#s62r-remote-codas).
That screen could miss gain changes or short overlaps.

The [S120 table](../../SOURCES.md#s120-dominica-pulse-intervals)
has 82,678 arrival entries across 276 CETI22 and CETI23 names.
The first second sets a noise threshold. We then used [1,41) s
to search all names and integer millisecond offsets. Count unique
rounded table times within 1 ms of a strong peak, favoring earlier
offsets in a tie for a recording. The runner-up had 22 matches.
Freeze the winner and offset before checking [41,85) s.

| Sheet A, CETI23-016 | Table rows | Matched at −155001 ms | Raw within 0.25 ms at −155 s |
| --- | --- | ---: | ---: |
| Search | 37307–37329 | 23/23 | 22/23 |
| Check | 37330–37382 | 52/53 | 53/53 |

At the frozen offset the best of 200 local shifts gave 19 later
matches (adjusted upper tail 1/201). The shifts preserve nearby
activity but can change the number of covered marks. This is a
check on alignment within one file. It gives no population interval.
Applying every other name’s own search offset gave at most 12 later
matches. The spreadsheet labels this recording 25 February 2023,
unit A, first clicks. Count the two sources together in splits.

## Why subtract 155 s?

Only one later peak fell within half a millisecond at the first
grid solution. The next two offsets tied the search score and each
had 53 later hits. We therefore checked the nearest whole second
**after** scoring. Within ±2 ms of each predicted time, locate
the largest absolute PCM sample, independent of the filter. Median
absolute errors were 2 and 5 samples at 96 kHz. Row 37319 misses
the 24-sample tolerance by three samples. Row 37330 predicts
sample 4,341,108 exactly, counting from zero. The initial unscored
second has one additional row, 37306, 15 samples off. A second
reader using the ZIP member and spreadsheet XML reproduced these
counts. Neither this refinement nor the WAV copy is a fresh test.

## Why no prediction?

The authors’ example code uses a nominal receiver depth of 15 m.
At 1,520 m/s twice that distance corresponds to just under 20 ms.
These are defaults. We do not know the actual geometry here.
Independently filter 2–24 kHz, find loud quarter-millisecond peaks,
and seek a weaker, polarity-inverted copy at 3–20 ms. Reject
ambiguous lags and reuse of earlier direct or reflected pulses.
The plan specifies all thresholds. Other pulses, internal
reverberations and changing paths could imitate reflections.

Of 1,985 peaks, 1,146 had weak matches, 211 failed the energy
test, 254 had rivals, 12 reused a pulse and 362 remained.
Classify by the sign of the largest absolute match. Compare
inverted copies outside the proposed range as well.

| Sign and lag | Marks | Edge | Too few | Irregular | Regular | Scored pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Inverted 3–20 ms | 227 | 6 | 45 | 160 | 16 | 0 |
| Positive 3–20 ms | 135 | 6 | 58 | 67 | 4 | 0 |
| Inverted 23–40 ms | 93 | 3 | 55 | 35 | 0 | 0 |

At 50 ms after B's click we would move its last gap a quarter
toward A's last gap, comparing the next detected B within two
seconds to the unchanged last and mean, reverse and rotated cues.
Each path needs three regular arrivals, A ending 100–1,000 ms
before B. Among the 16 primary histories, 11 lacked any such
earlier regular ending. All other five shared one or two arrivals
with the earlier history. For example, the histories ending at
samples 1,387,092 and 1,482,876 both use 1,387,092. These fail
even without the requirement for a still-current A or separation
by 1 ms of delay. [#188](https://github.com/DenisSergeevitch/whales2human/pull/188)
also found shared pulses in another archive.

With two artificial trains added to the same background we recovered
237 of 243 planted pulses at the exact added lag. Of 174 eligible
forecasts, 153 used planted pulses throughout. The synthetic sources
had different fixed periods. Moving toward the other raised error
31.57 → 47.31 ms over all 174. This tests the pipeline on clean
repeated delays. It cannot certify any natural assignment. Seek
synchronized second receivers and the full source recording to
validate separation before testing a response.
