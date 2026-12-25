# Plan: after one whale speeds up its clicks, does a whale in another direction speed up next?

@maxim-k with Claude Code (Claude Fable 5.2). December 23, 2026. This plan and the code beside it go into the repository before the fetch of any held-out recording. The rules come from the season of 2018 to 2019 at one site, and this plan reports that season as exploratory.

## Question

A hunting sperm whale clicks about once or twice a second. When it closes on prey, the gaps between its clicks get shorter. **When the click train of one whale speeds up, does a whale in another direction speed up 3 to 30 seconds later more often than its own rhythm gives?**

| Explanation | Speed-ups of the other whale after a speed-up |
| --- | --- |
| The other whale listens and goes for the same prey | More often in the next 3 to 30 s than at shifted times, and more often than 63 to 90 s later |
| Both hunt in the same patch of food | More often in both windows alike |
| Each hunts for itself | As often as at shifted times |
| One sound reaches the recorder twice | More often only within the first second or two, and only for whales in nearly one direction |

## Closest work and what is new

- [T-1152](../../theories/current/adeon-onsets.md) asked this question on the same archive and stopped for lack of data. Its 72 reserved recordings gave 2 of the 40 outcomes that it needed. This plan copies its definition of a speed-up and its rule for how far apart two whales must be. It replaces the matched forecast with a count against shifted times, which needs no model, and it reads every recording that the repository lists with two tracked whales.
- [T-2066](https://github.com/DenisSergeevitch/whales2human/pull/2066) and the first check of T-429 asked the same for marked feeding buzzes on tagged pairs: 773 buzzes, +2.0 points, p = .73. This plan copies their window of 3 to 30 s and their later window of 63 to 90 s. Two tags have two clocks. One recorder has one.
- [T-1060](../../theories/failed/adeon-3d-listener.md) scored the turn of a neighbor after a speed-up or a pause on 26 recordings.
- [#2069](https://github.com/DenisSergeevitch/whales2human/pull/2069) found that whales start and stop clicking independently and keep their pace and loudness when another whale starts or stops. It does not score speed-ups.

No open pull request on December 23, 2026 states this test. The check covered titles up to #2405.

## Why speed-ups and not feeding buzzes

The first idea was to use the feeding buzz itself, a run of clicks 15 to 120 ms apart. On the 317 development recordings it failed as a measurement, before any test of whales.

- A run was at least 8 clicks from within 10 degrees of a tracked whale, with gaps of 12 to 120 ms that change by 35% at most from one gap to the next. The search kept clicks down to 7 dB over the noise.
- It found 328 runs. A whale that buzzes stops its slow clicks. Here the slow clicks of the tracked whale went on during the runs, at 1.3 to 1.6 a second against 1.1 to 1.3 in the 10 s before. So most runs are clicks of several sources that happen to line up, not buzzes.
- With a cone of 6 degrees the count fell to a third, as the area of the cone does.
- One clear buzz of 88 clicks at 28 ms was 26 dB weaker than the slow clicks of that whale. At that level a buzz is below the noise for most whales here.

A speed-up of the slow clicks is loud enough to track. It is a pattern in the gaps and need not be a prey capture, as T-1152 notes.

## Data

Seafloor recorders of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) with four hydrophones at 16 kHz, in recordings of nine minutes. [`fetch.py`](fetch.py) streams each recording, keeps a click table, and stores no audio.

- **Development**, seen: the 317 recordings of recorder AMAR384 at Blake Escarpment that [`first-pairs.csv`](../adeon/first-pairs.csv) lists, November 20, 2018 to November 11, 2019, 38 days. [List](development.csv).
- **Test**, not fetched yet: the 168 recordings of recorder AMAR705 at Blake Escarpment in [`heading-pairs.csv`](../adeon/heading-pairs.csv), January 13 to October 24, 2020, 27 days, and the 40 recordings of recorder AMAR509 at Savannah Deep in `first-pairs.csv`, November 30, 2018 to August 1, 2019, 13 days. [List](test.csv).
- The two lists come from the tables of @abarsegov and name the recordings where his tracker found two whales together. That choice does not use speed-ups.
- No date is in both sets. The test season at Blake Escarpment starts two months after the last development day. Savannah Deep is another site. The whales of the two seasons at Blake Escarpment may be partly the same animals.
- Four more recorders in those lists have 2 to 10 recordings each. The test leaves them out, because the array fit needs more.
- Other work has read the test recordings for other questions: the shared course and depth, #2069, T-1255 and the newcomer test. T-1152 and T-1060 looked at speed-ups on [10 of the 40 test recorder-days](earlier-days.txt). One planned run leaves those days out.

## Rules

Clicks and whales
- `lander.detect` finds clicks in 2 to 7.6 kHz. `lander.whales` builds one train for each whale from the clicks at least 11.8 dB over the noise, with the defaults of [`lander.py`](../adeon/lander.py). The array fit of a recorder uses its own listed recordings. The result page names and leaves out a recorder if fewer than 90% of its fit clicks lie on the ellipsoid.
- A recording enters with 100 to 40,000 such clicks.

Speed-up, after T-1152
- Six gaps in a row with a median of 0.40 to 1.50 s, each within 30% of that median. T-1152 says "six regular gaps." The 30% is this plan's reading and the only one tried.
- Then three gaps with a mean of at most 0.72 of the median. Each is at least 0.06 s and at most 0.85 of the median.
- The time of the speed-up is the click before the first short gap. A whale has no second speed-up within 15 s.

Pair
- Two trains of one recording, each with a median gap of 0.3 to 2.0 s.
- Their common span, from the later first click to the earlier last click, is at least 180 s.
- On every second of that span they are at least 15 degrees apart in space and 10 degrees in azimuth, as in T-1152.

Cue and outcome
- Caller: the whale that speeds up. Recipient: the other whale of the pair. Each whale of a pair gives cues in turn.
- A cue is a speed-up in the common span with 30 s of span after it. Prediction time is the cue.
- The other whale follows the cue if it starts a speed-up 3 to 30 s after it.
- All times are arrivals at the recorder. The window skips the first 3 s because of echoes and of the unknown travel times.

Score
- The count of followed cues over all pairs, against the same count with the speed-ups of the second whale shifted in time. A shift is one number for a pair, drawn evenly from 45 s to the span less 45 s. Shifted times wrap inside the common span. 2,000 draws, seed 20261223.
- p is two-sided: the share of draws at least as far from their mean as the real count, with one added to both parts.
- Effect: followed less expected, as points of 100 cues. The 95% interval draws the recorder-days again 4,000 times.
- The same count for 63 to 90 s after the cue.
- Power: the check adds a speed-up of the other whale 3 to 30 s after 5%, 10% and 20% of the cues, 100 trials each with 300 draws.

## Note of December 23, 2026, before the test recordings had tables

A second program, written from this plan alone, reached every development count. Its author listed what the plan leaves unsaid. The code already worked this way, and no rule changes.

- The array fit uses the recordings with 30 to 40,000 clicks of 11.8 dB or more, in the order of their names. It runs `fit_array`, `fit_up` and then `refine_up` twice, as the `track` stage of [`scan.py`](../adeon/scan.py) does.
- All limits include their end values.
- The three short gaps come straight after the six even gaps. A speed-up within 15 s of the last accepted speed-up of that whale does not count.
- The median gap of a train is the median over the whole train.
- The check of the separation takes the directions at the start of the common span and every second after it. Azimuth and elevation come from the clicks on both sides by a straight line.
- A cue for the window of 63 to 90 s needs 90 s of common span after it.
- A cue counts once for each pair. A speed-up of a whale that is in three pairs gives three cues.
- A cue counts as followed once, however many speed-ups fall in its window.

## Prediction and verdict

The expected result is no difference. The verdict follows these rules.

- **A whale follows**: more followed cues than expected with p of .05 or less, an interval over recorder-days that excludes zero, with and without the day with most cues, and a larger excess than at 63 to 90 s.
- **Failed**: p over .05, and the test finds the planted follower after 10% of cues in at least 80 of 100 trials. That excludes a follower after one speed-up in ten.
- **Not enough data**: fewer than 150 cues, or the test finds the planted follower after 10% in fewer than 80 trials.
- Fewer followed cues than expected with p of .05 or less is a lead and not a result. Two whales that click fast at once hide some of each other's clicks, because the detector keeps one click in 8 ms.

Planned runs that do not vote: a window of 3 to 13 s as in T-1152, pairs at least 25 degrees apart, and the test without the days that T-1152 and T-1060 read.

## Development season, exploratory

[Pairs](development-pairs.csv), [output](development-score.txt).

- 317 recordings, 2,539 trains, 568 speed-ups. 150 recordings have a pair that qualifies: 555 pairs on 24 days with 506 speed-ups.
- 449 cues, 18 followed, 23.7 expected: -1.3 points, p = .19. Interval -2.9 to +0.1.
- Without December 18, 2018, the day with 20% of the cues: 10 followed, 16.8 expected, p = .063.
- 63 to 90 s: 17 followed, 19.1 expected, p = .59.
- The test finds a planted follower after 5% of cues in 86 of 100 trials, after 10% in 100.

## Weak points known now

- A speed-up is not shown to be a hunt for prey. After a speed-up a long pause comes less often than at a steady moment: 32% against 45% within 10 s.
- Trains are pieces. One whale can make several trains in a recording, and a pair of trains is not a pair of known animals.
- The direction of a whale does not say who hears whom. The count treats both whales alike, so it cannot say which whale reacts.
- Shifted times keep the rhythm of each whale and lose anything the two share over minutes. The later window is the check for that.
