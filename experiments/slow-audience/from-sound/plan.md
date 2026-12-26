# Plan: slow clicks and the whales around them, counted again from the sound

Written 2026-12-25 01:56 UTC, before any recording of AEON's Northeast Channel was opened for this question. For T-2122 of @abarsegov ([page](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/slow-click-audience.md)). Type: **reproduction** of the counts from the original recordings. Same recordings, no new whales.

Counts only: which recordings hold a row of slow clicks, and how many whales hunt more than 90 degrees from it. Nothing about listeners, answers, steering, pace or single callers (that is open draft #2803 of @1nkfox and work of others).

## Question

1. Are the listed slow clicks in the sound, and are the comparison recordings free of them?
2. Is the number of other whales right, and are errors the same with few and with many whales? The page says that slow clicks are not lost in a crowd. That was tested on picked clicks, "not on the sound".
3. How much does counting error pull the odds towards 1? The page finds x1.02 (0.87 to 1.21) and calls it "no audience effect" because the upper end is below 1.25. A noisy count of whales makes that easier to reach.

## What I have seen

The page, its two plans, the plan of the first page, their outputs, and the tables `*-recordings.csv`, `*-bouts.csv`, `*-around.csv`. My own program (`sets.py`, written from the text) gives 421 sets and x1.02 (0.88 to 1.23) on these tables, as published. No program of the author was opened, and not `array.json`.

## Recordings

70 of the 421 sets of the test (2023 and 2024 to 2025), drawn at random, seed 20261227: 205 recordings, 70 with slow clicks in the table and 135 without. One set is left out because it holds a recording I use for development elsewhere. In the drawn sets the table itself gives x1.39 (1.06 to 1.96), by the luck of the draw, so the sample cannot repeat x1.02. It compares **my counts with theirs on the same recordings**.

**How many are needed:** if 1 in 10 listed rows were not there, 70 would show about 7. If the table missed slow clicks in 1 of 10 comparison recordings, 135 would show about 13. A difference of 10 points between few and many whales is at the limit of what the sample can see (standard error about 7 points), one of 20 points is clear.

Development: 12 recordings of 2022 (8 with slow clicks, 4 without and with two whales or more), seed 20261228. Constants may change only there. They are frozen, with the time, before the first recording of the sample is opened.

## Method

- **Array and vertical:** as in my Gulf rebuild, from the delays alone.
- **Slow click:** a click found in the band 0.7 to 4 kHz, whose energy between 0.7 and 8 kHz lies mostly (more than 60%) below 4 kHz.
- **Row:** the words of the plan: five or more from one direction, middle gap 4.3 to 8 s, steady within 12%, no other click from there within 2.5 s. The text does not say how "steady" is measured, how far a direction may wander, whether a click may be missing, what "mostly" is or how loud a click must be. My choices are written here before the freeze: each gap differs from the middle gap by less than 25% and their robust scatter is below 12%; 8 degrees; one click in a row may be missing; loudness set on 2022.
- **Whale that hunts:** a track of usual clicks from my Gulf rebuild (`beams.py`). The text says only "a whale with usual clicks".
- **Chance rows:** the same search with the slow clicks of each direction moved by up to 2 s, five times.
- **Planted rows:** real rows of slow clicks, cut from the sound of the 2022 recordings on four channels, added to the sound of the comparison recordings at the loudness of the listed rows. This says how many my program misses, by number of whales.

## What counts as agreement

| Quantity | Agreement |
| --- | --- |
| Listed rows found: same direction within 8 degrees, overlapping in time | 85% or more |
| Comparison recordings where I find a row that the table lacks | at most 10%, after taking off chance rows |
| Misses and extra rows with 0 or 1 and with 3 or more other whales | differ by less than 15 points |
| Other whales, mine against the table | middle difference 0, correlation 0.7 or more |
| Odds on the drawn sets, mine against the table | the interval of the difference includes 0 |
| True x1.25 seen through the counting error (simulated on all 421 sets) | called "no audience effect" in at most 10% of trials (the page: 2%) |

**Reproduced:** all rows are met. **In part:** the first two are and another is not. **The table cannot be reproduced:** fewer than 60% of the listed rows are found, or a quarter of the comparison recordings hold rows that the table lacks.

An extra row or a miss is looked at one by one, in the sound, before I call it an error of the table: it may be an error of mine or a rule that the text leaves open.
