# Plan: when a male makes slow clicks, does another male start soon after him?

Written on 24 December 2026, before any time between two callers was computed. Owner @NikitaZhidkov, with Claude Code (Opus 5.6). **Exploratory: every recording was used before, by others.** The question about timing is new.

## Which finding, and why this one

The README says of male sperm whales at the entrance to the Gulf of Maine: "Nor did others answer in kind" ([T-2038](../../discoveries/slow-click-listeners.md)). Slow clicks are loud clicks, one every 5 to 8 seconds, thought to be a signal to other whales.

We read the whole finding table on 24 December. This row is the only large test of a *listener*, it stands on 206 days, and it has had one outside challenge ([#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105), open), which is about its other half: whether hunting whales go on. Nobody has tested the half about answers. The other rows left are the slowdown (W01), the fast opening (W02) and the fourth click (W04), with dozens of challenges each and no unused dates, the hunt after a slow click (too few tagged males), and rows about sensors.

**What the published test compared.** Another direction makes slow clicks in 13.2% of the recordings with a caller, and in 14.3% of the recordings 15 to 45 minutes before or after. That comparison has a hole. Males may answer each other and go on for half an hour. Then the recordings nearby belong to the same exchange, both shares rise together, and the difference stays zero.

**What it cannot hide is the timing.** If the second male answers the first, he begins soon after him. If the two only share a place and an hour, he may begin at any moment.

| | Second male begins at most 60 s from the first |
| --- | --- |
| Nobody answers | as often as two callers of different days put on one clock |
| A third of the second callers answer within a minute | clearly more often |

A third is the size the published rule was made to exclude: "half as often again" means that one listed second caller in three is an answer.

## Data

The tables of T-2038 in [slow-listeners](../slow-listeners/), made from the AEON recordings of the Northeast Channel ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)). No new sound for the score. SHA-256, first 16 digits:

| | bouts | recordings |
| --- | --- | --- |
| 2022 | `878f60ef1afe452a` | `22ec33ad9579764d` |
| 2023 | `173ab1419467840f` | `fdcc87b1291b2166` |
| 2024 | `65db8ffbea482673` | `62cef8f0a606af10` |

## Every rule

1. **Bout:** a row of the bouts table, as published: five slow clicks or more from one direction, usual gap 4.3 to 8 s, steady within 12%.
2. **Caller:** a direction. In order of beginning, a bout within 15 degrees of an earlier caller belongs to that caller. A caller begins with its first bout.
3. **Case:** a recording with two callers or more, in which all of them begin at least 10 s after the recording does. Earlier than that we cannot know the beginning.
4. **Hit:** some two callers of the recording begin at most 60 s apart, whoever is first. Pairs that begin and end within 8 s of each other with gaps within 2% are taken for one sound heard from two directions and are no hit.
5. **Chance:** the same number of callers is drawn from recordings of the same length (over or under 400 s) on other days, 4,000 times. This keeps how beginnings lie in a recording. The chances of the single recordings are then added up exactly.
6. **They begin together** if as many hits come by chance in at most 5% of studies. **Not answered** if as few hits would come in at most 5% of studies in which a third of the second callers answered within the minute. Both must also hold without the calendar week that helps most. Weeks run from Monday 3 January 2022. Otherwise **undecided**. If both hold: they begin together, but less than a third.
7. **Lost pairs.** Rule 6, second part, counts close pairs as listed only 75 times in 100 (see below).

**Beginning together would not mean answering.** One hour of good hearing, or one event for both, does it too. The page would then say that the published half is open again, and no more.

## Counts, before the score ([output](supply.txt))

Our own code gives the published shares: 13.2 against 14.3% (737 bouts), and 15.1 against 15.0% in 2023 (332 bouts).

| | |
| --- | ---: |
| Recordings with a bout | 890 |
| with two callers or more | 63, on 51 days |
| **cases (rule 3)** | **56, on 47 days in 33 weeks** |
| 2022, 2023, 2024 to 2025 | 21, 18, 17 |
| with three callers | 4 |
| callers to draw from | 882 |

So the sentence about answers rests on 63 recordings, not on 1,047 cases.

## Does the recorder hear two callers at once?

A loud slow click may hide the other whale's. That would remove exactly the close pairs we look for. We cut the slow clicks of one real caller out of the sound and added them to a recording with another real caller ([program](overlap.py), [table](overlap.csv), 36 pairs, only recordings with one caller).

| Second caller added | Both listed |
| --- | ---: |
| so that the rows overlap or nearly do, 3 to 55 s after the first | 41% of 172 |
| so that they do not overlap | 45% of 62 |

By pair the ratio is 0.86 (95% 0.68 to 1.04). We use 0.75. A row moved to another recording is lost in half of the cases even without overlap, mostly the added one. Slow clicks lie close to the limit of the detector, so many callers are missing from the table, alone or not.

## Made-up whales ([output](worlds.txt))

1,000 studies each, with our 56 recordings and weeks, real lengths of bouts, beginnings before the recording cut off, and the whole of rule 6.

| | Begin together | Not answered | Undecided |
| --- | ---: | ---: | ---: |
| nobody answers | **2.1%** | 71% | 27% |
| a third answer within a minute | **93%** | 0.0% | 7% |
| the same, 14% of close pairs lost | 80% | 1.0% | 19% |
| the same, 25% of close pairs lost | 65% | 3.2% | 32% |
| a quarter answer | 69% | 3.0% | 28% |
| a sixth answers | 39% | 11% | 50% |
| fault: a fifth are one whale heard from two directions | 0.1% | 93% | 7% |
| fault: a fifth are one whale that moved, a third of the rest answer | 66% | 2.0% | 32% |
| fault: in a fifth both can be heard in one half of the recording only | **10%** | 40% | 50% |
| fault: the same in half of the recordings | **46%** | 7% | 47% |

The false yes and the false no stay below 5%, except for the last fault. That is why a yes would not be read as an answer.

## Also reported, without a vote

30 s and 120 s; begins at most 60 s after the other has *stopped* (taking turns); ends at most 60 s apart (the mirror in time: an answer has no reason to tie the ends more than the beginnings); callers more than 40 degrees apart (one whale can hardly move so far between two bouts); steadier bouts (6 clicks, 8%); the published test years; 2023; chance from two-caller recordings only; the largest share of answers that fits.

## Seen before

The published page and outputs. One of them says that 11 of 35 pairs of steady bouts in the test years overlap in time. Beginnings of all bouts taken together, for the power. No time between two callers of one recording.

Work of ours that is close: whether joint coda starts of tagged whales can come from answering alone (T-2357). Other call, other data.

## What it cannot show

- An answer that comes later than a minute or two, from a whale the recorder does not hear, or in another form.
- Up to a third of the bouts may be chance rows (T-2038). If a third of the callers are not real, only four pairs in nine are real pairs, and a real share of answers is about twice what the table shows. The limit we report is for listed callers, as the published rule was.
- Who the callers are, how far apart, and whether one heard the other.
