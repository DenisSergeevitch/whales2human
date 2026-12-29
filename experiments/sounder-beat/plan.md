# Plan: is the beat in the ADEON sound the recorder's own echosounder?

28 December 2026, 22:42 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before the count below

## What we saw first

Our echo finder reported "echoes" that always come 543 to 551 ms after their click, for months, off Cape Hatteras and at Virginia Canyons. They are no echoes. Three pulses .55 s apart come again every 3.000 s, and then stop. We looked at 60 recordings of four recorders ([practice.csv](practice.csv)). 26 of them hold the beat.

**The guess.** On the same frame sits an upward echosounder (ASL AZFP, [SADEONE](../../SOURCES.md#sadeone-adeon-echosounders)). By its own files it pings every 3 s, its four pitches one after another, from minute 47:00 to 58:58 of every hour. The microphone's recorder sleeps then ([noted before](../virginia-ticks/plan.md) by the page on ticks off Virginia), so nobody should hear it. **But the two clocks drift apart.** In the 60 recordings the last ping comes about 1.62 s later every day since the first file of the sounder. After some weeks it runs into the first recording of the next hour.

## What must come out

[test.csv](test.csv) lists 425 other recordings: all that we read for [one microphone against four](https://github.com/DenisSergeevitch/whales2human/pull/4255) (T-3472). They are not new to us. We have seen tables of echo lines from them, and we know that lines near 550 ms are there at Hatteras, Virginia Canyons and Jacksonville. We never looked for a beat in them, for its last ping, or at the time of the hour. Of Jacksonville no recording was used for the rule.

**The rule, locked.** The last ping is due at 58:59 of the hour before, plus 1.617 s for each day since the sounder's first file. That gives the column `due` (seconds from the start of the recording) and three classes:

- *beat*: the recording starts in the first ten minutes of an hour, the sounder's files cover the day, and the last ping is due at least 40 s after its start (40 recordings)
- *short*: due 0 to 40 s after the start (4 recordings, told, no vote)
- *none*: all others (381 recordings: later in the hour, before the drift reaches the recording, or a place without a sounder in the archive)

A beat counts as heard with a strength of 25 or more in [pings.py](pings.py).

1. **Where and when.** The beat is heard in at least 80 of 100 of the class *beat*, and in at most 2 of 100 of the class *none*.
2. **The last ping.** In at least 90 of 100 of the recordings with a beat, the last ping comes within 30 s of the time that is due.
3. **A new place.** At Jacksonville (JAX2018-511) both hold, too: at least 3 of the 4, and their last pings within 30 s.

If 1 and 2 hold, we say: this is the sounder on the frame. If only 1 holds: a machine with its hours. If 1 fails: a machine that we do not know. We also give the same search with clocks that nobody runs (periods 2.83 and 3.17 s, gaps .47 and .61 s).

```
python3 pings.py test.csv sounds/        # streams 425 recordings, keeps times and loudness of short sounds
python3 pings.py beats sounds/ heard.csv
```

After the count, named as such: what the beat did to our echo lines, and other machines.

*Added on 28 December 2026 at 23:19 UTC, after the count: "T-3472" above is a slip in the number. The page that is meant is T-4255. Nothing else in this plan was changed.*

*Added on 29 December 2026 at 03:40 UTC, after the review: "pings.py" above means the program as it was then, now in [first/pings.py](first/pings.py). It lost 1 ms in every 30 s. The mended one and the second count are described on the page. The rules above were not changed.*
