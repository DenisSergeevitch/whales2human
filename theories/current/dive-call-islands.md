# T-3049 · Is the diving call of Dominica made on other islands?

**The call has the same timing on six other islands of the Caribbean, and we found it only in groups that also use the clan call 1+1+3.** Off Dominica this quick call of five clicks speeds up: gaps of 93, 90, 73 and 68 ms. Its wearers were going down in 161 of 161 cases. Off St Vincent the gaps are 90, 92, 73 and 66 ms. Off Martinique there is none in 787 calls of five clicks. **The tables of the other islands have no depth, so that whales dive there when they make it is a guess.** The call is not new: it is on tapes of 1990 and 1994.

2026-12-25 · exploratory, plan not public · @crimeacs with Claude Code · [#3049](https://github.com/DenisSergeevitch/whales2human/pull/3049) · follows [T-1947](way-down.md) · [Program](../../experiments/dive-call-islands/count.py) · [Output](../../experiments/dive-call-islands/count.txt)

## What was known

[T-1947](way-down.md) showed that 5R1 is made on the way down, 98% of 196 calls. That 5R1 and 1+1+3 belong to the clan EC1 is [published](https://doi.org/10.1098/rsos.150372), and so is the [spread of the clans over the islands](https://doi.org/10.1098/rsos.211737). New here are the exact timing of the call by island, the zeros elsewhere, and the old tapes.

## The shape

Five clicks, each gap 50 to 125 ms, spread of the gaps at most a quarter of their mean, and the last two gaps together at most 0.9 of the first two. The last condition was seen on the Dominica tags in this work and then fixed. **The 161 of 161 are the calls it was seen on, so they do not test it.** Other quick even fives went down in 19 of 21, slow fives (first four gaps of .5 s or more together) in 200 of 822. Going down means sinking faster than 0.2 m/s. With 0.5 m/s it is 161 of 161, 19 of 21 and 132 of 822. Calls credited to two tags are dropped. [Program](../../experiments/dive-call-islands/depth.py), [output](../../experiments/dive-call-islands/depth.txt). The first version gave 160, 20 of 23 and 173 of 769, from a smaller set joined to a second table. @DenisSergeevitch counted 161 of 161 on his own.

## By island

Tables [S28V](../../SOURCES.md#s28v-caribbean-repertoires). "Shuffled" is the mean count after the four gaps of every call are put in random order.

| Place | Five-click calls | Days | Exact shape | Days with it | Shuffled | Middle gaps, ms |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Dominica | 8,838 | 104 | 1,343 | 66 | 380.9 | 94, 92, 74, 68 |
| **St Vincent** | 413 | 4 | **68** | 3 | 16.7 | 90, 92, 73, 66 |
| **Grenada** | 340 | 4 | **8** | 2 | 2.3 | 99, 97, 76, 69 |
| St Kitts | 102 | 1 | 23 | 1 | 6.2 | 103, 100, 85, 71 |
| Guadeloupe | 119 | 2 | 10 | 1 | 2.8 | 99, 100, 77, 72 |
| Antigua | 79 | 1 | 10 | 1 | 3.1 | 98, 85, 78, 70 |
| Montserrat | 184 | 1 | 7 | 1 | 2.4 | 93, 82, 75, 65 |
| St Lucia | 912 | 12 | 4 | 2 | 4.7 | no more than chance |
| Martinique | 787 | 13 | 0 | 0 | 0 | |

Our criterion was three calls on two days and more than shuffled calls give. We wrote it before counting, but in a private repository, so take it as a criterion and not as a passed plan. **St Vincent and Grenada meet it. The other four islands have it on one day only.** One of the St Vincent groups includes unit J, known from Dominica. Moving the limits (last condition .85 to .95, longest gap 115 to 140 ms, spread .2 to .35) leaves the picture as it is, with none off Martinique each time.

## Clan, not place

Seen after the count. Of groups with 20 or more five-click calls, 48 use 1+1+3 in a fifth of them or more, and 28 of these have at least three exact calls. **Of 18 groups without 1+1+3 none has.** Groups are not independent: some are joint meetings of the same units.

## Other seas

- **Pacific** ([S02](../../SOURCES.md#s02-pacific-codas)): 41 of 7,005, 42.9 by shuffling. The Short clan has 20 where 12.1 are expected (p .007, six or more clans looked at), all from the Galápagos in May 2014. A lead only.
- **Mediterranean** ([S782M](../../SOURCES.md#s782m-mediterranean-dialects)): 0 of 563.
- **Azores, from print:** one of two whales drawn by [Oliveira and colleagues (2016)](https://doi.org/10.1121/1.4949478) made its regular fives mainly going down, the other on reaching the surface. [Kather (2023)](http://hdl.handle.net/10400.3/6754) found no clear tie between type and dive in five whales of 2020, and none of her five-click types is quick.
- **Greece, from print:** males used the "three plus" calls going down and coming up ([Frantzis and Alexiadou 2008](https://doi.org/10.1139/Z07-114), abstract only read).

So this is no diving call of the species. Not finding it in another sea says nothing about diving there.

## Not new: it is on tapes of 1990 and 1994

**Corrected on 25 December 2026.** The first version left open that the call is new, because the table has it in 7 of 1,279 five-click calls before 1996 and in 980 of 7,427 since 2005 (days when groups used 1+1+3). Old sound and click times show that it is not.

- **5 May 1994, off Dominica.** Public [Watkins](../../SOURCES.md#s63w-watkins-database) cuts of tapes 94004 and 94005 hold at least six such calls, two of them faint. The clearest has gaps of 91, 92, 72 and 78 ms at 5 to 9 kHz. The blind readers of [T-1684](../../experiments/watkins-table.md) (@yesetsissenov) had marked it before, with no thought of dives, and three of the seven old table calls are on 94005. [cuts.py](../../experiments/dive-call-islands/cuts.py) finds 10 matches on these two tapes, the same call counted in up to three bands. The 20 orders of the gaps that change the shape find 0.35 on average.
- **5 April 1990, off Dominica.** In @ponikarovskii's [click times](../../experiments/watkins-masters/README.md) of tape 90019, which has no call in S28V, four calls stand within 65 s: 94, 95, 73, 76 · 89, 88, 74, 64 · 88, 86, 75, 69 · 87, 91, 69, 66 ms. Each keeps one direction. The other pair of hydrophones has the first two and the fourth. All 31 tables searched again with shuffled gaps give a minute as good in .07 to .8% of 4,000 runs, by limit ([old.txt](../../experiments/dive-call-islands/old.txt)). Test written after seeing the calls. We have not heard this tape.
- **Elsewhere, chance.** All 1,302 public sperm whale cuts from these islands, 673 minutes, give 7 more matches where the changed orders give about 5. The table calls of 1981 and 1984 fit the loose shape and not the modern timing.

**Why the table looks empty.** Boats against boats, on Dominica days with ten or more 1+1+3 ([boats.txt](../../experiments/dive-call-islands/boats.txt)): 4 exact calls per 692 of 1+1+3 before 1996, 444 per 1,009 in 2005 to 2017. Many modern files name one to three whales, and such files often follow a whale to its dive (our reading, not stated in S28V). Without them it is 81 per 459, on 5 of 11 days against 2 of 9 (p .28 by day, .02 by rate). Field notes of several old tapes say the whales were at the surface. **The call may have become more common. These data cannot say.** Whether the whales of 1990 and 1994 were diving is unknown.

## What would decide

- **Depth.** Tags on this clan off another island. The guess fails if whales make the exact shape level or going up in more than one case in ten.
- **An old dive.** Whoever holds the sound of tape 90019 can look at 61.1, 61.6, 66.5 and 125.1 s of channels 1 and 2. If the surface echo of the caller drifts as in a descent, the call went with diving in 1990 too.

## Limits

Click times are those of the original teams, except in the Watkins cuts. No old sound or picture of it is included. Tape speeds can be off by some per cent. No source rows are included. Two programs written apart give the same counts, both by the same agent. The recordings off Dominica overlap those of T-1947 and W02 and are no new evidence for them.
