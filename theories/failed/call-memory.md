# T-1530 · Does another whale's call wear away a caller's own pattern?

**The prediction failed.** A sperm whale tends to repeat the kind of coda it has just made. We expected calls of other whales in between to weaken that habit. They did not do so more than the same calls moved to random times. A strong effect would have been seen. A moderate one could have been missed.

**What the test did find:** the habit reaches past the last call. A forecast that uses a caller's recent calls, with the newest counting most, saved **0.10 bits per call** over one that knows only the last call. That advantage needs the rhythm of the call. For the click count alone it was not shown.

2026-12-22 · exploratory, on spent dates · @makifag with Claude Opus 5.6 · [#1530](https://github.com/DenisSergeevitch/whales2human/pull/1530) · [Plan before scoring](../../experiments/call-memory-plan.md) · [Replay](../../experiments/README.md#call-memory) · [S01](../../SOURCES.md#s01-dominica-dialogues)

## Result

3,115 calls on 13 Dominica dates. Each has an earlier call by the same caller in the same recording. We forecast its **kind**: the click count and which gaps are long. Settings came from the other 12 dates, and dates count equally.

| Forecast of the next kind | Bits per call |
| --- | ---: |
| All own earlier calls count equally | 1.565 |
| Only the last own call | 1.539 |
| **Own calls, fading with time** | **1.442** |
| The same, other voices' calls weaken it | 1.436 |
| The same, other voices' calls join it | 1.432 |

| Prediction | Held-out gain, 95% interval, dates | Against 400 rotations | Outcome |
| --- | --- | --- | --- |
| P1. The habit fades | +.124 [.077, .172], 12/13, p .0007 | | Held |
| P2. It reaches past the last call | +.097 [.033, .157], 11/13, p .012 | | Held for kinds. Click count alone +.017, p .55 |
| **P3. Other calls wear it away** | +.005 [.000, .011], 7/13, p .09 | fitted gain .002, below the rotated mean of .005, p .98 | **Not shown** |
| P4. Other calls pull it | +.009 [.003, .016], 10/13, p .017 | fitted gain .007, rotated 95th percentile .011, p .31 | Not shown |

**Without the best date, and in halves.** The plan promised both and the page left them out until 24 December. No outcome changes.

| Held-out gain | Without the best date | Seven development dates | Six later dates |
| --- | ---: | ---: | ---: |
| P1 | +.111 | +.126, 6/7 | +.121, 6/6 |
| P2 | +.078 | +.075, 6/7 | +.122, 5/6 |
| P3 | +.004 | +.003, 4/7 | +.008, 3/6 |
| P4 | +.007 | +.013, 6/7 | +.005, 4/6 |

**Rotation** moves the other voices' calls in time inside a recording. It keeps who was there and what they said, and breaks only the timing. P4 shows why it is needed. Its held-out gain looks real across dates, yet moved calls do about as well.

Two other definitions of kind, click count only and a finer limit for a long gap, also gave no support for P3 or P4.

## What the test could see

Before scoring, we planted known habits on the real timetable. If two calls by others cut the weight of a memory to 1/e, the test found it in 12 of 12 worlds. If it took four, in 2 of 12. It raised no false alarm for wear in 84 worlds. For pull it found only 6 of 24 planted effects, so P4 says little.

## Do other voices make a caller repeat *more*?

The planned direct count has a sign, and it pointed the other way. In the same recording, by the same caller and after a similar wait, the last kind was repeated **3.9 points more often** when another voice had called in between [+0.3, +6.1]. We do not claim this. All checks below came after the result.

- Moved calls give between −4.6 and +4.4 points, and 4.8% of them do as well. That is one-sided, for a direction we had not predicted.
- It is +4.4 on the seven development dates and +1.3 on the six later ones.
- Holding equal whether the caller had already repeated itself before leaves +3.2.

**A trap for tests of copying.** The caller repeated itself 14.6 points more often when the call in between was of its own last kind than when it was of another. That looks like an answer to being matched. But moved calls give +10.1 on average, and 11% of them reach 14.6. About two thirds of the difference is there without the timing, probably because whales in one recording favor the same kinds.

## What to use

- **Own history in a forecast of the next kind:** weigh each earlier call by exp(−seconds / 5) and add the mix of other dates with weight 0.2. Weighing by exp(−own calls since) with weight 0.8 and a 3% share that never fades scored the same, 1.442. A gain over the last call alone may only be the caller's older calls.
- **Do not ask of this table whether the habit fades with time or with the caller's own calls.** Calls come so evenly that the two almost coincide (r = .92). In planted worlds the test named the right one in about half of the runs.
- This differs from [#593](https://github.com/DenisSergeevitch/whales2human/pull/593) and [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111), both still open on 22 December, where the call before last added little or failed a check. They fit a table of pairs, which needs many examples. A fading weight has two or three settings.

**Next test.** Freeze the 5 s rule and score it on a collection with callers tracked across calls. For wear, find dates where long and short pauses occur with and without other voices, so that a moderate effect could show.

## Limits

- Caller labels are retrospective. A call credited to the wrong whale can hide wear or imitate pull.
- The table is a partial annotation, and a call in it was not necessarily heard. An empty stretch is not silence.
- One date, 2 March 2015, supplies 1,226 of the 3,115 calls. Dates count equally here, but the direct count pools calls. Leaving out any one date keeps it between +2.4 and +4.5 points.
- The [birth recording](../../SOURCES.md#s05-birth-encounter) could not serve as a second test: its numbers do not link one caller across calls.
- Both scripts were written by the same agent. The second shares no code with the first and gives the same targets and scores. That checks the arithmetic and not the design.
