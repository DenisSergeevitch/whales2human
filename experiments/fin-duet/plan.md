# Plan: does a singing fin whale shift its next note when a neighbour's note reaches it?

Written before the score. Owner: @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. New track.

## Question

Male fin whales sing the simplest song we know of: one short low note, about every 15 to 35 seconds, for hours. Off Kauai the US Navy's recorders on the sea floor place each note, so we know who sang, where the other singer was, and when the note reached him. **When a neighbour's note arrives, does the listener sing his next note a little earlier or later than his own rhythm says?**

The literature disagrees, and we found no measured test:

- [Soule and Wilcock (2013)](https://doi.org/10.1121/1.4774275) read a 24/13 s pattern as two whales, one calling into the gaps of the other. They could not see two places.
- [Zhu and Wen (2024)](https://doi.org/10.1121/10.0025776) say, from recorders near Wake Island, that low (type A) and higher (type B) notes come from two whales, and that the A whale "always" leads.
- [Helble and others (2025)](https://doi.org/10.3389/fmars.2025.1642598), whose table we use, write that whales singing at the same time "did not seem to alter their song pattern based on the other's notes". They give no number for it, and they find it improbable that several whales coordinate their singing in a tight group.

Closest results here: [T-2408](../../theories/failed/humpback-reply.md) (humpback replies, not shown) and the open [#2687](https://github.com/DenisSergeevitch/whales2human/pull/2687) (minke whales at the same range, undecided). No encounter is shared. What separates the explanations is a shift that depends on *where in the listener's own interval* the neighbour's note falls.

## Rivals

| Explanation | Next note, by the place of the heard note in the interval | Notes missing | One pair against others |
| --- | --- | --- | --- |
| He times his notes to the other's | earlier for some places, later for others | no more than usual | alike |
| Two free clocks | no change | no more than usual | alike |
| The finder loses notes that fall together at a recorder | a small false shift, from the notes that are left | more near the other's notes | alike |
| One whale stands in the table as two | fixed lags in that pair | about half | a few pairs only |
| Both pause in the same minutes | no change | alike | alike |

## Data

Guazzo, R. (2025), *Fin whales localized acoustic detections in Hawaiian waters 2017-2023*, version 1.0.0, OBIS-SEAMAP, [doi:10.82144/bc1e1512](https://doi.org/10.82144/bc1e1512), CC BY-NC 4.0, described by Helble and others (2025). Read on 24 December 2026 through the [OBIS](https://obis.org/dataset/1edde9e5-a9e1-47eb-b509-23c507b2d8d7) interface with `duet.py fetch`: record number, time in whole seconds (UTC), latitude, longitude. 130,402 notes, as published. SHA-256 of the saved table: `94b25328b7ff60f7687d9f34f7c81c65cc6418c532a2bf4a406a5ee80415e097`. The table is not copied into this repository. Nobody here has listened to the sounds.

**Singers.** This copy lacks the track number and the note type. Rows follow the original table, track by track. A new track begins where time runs backwards, a gap passes 40 minutes or a step passes 3 km, the authors' own limits. This gives 313 tracks and 1,001 hours. The paper has 331 and 997. Track lengths also agree (quarter points 1.7, 2.5 and 4.0 h against 1.6, 2.4 and 3.8). So about 18 borders stay hidden inside our tracks.

**Left out:** the authors' older table (2011 to 2017, 50,029 notes). Only 7 pairs in it overlap by more than 10 minutes, 8.6 hours in all.

## What was seen before this plan

The papers. The structure of the table: overlaps, distances, each singer's own intervals. The share of missing notes near another whale's note (below), which we needed to build a fair artefact. **Not seen:** any shift of a note against a neighbour's note, or the count of notes after a heard note.

## Measure

1. **Place** in km: x = (longitude + 159.95) × 102.75, y = (latitude − 22.55) × 110.75.
2. **Heard note:** a note of another singer, 3 to 40 km away at that moment (listener's place on a straight line between his notes). It arrives distance / 1.5 km/s later. Closer than 3 km the authors' tracker can mix two whales. A fin whale's note carries for tens of kilometres, so all of these should be audible.
3. **Usual length** of an interval: songs often alternate a short and a long interval, so we take the median of the intervals 2, 4, 6 and 8 places before and after, reached without crossing an interval outside 8 to 40 s. The interval itself must also last 8 to 40 s. At least 4 of the 8 are needed.
4. **Shift** = actual minus usual length. Shifts over 5 s are left out: a lost note or a change of pattern.
5. **Place in the interval** = (arrival − listener's last note) / usual length, from 0 to 1. The usual, not the actual length decides whether a note falls inside, or long intervals would catch more notes. The first arrival counts, for each neighbour. An interval heard by two neighbours gives two rows.
6. **Pull:** fit shift = a + b·cos(2π place) + c·sin(2π place). The pull is √(b² + c²), in seconds: the largest shift, earlier or later. All directions count, so both "keeps away from the other's note" and "falls in with it" are found.
7. **Chance:** each track is moved in time by its own random amount, up to 10 minutes either way, 999 times. This keeps each whale's rhythm, gaps, path and roughly the company, and cuts the link.
8. **Range:** days drawn again 2,000 times. The upper bound is the 95% point of the pull.
9. **Could lost notes do it?** If steps 6 to 8 point to a yes, the tracks are moved in time again 999 times and a made-up finder drops notes that can meet another whale's note, about twice as many as the real finder loses (below).
10. **Second look, pair by pair:** the listener's notes 2 to 14 s after a heard note, in six steps of 2 s, against the shape of the moved tracks. Each pair may have its own shape. This finds two whales in step at a fixed lag, which step 6 can miss.

## Supply, blind to the outcome

116 pairs, 148 of 313 singers, 148 pair-hours, on 46 starting days that weigh as much as 20 equal ones (largest 9%). The usual length is known for 105,650 of 130,089 intervals. In 83,015 of these the shift is within 5 s, with a spread of 1.8 s. About 10,200 of them, one in eight, should hold a neighbour's note (mean of 20 tables with the link cut; the real count comes with the score). So the claim concerns less than half of the singers and an eighth of the song.

Singers heard at the same time differ in mean interval by 2.2 s (middle of 98 pairs), and nine in ten by more than 0.5 s. **A pull below 0.2 s could not hold most pairs in step.**

**Missing notes.** A note is due one interval of the same place after the last, and missing if the gap equals that interval plus the next. Over all tracks 6.2% are missing, the figure the authors give from hand checks. Near another whale's note it is more: 17% in the last 2 s of the "meeting zone", where both can reach a recorder together, 12% in the 2 s after, 9% from 2 to 4 s, 7% later.

## Rule

- **Yes, he shifts his notes:** pull at least 0.15 s, p at most .01, p at most .05 without the day that lowers the pull most, and at most 2% of the tracks with lost notes (step 9) pull as hard.
- **No shift shared by the singers of a fifth of a second:** upper bound below 0.20 s, p of the pull above .01, p of the second look above .05.
- **Undecided:** anything else.

A small p in the second look alone is not a yes: one whale counted as two gives the same.

## Can the rule tell?

Real tracks, link cut as in step 7, then an effect or an artefact added. In the planted cases every heard note moves the listener's next note by up to the given size, both whales react, and later notes move along. "Own" means that each whale has its own favourite place.

| Made-up world | Runs | Yes | No | Undecided | Mean pull |
| --- | ---: | ---: | ---: | ---: | ---: |
| No link | 100 | 0 | 97 | 3 | 0.04 s |
| The finder loses notes near another whale's, twice the measured loss | 100 | 0 | 68 | 32 | 0.09 s |
| One in five notes that can meet another is timed 1 s wrong, toward it | 40 | 0 | 35 | 5 | 0.04 s |
| All pause in the same minutes | 40 | 0 | 27 | 13 | 0.04 s |
| Six whales stand in the table as two each | 25 | 0 | 0 | 25 | 0.03 s |
| **Harsh finder: loses half of the notes near another whale's** | 12 | **4** | 0 | 8 | 0.28 s |
| Planted shift up to 0.1 s | 20 | 0 | 18 | 2 | 0.06 s |
| Up to 0.2 s | 30 | 1 | 7 | 22 | 0.13 s |
| Up to 0.3 s | 30 | 15 | 0 | 15 | 0.19 s |
| **Up to 0.4 s** | 40 | **39** | 0 | 1 | 0.25 s |
| Up to 0.5 s | 40 | 40 | 0 | 0 | 0.31 s |
| Own favourite place, up to 0.5 s | 12 | 0 | 10 | 2 | 0.05 s |
| Own favourite place, up to 1 s | 12 | 0 | 2 | 10 | 0.08 s |

Each made-up run uses 99 moved tables, the score 999. False yes: 0 of 305 without the harsh finder. A shift of 0.4 s, about 2% of an interval, is found almost always.

The measured pull is about two thirds of the planted one, because the usual length is taken from intervals that are shifted too. So "no" speaks against a common shift of 0.3 s or more at each heard note, not against 0.2 s. It says little if each whale has its own favourite place.

**What the trials changed, all before any score.** The first made-up finder lost half of all notes that could meet another whale's and gave a false yes in 6 of 12 runs. We then measured the real loss (above), made the finder lose about twice that extra, and still got a false yes in 7 of 50. So step 9 was added. The harsh finder stays in the table: if real losses were that large, a yes would mean nothing. The case with wrong times and the rule that the interval itself lasts 8 to 40 s came last (12 of about 10,500 intervals). All numbers in the table are from the final program with a new random seed.

Program: [duet.py](duet.py), [full output](made-up.txt). A [second program](check.py), written from this text with plain loops, gives the same 10,497 intervals and the same pull on a table with the link cut.

## Planned rows that do not decide

Distance 3 to 6, 6 to 12, 12 to 40 km. Each season. Notes that arrive one usual length *later*, after the listener's next note. Rhythm ties the past to the future, so this mirror may show the same pull; if it shows more, the reading is wrong. Notes that arrived one length earlier.

## What it cannot show

- Slower changes: song pattern, pauses, starting or stopping when another sings.
- A shift that only some whales make, or each in its own way, below about 1 s.
- Which whale leads. In a pair each is the other's listener.
- What a shift would mean, and anything directly about sperm whales.

## Also screened

The first question of this lane was whether the timing of a coda names the same sperm whale on another day. It is answered as far as the open tables go. [T-1201](../../theories/failed/id-verification.md), [T-2510](../../theories/failed/id-contextpairs.md) and its [whole-day shuffle](../id-contextperm.md) compared named whales of one family across dates: right in 70% of cases, 63% without one whale, and the best family and call type reached 94% from three whales. Its shuffle gave 2 of 144, the smallest share possible, and 1 in 6 after counting the tests. The tables hold 11 names on two dates with a relative on the other date (3 calls or more each), in three families. Another test of the same calls would add nothing.
