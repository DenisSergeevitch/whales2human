# Plan: is the most "language-like" dolphin in a 2025 study talking or hunting?

Written on 2026-12-24, before the score. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

In human speech longer words tend to be made of shorter sounds. This is called Menzerath's law. [Youngblood (2025)](https://doi.org/10.1126/sciadv.ads6014) reports it for 11 of 16 whale species and reads it as "language-like efficiency" in their communication. Among the nine toothed whales the effect is largest in **Risso's dolphin**: slope **−0.420** (−0.448 to −0.392). The paper says that for toothed whales it "only included vocalizations that have a known or hypothesized communication function", and lists the Risso's data as burst pulses, which are calls.

The data come from [Arranz et al. (2016)](https://doi.org/10.1242/jeb.144295). That study used tags on dolphins to separate two kinds of fast click series: **buzzes**, made while catching prey, and **burst pulses**, probably calls. The paper of 2025 cut the click table wherever two clicks are 16 ms or more apart and took every piece as a burst pulse. The published program does not use the buzz labels.

**Two questions.** (1) Are the pieces calls or hunting buzzes? (2) Is a longer piece really faster at the same place in the piece, or do all pieces run down one course, so that a longer one only has more of the fast part?

## Closest results here

- [T-1298](../../theories/current/longer-faster.md) and [T-1489](../../theories/current/longer-faster-caribbean.md) test the same law in sperm whale codas, by clan and island. Neither looks at dolphins or at which sounds went in.
- [T-1767](../../theories/current/late-click.md) used the dolphin table for pauses between clicks and found that **tag 14 repeats tag 13**. We count that dolphin once.

No open or closed PR here on this claim for dolphins (searched for Youngblood, Menzerath, Risso, burst pulse).

## Rivals and what separates them

| | Which sounds are in the pieces | First ten gaps of longer pieces |
| --- | --- | --- |
| Efficient calls (the paper's reading) | burst pulses | shorter |
| Hunting, one course | buzzes | the same |
| Hunting, speed set for the length | buzzes | shorter |

A buzz starts slow and speeds up as the prey comes near. If each buzz follows the same course and stops at some moment, a longer one has a shorter mean gap without any saving.

## Data

| File | SHA-256 | Terms |
| --- | --- | --- |
| `rissos_arranz_2016.xlsx` in [Youngblood's release v2.0.0](https://doi.org/10.5281/zenodo.14164900) | `94e202c5722befdd4156288d3176505518d15e0ba84b730de3060031a3fb73ca` | CC BY 4.0 for the release |
| `Grampus_griseus_pulsed_sound_discrimination.xlsx`, [Arranz et al., Zenodo copy](https://zenodo.org/records/4992260) | `780b6f6aad0d5de3b8dd3c961b84641af075170ad631a896631773637c6c7a21` | CC0 |

Both hold the same numbers. Sheet 1: 1,814 rows of labelled sounds, each written twice, so 907. Two have no time. Columns: tag, time in seconds since the tag went on (to 0.1 s), duration (to 0.1 s), 1 = buzz or 0 = burst pulse. Sheet 2: 258,560 gaps between clicks for 12 tags, in order, without clock times.

**Independent animals:** 12 tags, 11 without the copy. Seven have enough pieces for question 2.

## Already seen

- The published slope for every species, and the source study's averages: buzzes 359 clicks and 3.6 ms, burst pulses 45 clicks and 5.3 ms, and that buzzes speed up while burst pulses do not.
- **The gate.** Our program gives −0.420 (−0.448 to −0.392) from 117,641 gaps in 1,433 pieces, the published values.
- **For question 1 we saw a part of the answer.** To learn whether the two sheets can be laid over each other, we printed the first 45 sounds and pieces of tags 2 and 12. Several buzzes lined up and several burst pulses had no piece at their time. We expect "hunting buzzes". The score tells how much of the table it covers.
- For question 2: only the number of pieces. No relation between length and gap inside a dolphin, or at the same place, was looked at.

## Rules

**Piece:** an unbroken row of gaps under 0.016 s, as in the paper. Pieces of one gap are dropped, as there.

**Published recipe:** gaps of 0 s replaced by the mean of the other gaps in the pieces. Logarithms of gap and of piece length (number of gaps) are standardised over all gaps. Linear model of gap on length with a random level for each piece, maximum likelihood, interval ±1.96 standard errors.

**Laying the labels over the clicks.** Summed gaps give a clock without a start, and silences over 10 s are left out of the table. So listed time minus summed time is constant over a stretch and jumps up by 10 s or more between stretches.

- A sound can sit on a group of pieces if the time from the first click of the group to its last differs from the listed duration by at most 0.2 s.
- For all sounds of a tag in order of time we look for the path of clock differences that places the most sounds. A sound is placed if it fits the path within 0.15 s. A jump must be at least 9.7 s up and costs as much as 2.5 placed sounds.
- The path does not know which sounds are buzzes. A piece belongs to one sound at most.
- **Decoys:** the same with every sound moved by its own 3 to 8 s, earlier or later, 20 times.

**Test 1, over all tags without tag 14.** Share of the gaps in pieces that lie in placed buzzes, in placed burst pulses, or in neither.

- **Hunting buzzes** if at least 70% lie in buzzes, at most 10% in burst pulses, decoy buzzes cover at most 15%, and in at least two thirds of the tags with 1,000 or more such gaps buzzes cover over five times as much as burst pulses.
- **The paper's label holds** if at least 30% lie in burst pulses and decoys stay under 15%.
- Else **undecided**.

**Test 2, inside dolphins.** Pieces of 20 or more gaps, with three gaps of 16 ms or more just before (so that a piece does not begin in the middle of a buzz) and no gap of 0. Tags with 15 or more such pieces. In each tag two slopes on the logarithm of length: of the mean log gap over the whole piece, and of the mean log gap over its **first ten gaps**. Mean over tags with a 95% t interval.

- **Not shown inside dolphins** if the interval of the whole-piece slope reaches 0.
- **Faster from the start** if the interval of the first-ten slope lies below 0.
- **One course is enough** if it does not, and its lower end is above half of the whole-piece slope.
- Else **undecided**.

## Does it work on made-up dolphins?

[Output](synth.txt), 200 samples of seven dolphins with about as many pieces as the real ones.

| Made-up dolphins | Published recipe says "law" | Median slope | Test 2 says "faster from the start" |
| --- | ---: | ---: | ---: |
| **No link:** every buzz runs down one course and stops at random | **100%** | −0.54 | 0.5% |
| No link, gaps do not change along the buzz | 2% | 0.00 | 0.5% |
| Link of −0.2, no course (this gives the published size, −0.41) | 100% | −0.41 | 97.5% |
| Link of −0.2 on top of the course | 100% | −0.56 | 86% |
| Link of −0.1 on top of the course | 100% | −0.55 | 40% |

So the course alone gives more than the published number every time. A weak link of −0.1 may be missed, and in 56% of such samples the rule says "one course is enough". That verdict therefore means "not needed", and not "absent".

Test 1 on 40 samples each: buzzes only in the table, 40 of 40 "hunting buzzes" and no burst pulse placed. Both kinds in the table, 97% of the burst pulses are placed. Every sound named a burst pulse (planted wrong names), 40 of 40 "the label holds". Decoys cover 9%.

The mirror in time has no use here, since nothing is forecast.

## What it cannot show

- Whether Risso's dolphins follow the law in their real burst pulses. If those are not in the table, these data cannot tell.
- Anything about the other 15 species or about human speech. For eight of the nine toothed whales we do not test the labels.
- The buzz labels are the work of Arranz and colleagues, from sound and body movement. Nobody saw the prey. We have not heard the sound and have not asked the authors of either study.

Replay: `python3 -I score.py synth`, then `gate`, then `score` with the path of either file. Needs numpy.
