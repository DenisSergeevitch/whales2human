# Plan: after one whale's call, does a machine list lose the next whale's call?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code. Written on 25 December 2026, before any loss after a call was counted in real sound or in the real list.

## Question

A program listens to months of sound and writes a list of whale calls. **Is a call less likely to get onto that list because another call came 0 to 60 seconds before it?** We put real right whale calls at known times into real sound and count how many the program finds.

## Why

Three of our pages stopped at the same wall. After a neighbour's call the lists show a hole:

| Page | What the list shows | Needed loss, if the program alone makes it |
| --- | --- | ---: |
| [T-2751](https://github.com/DenisSergeevitch/whales2human/pull/2751), Bryde's whales off Hawaii | 4 calls 10 to 30 s after a neighbour's, 61 due | 93% |
| [T-2761](https://github.com/DenisSergeevitch/whales2human/pull/2761), right whales, Cape Cod Bay 2010 | no call within 10 s of a neighbour's, about 69 due | near 100% |
| [T-2687](https://github.com/DenisSergeevitch/whales2human/pull/2687), minke whales off Hawaii | about two thirds of the usual calls at 10 to 30 s, slow callers | a third |

Either the whales wait or the program goes deaf. Those tables come without their sound. Here sound and list are both open.

**Closest results.** T-2751 planted lost calls in made-up tables. T-2760 showed that three in ten sperm whale entries go missing while dolphins click. Neither had sound. In print, calls have been planted to find how faint a call a program can hear (for example with PAMGuard's injection module). We found no count of loss by the time since another whale's call.

**What separates the two readings.** If a finder goes deaf, loss is large at the delays where the holes are (10 to 30 s) and falls slowly. If it does not, loss is large only while two calls overlap (0 to 2 s) and is gone after that.

## Sound and list

"Array Monitoring of North Atlantic Right Whales in Cape Cod Bay", NOAA open archive, https://doi.org/10.25921/x68p-cj94, described by Garcia and others 2025, https://doi.org/10.3354/esr01384. Five recorders 6 to 15 km apart on one clock, February to June 2019, 2 kHz, files of 15 minutes. The list was made by the authors' neural network, which looks at 2.2 seconds at a time. We use their limit, score 0.75 or more ("listed call"). The archive names no licence for the data: we link it and publish counts only. SHA-256 of lists and model in [inputs.sha256](inputs.sha256).

**Seen before this plan.** Numbers of listed calls on eight days; how the finder does on *lone* calls; how well places predict the time at a fifth recorder on the three tuning days. A scout tried a crude finder on one file (11 April, left out here): it caught 17 to 33% of planted calls, too few to use. Nobody has looked at loss by delay in real sound with a working finder, nor at the spacing of entries in the list.

**Days kept apart.** Finder and planted calls come from 28 February, 28 March and 25 April (24 files each), with 8 files of 30 May as a day nearly without whales. The test uses other days only.

## The finder ([finder.py](finder.py), [tune.py](tune.py))

Own work, no downloaded code or model. The sound becomes a picture of pitch (47 to 305 Hz, 7.8 Hz rows) against time (32 ms steps, pieces of 256 samples). The background is taken away, values are held between −5 and 25 dB, and pieces of 1.8 s, every 64 ms, go through a network with 48 inner units. It learned from the authors' entries of 28 February and 25 April. Pieces above a limit are entries, best first, no two within 1.0 s.

**The background rule is the suspect:** a loud call can raise it and hide the next one. So there are three finders, equal but for this rule. Each is a rule of a published program:

| Name | Background | Used by |
| --- | --- | --- |
| **file** (main) | middle value of the whole 15 minutes | simple list makers |
| run | running mean of the sound before, weight 15% after 10 s | LFDCS, [Baumgartner and Mussoline 2011](https://doi.org/10.1121/1.3562166) |
| gpl | mean of the tightest half within a block of 60 s | the power-law finder, [Helble and others 2012](https://doi.org/10.1121/1.3685790), used off Kauai |

The rest of those programs is not copied. LFDCS and the Kauai program as a whole are **not** tested.

The limit of each was set to 10 entries an hour and recorder that touch nothing in the authors' list, on 28 March, a day the networks did not learn from:

| | file | run | gpl |
| --- | ---: | ---: | ---: |
| Extra entries an hour, 28 March | 9.6 | 10.0 | 9.5 |
| The same on 30 May, nearly no whales | 4.4 | 5.2 | 4.7 |
| Listed calls of 28 March found (2,134) | 90% | 91% | 91% |
| **Lone planted calls found (2,215)** | **86%** | **87%** | **87%** |

The entry condition, 80% of lone planted calls, is met. Found by loudness: 15% below −6 dB, 79% from −6 to 0, 96 to 98% above.

## Part 1. Planted calls ([plant.py](plant.py))

**Files.** Every second day from 1 March to 20 May 2019 without the tuning days and 11 April, eight files a day (01:30, 04:30, ... 22:30): 41 days, 328 files.

**Calls to plant.** 336 loud clean calls (over 14 dB, score 0.95 or more, nothing else listed within 4 s) cut with the 2 s after them, so with their own echoes. A planted call always comes from another day and another recorder than the place it goes to. Its loudness over the local noise is drawn from the 5,264 listed calls of the tuning days (middle 2.8 dB, middle half −1.4 to 8.3 dB). Noise is the middle one-second loudness, 70 to 250 Hz, within a minute either side.

**Found** means an entry within 0.5 s of the planted middle, nearer to it than to the first call. Places where the finder has an entry within 1 s already are passed over and counted.

Per file and recorder, where possible:

| Row | What is planted | Compared with |
| --- | --- | --- |
| lone (8) | one call; nothing listed at 0.3 or more for 60 s before and 5 s after | |
| **both** (2 a delay) | first **and** second call, in a lone place | the same second call in the same place without the first |
| **after** (3 a delay) | one call after a real listed call of this recorder, no other listed call between | lone calls of the same recorder and day (10 or more) |
| before (3) | the mirror: one call *before* a real listed call | the same. A finder that goes deaf cannot lose these |
| other after, other before (1 each) | one call after or before a real listed call of *another* recorder | the same |

Delays: 0 to 2, 2 to 5, 5 to 10, 10 to 20, 20 to 30, 30 to 60 s, even within each. **Loss** = 1 − found / found when alone. Ranges: 95%, whole days drawn 1,000 times.

Two more planned rows, to describe and not to decide: "both" with the first call 10 dB or more louder, and with the second call fainter than the noise (below 0 dB).

**Rule, for each finder and delay.**
- **Deaf:** the whole range of loss is above 20% in both rows "both" and "after".
- **Not deaf:** the whole range is below 20% in both.
- **Open:** anything else.

**Main answer:** the finder *file* at 10 to 20 and 20 to 30 s, where the holes of T-2751 and T-2687 lie. The other two finders tell what a background rule can do. "Can make the hole of T-2751" needs a loss of 90% or more, of T-2687 a third or more, at 10 to 30 s.

## Part 2. The authors' own list, nothing planted ([placed.py](placed.py) `missed`)

A call listed on four recorders whose times fit one place in the bay (within 0.3 s, sound at 1.47 km/s) is due at the fifth recorder at a known time. **Did the fifth list it (within 1.0 s)?** Clocks drift, so each recorder and day gets one common shift, at most 2 s. We sort by the time since the fifth recorder's last other entry, and in the mirror by the time to its next one.

- Days: all lists from 18 February to 11 June but the three tuning days (111 days).
- Loss after = 1 − listed / listed when the fifth recorder has nothing else within 60 s. "After against mirror" = 1 − listed after / listed before.
- Delays as above, but the first is 1 to 2 s.
- **Deaf:** the whole range of "after against mirror" above 20%, or the whole range of "loss after" above 50%. **Not deaf:** both ranges wholly below 20%. Else **open**.

Why the mirror: when calls are dense, four entries of *different* calls sometimes fit a place. Then nothing is due at the fifth recorder, and it looks like a loss. This happens before an entry as often as after.

## Part 3. Joining the recorders ([placed.py](placed.py) `join`)

Lists of placed calls need one more step: entries of one call on several recorders are joined. T-2761 suspected this step. We lay two lone real calls of the list over each other, the second 0 to 60 s later, and run the joining rule of Garcia 2025, written anew from their section 2.2.2 (sets of 5, then 4, 3, 2 within 15.3 s that fit a place within 0.5 s). Our box for the bay holds some land. **Lost:** no joined call begins with the second call's first entry and holds only its entries. 1,000 couples a delay, the same line of 20%. A planted fault, "everything within 15.3 s is one call", must be seen as deaf.

## Does the rule work? On made-up data only

Made-up sound: noise with the pitch balance of 30 May, slow swells of 2 dB, 5 to 100 calls an hour. Planted fault: the finder drops a call within 15 s of another in a share of cases. [All rows](plant-made-up.txt), [part 2](placed-made-up.txt). **So the shape of loss on made-up sound was seen before the score.**

**Part 1**, 24 made-up days each, finder *file*. Loss in %, rows "both" / "after":

| Planted: deaf for 15 s in | 0 to 2 s | 2 to 5 | 5 to 10 | 10 to 20 | 20 to 30 | 30 to 60 | Verdicts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| no case | 23 / 4 | 0 / 0 | 0 / 0 | 0 / −1 | 0 / 0 | 0 / −1 | open, then not deaf |
| 10% of cases | 28 / 10 | 9 / 10 | 12 / 8 | 3 / 3 | 0 / −2 | 0 / 0 | open, then not deaf |
| 30% of cases | 47 / 34 | 29 / 31 | 31 / 33 | 14 / 19 | 0 / 1 | 0 / 0 | deaf to 10 s, open, not deaf |
| every case | 100 / 100 | 100 / 100 | 100 / 100 | 51 / 53 | 0 / −1 | 0 / 0 | deaf to 20 s, then not deaf |

The program reads back what was planted (10 to 20 s holds the fault for half of its length). In 100 random halves of the days without a fault, "deaf" came up in none. The finders *run* and *gpl* lost under 1% from 2 s on in made-up sound. So **"not deaf" is what we expect**, and the real sound can prove it wrong: there calls are smeared, ships pass, and other whales call all the time.

The row "after" passes over places with an entry within 1 s, so its first delay is really 1 to 2 s.

**Part 2**, 8 sets of 20 made-up days a row, verdicts at 1 to 2, 2 to 5, 5 to 10, 10 to 20, 20 to 30, 30 to 60 s:

| Planted: deaf for 15 s in | 1 to 2 s | 2 to 5 | 5 to 10 | 10 to 20 | 20 to 60 |
| --- | --- | --- | --- | --- | --- |
| no case | open 8 | open 8 | not deaf 8 | not deaf 8 | not deaf 8 |
| 10% of cases | open 8 | open 8 | open 8 | not deaf 8 | not deaf 8 |
| 30% | deaf 8 | deaf 1, open 7 | deaf 1, open 7 | open 7, not deaf 1 | not deaf 8 |
| 50% | deaf 8 | deaf 8 | deaf 8 | open 8 | not deaf 8 |
| every case | deaf 8 | deaf 8 | deaf 8 | deaf 2, open 6 | not deaf 8 |

Without any fault the plain "loss after" is 36% at 1 to 2 s, 24% at 2 to 5 and 15% at 5 to 10 s, and nearly the same before an entry: these are the chance fits. So **part 2 cannot say "not deaf" below 5 s.** The first version of its rule used the mirror alone. It gave "open" for a recorder that is always deaf, because then no entries are left on either side. We added "or loss after above 50%" before any real list was counted ([first run](placed-made-up-first-rule.txt)).

**Part 3.** Made-up calls from random places, 40 couples each: the second call was kept whole in 38 to 39 of 40 at 12 s, 27 to 32 at 5 s, 23 to 28 at 1 s, and in all at 30 s.

## What this cannot show

- One species, one bay, five recorders of one kind, and our own finder. It shows **what is possible for such finders**. It neither clears nor condemns the Kauai or the 2010 program.
- A planted call is a copy at another loudness. A truly faint call has travelled farther and is more smeared.
- Whether real whales wait or answer. No real second call is scored in part 1, and part 2 looks only at calls that four recorders have listed.
- "Listed" is the authors' network, not a person's ear. About 14% of listed calls are false by their own check.
- A finder can also lose calls to a person who stops looking, to a limit on entries, or to grouping of tracks. None of this is tested.

## Note of 25 December, after the count

The plan names the power-law finder as the one used off Kauai. The table of T-2751 was made with another finder of the same team, whose background fades in about 11 s ([Helble and others 2024](https://doi.org/10.3389/fmars.2024.1305505)). None of the three planned backgrounds copies it. We tried it afterwards: see the [result page](../../theories/failed/next-call.md). No planned rule or count was changed.

## Note of 25 December, after the review

A second agent rebuilt the counts from this text and found rules that stood only in the programs. They were in the programs before the count, and none was changed.

**Part 1.** A planted call is never louder than the clip it comes from was: its loudness is the smaller of the drawn value and the clip's own. This takes away most loud calls. Of the listed calls 2.2% are 20 dB or more over the noise, of the planted first calls 0.5%. A place needs 2.5 s of sound on both sides.

**Part 2.**

- The time of an entry is the middle between its begin and its end.
- **Search for places.** A net with steps of 0.4 km, 20 km to the west and east and 18 km south to 22 km north of the middle of the five recorders. One entry from each of four recorders. The other three may stand no further from the first than sound needs between the two recorders, plus 0.3 s. If one entry of the first recorder has more than 200 combinations, it is skipped.
- **Fit.** For each place, take the travel time from each of the four times. The spread of the four results is the misfit. The best place must have less than 0.3 s. The time due at the fifth recorder comes from the best place. All places with a misfit under 0.4 s must agree on it within 1.2 s.
- Each entry is used once, best fit first.
- A recorder counts on a day only with at least 20 placed calls and 20 entries of its own.
- **Clock shift.** All differences between entries and times due that are under 2.5 s, at least 10 of them. The shift is the value from −2 to 2 s, in steps of 0.1, with the most differences within 0.5 s.
- "Nothing else within 60 s" means on both sides.

With parts of these left to its own choice the reviewer got 71,337 placed calls on 73 days, against 68,125 on 74. The planned verdicts are the same. The sign of the small differences between after and before turns round at some delays.

**"Why the mirror" was too simple.** Chance fits do not fall alike on both sides: made-up lists without a fault read 6.8% at 2 to 5 s and 4.1% at 5 to 10 s. And a deaf recorder lowers the mirror too, so "after against mirror" shows only a part of a loss. Both stood in [our made-up lists](placed-made-up.txt) before the count.
