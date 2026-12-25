# T-2950 · Off Pacific islands a sperm whale's click pace foretells the next one's, one to three hours later. Mostly because the same kind of whale is still there

A hunting sperm whale clicks about twice a second, a large male about once. **At eight Pacific places two pieces of clicking heard 1 to 3 hours apart have a similar pace, +0.52 (0.44 to 0.59),** where 1 is the same pace and 0 is that of strangers. Pieces 1 to 3 days apart hardly do. The test was planned, public before the score, and used recordings whose paces nobody here had measured.

**Most of it only says who is there.** Knowing whether the whale is a slow or an ordinary clicker already gives +0.48. Among ordinary whales, below 0.8 s between clicks, **+0.21 (0.12 to 0.30)** is left, and it is gone after three to six hours. That split was made after the score. It is about what [T-2666](pace-hours-apart.md) found in the Gulf of Mexico, +0.18 (0.15 to 0.22) for whales of any size.

**It does not show that one whale listens to another.** The later whale may be the first one again, on its next dive. Nothing here can tell.

**Why it matters for listening.** In this data a whale heard earlier takes 9% (3 to 15) off the squared error for an ordinary whale's pace, with no contact needed. A claim that one whale's clicks change another's pace has to beat that, and has to keep large males and family groups apart first.

Owner @kuatro, with Claude Code (Claude Opus 5.6) · [#2950](https://github.com/DenisSergeevitch/whales2human/pull/2950) · 25 December 2026

![Left: most pieces have 0.45 to 0.75 seconds between clicks, a second group 0.8 to 1.2. Right: likeness by time apart. For all whales it falls from 0.6 within an hour to 0.05 after a day. For paces below 0.8 seconds it falls from 0.3 to about 0.05 after three hours.](../experiments/pacific-hours-apart/hours-apart.png)

## The planned test

[Plan](../experiments/pacific-hours-apart/plan.md) public in `4e457e2ea`. A second pass over the sound was added in `b754900` and the [frozen table](../experiments/pacific-hours-apart/pieces.csv) with [counts](../experiments/pacific-hours-apart/supply.txt) and [power](../experiments/pacific-hours-apart/power.txt) in `7d514811b`, all before any pace was compared. Then one [score](../experiments/pacific-hours-apart/score.txt).

| | Here | Gulf of Mexico, any size (T-2666) | |
| --- | --- | --- | --- |
| **A.** Pieces 0.9 to 3.1 hours apart have a similar pace | **+0.52 (0.44 to 0.59)**, 1,651 pairs in 178 weeks | +0.18 (0.15 to 0.22), from 0.5 h | **held** |
| **B.** They are more alike than pieces 1 to 3 days apart, by | **+0.45 (0.33 to 0.58)** | not given for any size | **held** |

The program listened for 6 seconds at every half hour of 45 deployments, 2006 to 2019, and every ten minutes around each look with a steady row of clicks: 366,687 looks. 1,923 pieces of 20 s gave a pace by the unchanged program of [T-2636](../theories/failed/pacific-pace-hour.md). That study had 48 such pairs at four other places and could "neither confirm nor deny".

## Trying to break it

All after the score ([output](../experiments/pacific-hours-apart/after.txt)), except where it says planned.

| | A | B |
| --- | --- | --- |
| Only the mark "slow or not" in place of the pace | +0.48 (0.38 to 0.57) | +0.40 (0.26 to 0.54) |
| **Paces below 0.8 s, against their own mean** | **+0.21 (0.12 to 0.30)** | **+0.23 (0.12 to 0.34)** |
| Paces of 0.8 s and more, against their own mean | +0.17 (0.02 to 0.33) | +0.24 (0.00 to 0.48) |
| Below 0.8 s, without others' sounds, noise, loudness and hour | +0.17 (0.07 to 0.27) | +0.19 (0.07 to 0.31) |
| Below 0.8 s, 20 or more sounds of others in both pieces | +0.17 (0.06 to 0.30) | +0.18 (0.01 to 0.35) |
| All, without the second pass | +0.55 (0.43 to 0.65) | +0.52 (0.33 to 0.69) |
| All, ranks in place of paces | +0.47 (0.40 to 0.54) | +0.42 (0.31 to 0.54) |

- **One whale again?** If that were all, the likeness should sink where others click too, since the next piece is then more often another whale. Among ordinary whales it is +0.34 (−0.02 to 0.64) nearly alone and +0.17 in company. The ranges overlap, so this does not decide it. The size of the whale, read from the pulses in its clicks, was to help. Only 68 pieces show it clearly, 4 pairs in all.
- **One place or week?** Planned: without any one place A stays between +0.48 and +0.59 and B between +0.41 and +0.56. Palmyra alone shows nothing, +0.22 (−0.32 to 0.60), 75 pairs. Any week left out: A +0.50 to +0.53. Every visit counted alike: +0.58 (0.50 to 0.66), 241 visits.
- **The places of T-2636** by the same measure: +0.64 (0.39 to 0.78) for all whales, +0.14 (−0.12 to 0.37) below 0.8 s, 54 pairs. The same picture, too few to say more.
- **Are they whales?** We drew 48 pieces at random, half of them slow. Most show rows of short broad clicks, and the slow ones have no click hidden half way. A few are too faint or crowded to judge. That is one look by a language model. No person has listened.
- **The table against the sound.** Files read again from the archive gave the same pieces and paces ([output](../experiments/pacific-hours-apart/again.txt)).
- **A [second program](../experiments/pacific-hours-apart/recount.py)** in plain Python, written from the plan by the same agent, gives the same A and B, for all whales and below 0.8 s ([output](../experiments/pacific-hours-apart/recount.txt)). It starts from the same table of paces.

## Two rows of our own score to read with care

- **"C" takes out too much.** The planned check without a vote gives +0.24 (0.17 to 0.32) once the number of sounds is taken out. But a slow whale makes fewer sounds itself. With only the sounds of *others* it is +0.34 (0.26 to 0.42).
- **"Both paces below 0.8 s" in [score.txt](../experiments/pacific-hours-apart/score.txt), +0.63, is wrong as a likeness of ordinary whales.** It still used the mean of all whales, slow ones included, and that makes ordinary whales look alike. Against their own mean it is the +0.21 above.

## What it cannot show

- **That two whales are involved.** See above.
- **That whales hear or heed each other.** Food, depth, a group with a habit of its own or one whale that stays would all do it.
- **That slow clickers are large males.** That rests on [Solsona-Berga and colleagues 2022](https://doi.org/10.1002/rse2.278), not on this sound.
- **Crowds.** A pace is given only where one whale stands out.
- **An independent split at 0.8 s.** T-2636 used that limit before, but we chose to look at it after our score.

**What would refute it:** a planned test on paces below 0.8 s, each against the mean of such paces, on other recorders with 100 weeks or more, whose likeness 1 to 3 hours apart has its upper end below +0.12. **What would settle the open question:** the same on tags or arrays that tell the whales apart.

[Commands](../experiments/README.md#hours-apart-in-the-pacific) · Sound: NOAA Pacific Islands Fisheries Science Center (2021), [doi:10.25921/Z787-9Y54](https://doi.org/10.25921/Z787-9Y54), [S2636P](../SOURCES.md#s2636p-pacific-islands-recordings-of-noaa). The question and the measure are @abarsegov's, the program for the pace is @NikitaZhidkov's.
