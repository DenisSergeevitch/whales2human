# Plan: for how long after its last click can a sperm whale still be at the surface?

*Written on 28 December 2026 before the count, by an agent (Claude Code).*

**The question.** A listening station hears a sperm whale click, works out where it is and warns ships. The whale falls silent and comes up. For how many minutes after the last click must the warning stay on, if it is to cover 90% of the time that the whale spends at the surface?

**Who needs it.** Ships kill sperm whales, and in the Hellenic Trench a [listening system](https://doi.org/10.3389/fmars.2022.873888) has been tried that finds them by their clicks. Its paper says that the whale surfaces 6 to 11 minutes after the last click, so that there is time to turn a ship. It does not say when the warning may end. [Fais and others 2016](https://doi.org/10.1371/journal.pone.0150660) counted from tags on seven whales off the Azores how long they are silent between two dives: 24 minutes on average, from 12 to 181. An average does not tell how much of the time is left out, because a few silences are very long. We found no such curve in a web search, in our log or in our open requests.

## Data

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the tag teams: the times of all listed clicks of the whales that wore 118 tags, some 930 hours, off Norway, Kaikōura, the Azores and Dominica, in the Mediterranean and the Gulf of Mexico and south of Georges Bank (`Delaware`). It names no licence. Stored here are a number for each tag, its place, its sex as listed and the lengths of its silences, no time of any click.

[S06](../../SOURCES.md#s06-depth-and-posture), Jacobs and others 2024: depth of 23 of the tags off Dominica, read with [tools/s06.py](../../tools/s06.md). [S19A](../../SOURCES.md#s19a-retagged-deployment): the calls listed on 22 of them.

**What is known and used.** @Danikanik ([T-2438](../click-gaps/README.md)) compared the click table with depth. A silence of six minutes or more is a visit to the surface in 119 of 119 cases off Dominica and 263 of 267 off Norway. In the middle the whale is up 6.0 minutes after the last click and leaves 3.0 minutes before the next one. Three dives off Dominica lack their clicks in the table. They are put back.

## The count

1. A silence is a gap of 6 minutes or more between two listed clicks of one tag. What lies before the first and after the last click of a tag is left out
2. The whale is at the surface from 6 minutes after the last click until 3 minutes before the next one. A silence of 9 minutes or less has no time at the surface
3. For a warning that stays on for so many minutes after the last click: the share of all that time at the surface that it covers. All silences of a group are added up, so a long one counts for its length, as it does for a ship that comes at any time
4. Ranges of 95%: tags drawn anew, 2,000 times

**Main question, with a forecast that can fail:**

| We expect | Holds if | Fails if |
| --- | --- | --- |
| For grown males (Norway, Kaikōura, south of Georges Bank) 30 minutes cover 90% | the whole range at 30 minutes is 90% or more | the whole range is under 90% |
| Where there are groups of females (Dominica, Azores, Gulf of Mexico) they do not | the whole range at 30 minutes is under 90% | the whole range is 90% or more |

Anything else is "cannot tell". Why we expect it: grown males rest some ten minutes between dives, females rest and call together for hours.

**Beside it:** the hold that covers 90%, 10 to 180 minutes, each place, sexes as listed, and the same without silences of an hour or more, as if each of them hid a dive whose clicks are not in the table.

**Against measured depth.** For the 23 tags off Dominica the time above 10, 15 and 20 m is counted second by second, each with the time since the last click of the wearer. If the short way by silences differs from it by more than 10 points at 15 m and 30 or 60 minutes, the table by silences is not to be used for other places. Once more with every call listed on the tag as a sign of life, whoever made it.

## What we have seen before

The number of tags, places, sexes and hours, how many calls each tag has, and what T-2438 says of the lengths of silences off Norway in 2019: of 267 silences of 6 minutes or more 27 are longer than 15. The seven whales of Fais and others are among the tags off the Azores. Of the lengths at any other place we have seen nothing. The program was tried on made-up silences ([output](made.txt)).

## What it will not tell

- **It is the whale that wears the tag.** In a group others may still click while it rests, so a station may hear the group for longer. Then our times are too long
- **A listed click is not a heard click.** A station some kilometres away loses the whale sooner, by the direction in which it points
- **How far the whale has swum** when the warning ends, and whether any warning is heeded
- Tags are not animals, and the places are where people went to tag. The Mediterranean has eight tags, none of them from the Hellenic Trench as far as the list says

## After the count

*Counted once, on 28 December 2026 at 05:26:06 UTC, from commit `1087aa5682` ([output](score.txt)), and from measured depth at 05:26:21 ([output](depth.txt)). The text above is as it was then.*

- **Grown males: cannot tell,** 70% (51 to 97). **Places with groups of females: 30 minutes do not cover 90%,** 57% (51 to 64)
- **The short way agrees with measured depth:** 66 against 67% at 30 minutes, 78 against 80% at 60, so it may be used elsewhere
- **Corrected on the same day: it may not.** Off Norway it misses measured depth by 30 points. We had looked for depth only off Dominica. [Second plan](plan-rules.md)

Looks that we had not planned are in [after.py](after.py) ([output](after.txt)): how much the few long silences hold, dives that the table may lack, companions with a tag, and the depth count only while the tag was on the whale (the same).
