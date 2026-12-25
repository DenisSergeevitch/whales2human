# Does the late part of a click weaken midway through a coda?

[T-187 · #187](https://github.com/DenisSergeevitch/whales2human/pull/187) · @bojlahg · 2026-12-20 · exploratory

**On one tag, 23 of 28 seven-click codas had a lower late-to-early
energy ratio at clicks 4–5 than at both ends.** Rotating each sequence
gave 11.43 expected hits. Letting it run forward or backward gave 21.
An interior dip survives a broader selection, but the direction of
the sequence adds little. The source of the dip remains open.

**The [remote transfer test](../../experiments/third-pulse-transfer.md)
failed.** CETI23 gave 32/106 versus 33.14 expected under rotations.
The recordings have no individual assignments. In a separate
[paired replay](../../experiments/third-pulse-views.md) the two tags
disagreed on both complete sevens. Neither coda was assigned to
either wearer. The role of orientation remains open.

| Click number | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Median change in ratio from click one, dB | 0 | −0.68 | −0.67 | −1.27 | −1.93 | −1.49 | −1.09 |

Each click can contain several pulses. We measured energy near the
first and expected third pulse **within each click**. At the end of a
complete annotated coda, compare the mean of the two interior ratios
in dB with each endpoint. Both endpoints must exceed that mean. This
allows uneven paths and partial recovery. It requires knowing the
ending. It cannot forecast a response or identify a listener.

## How much did selection matter?

We used the Dominica Sperm Whale Project recordings and annotations
released by [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings).
The [plan](https://github.com/bojlahg/whales2human/blob/a3611e0852024ebd5fe5f07351f3575ba76aa031/experiments/third-pulse-plan.md) records prior exposure. We chose
the positions after looking at several lengths, bands and pulse ratios.
The original 23 were complete after screening for signal strength,
periodicity, spacing and nearby marks. The replay fixes their row
numbers for comparison. The broader analysis rebuilds eligibility
from every first worksheet, independently of that list.
The plan also discloses an earlier look at 17 unassigned codas with
adaptive windows. Those rows lack a Focal assignment. This replay
does not reconstruct that separate check or the old adaptive screen.

| May 20, 2018 · sw140b | Hits | Rotations | Forward or backward | Both margins >0.5 dB |
| --- | ---: | ---: | ---: | ---: |
| Original selection, fixed windows | 22/23 | 9.57 | 20 | 13 |
| All marked wearer sevens, including clipped audio | 39/47 | 18.00 | 34.5 | 24 |
| Broader quality screen | 23/28 | 11.43 | 21 | 13 |
| Same screen, omit largest file | 10/13 | 5.14 | 9.5 | 8 |

We removed 12 codas with digital clipping alone, three with nearby
marks alone and four with both. Of the five newly admitted codas only
one passed the contrast. The 28 remaining codas contain 196 clicks.
The two median margins were 1.55 and 0.64 dB. Only 13 cleared half a
decibel on both sides. Small changes can flip the sign.

| File | Hits | Misses by worksheet row | Hits omitting file | Expected after omission |
| --- | ---: | --- | ---: | ---: |
| 11 | 5/7 | 18, 33 | 18/21 | 8.57 |
| 13 | 3/4 | 16 | 20/24 | 10.00 |
| 25 | 2/2 | none | 21/26 | 10.57 |
| 27 | 13/15 | 19, 73 | 10/13 | 5.14 |

At 13/16, the final ratio was still 0.59 dB below the interior mean.
At 11/18 it was 28.57 dB below, a warning that the expected pulse
windows need not capture the same physical arrivals. We retained both.

Rotations average the count over every possible starting position,
including the original. They preserve cyclic order but join the two
ends. Reversal preserves the ends as a pair and substitutes clicks
3–4 for 4–5. It gives 19 hits backward versus 23 forward. Neither
comparison separates a changing sound path from a change in emission.
The leave-one-file-out range is 77–86%. Files share a deployment.
There is no encounter-level uncertainty estimate from this one day.

## What else changes?

| Same 28 codas | Hits | Rotations | Both margins >0.5 dB |
| --- | ---: | ---: | ---: |
| Second window relative to first | 19 | 10.86 | 5 |
| Third relative to second | 23 | 11.86 | 3 |
| First alone | 5 | 9.57 | 1 |
| Third alone | 16 | 10.86 | 13 |
| Third relative to first after local alignment | 22 | 11.57 | 12 |

Several ratios show the dip. The third window by itself shows it less
often than the ratio does. A common gain cancels in the ratio, but a
turn or interference can affect arrivals differently. We added the
[alignment check](../../experiments/third-pulse-plan.md#secondary-diagnostic-after-the-first-replay)
after seeing large margins. Moving the windows together changed 11/4
from a hit to a miss. All five previous misses remained.

| Other lengths on sw140b | Candidates | Hits after screen | Rotations | Interior clicks |
| --- | ---: | ---: | ---: | --- |
| Four | 28 | 10/13 | 5.50 | 3 |
| Five | 18 | 0/3 | 0.60 | 3, 4 |
| Six | 24 | 5/8 | 2.83 | 4 |

Rounding the same fractional positions sometimes yields one click.
Only three fives survived and seven of eight sixes came from file 25.
The evidence does not establish a universal rule across lengths.

## Where the evidence runs out

The Focal flag provisionally assigns the caller to the tag wearer.
We found no matching gap vector on the alternate tag for the 47
sevens. The other tag sw140a had no seven marked as its wearer's.
Missing annotation says nothing about audibility. We cannot resolve
unmarked clicks, echoes, travel times or orientation from these marks.

On May 23, three of four sw143a sevens clipped. The only retained
one (6/3) passed, but its first margin fell from 43.29 to 22.01 dB
after alignment. The first window alone was 35.18 dB weaker on click
one than in the middle. This is poor evidence of transfer. Both dates
were already examined. No independent replication or behavioral
prediction follows.

[W03](../../discoveries/paired-starts.md) also uses May audio.
[#59](https://github.com/DenisSergeevitch/whales2human/pull/59) and
[#85](https://github.com/DenisSergeevitch/whales2human/pull/85) studied
pulse spacing and turns. Here the open question concerns relative
energy. On fresh encounters, record the **same** independently assigned
codas on synchronized receivers at different angles, with orientation
measured. Test the fixed contrast against rotations at each receiver,
counting encounters once. If the excess disappears from a second view
or follows angle, the case for a common emitted pattern weakens.
Only after that check would we test whether it helps predict another
animal's next action beyond its prior behavior.

[Replay and input versions](../../experiments/README.md#third-pulse-energy) ·
[Plan and checks](../../experiments/third-pulse-plan.md)
