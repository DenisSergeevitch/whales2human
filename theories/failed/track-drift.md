# T-652 · Does one wrong click assignment cost another?

**One deliberate mistake cost 25 extra errors over 84 trials**, or
0.30 per insertion over the next three marks. We predicted at least
one. Five insertions spoiled all three later assignments. In most
trials the error count stayed the same.

This intervention changes an algorithm's memory. It says nothing
about a whale hearing or responding to a click.

[Plan](../../experiments/track-drift-plan.md) ·
[Replay](../../experiments/README.md#four-further-marks) ·
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)

## Where a mistake could persist

[#587](https://github.com/DenisSergeevitch/whales2human/pull/587)
grouped two completed sets of five clicks. In
[#636](https://github.com/DenisSergeevitch/whales2human/pull/636)
we supplied the grouping of four previous marks before each new
assignment. Here we supply four labels once, then run the tracker
for **four successive marks**. A wrong choice can distort the time
and sound references for the following decisions. A stable sound
path could instead allow recovery. Both May dates have already been
studied. No training or new encounters.

Seed the tracker with consecutive marks ABAB or ABBA. A and B are
first-sheet rows, named in order of appearance. Apply the #636
screen to the 27 launch recordings. The seeds span ≤600 ms, the
first target follows within 600 ms and adjacent marks are over
6 ms apart. Require complete audio windows at the five marks and
30 ms earlier. Greedily retain unused seed rows within file.
Of 127 starts, 41 had a gap longer than 600 ms among the next three
transitions. All other starts had the requisite marks, gaps over
6 ms, valid windows and no mark reuse. No replacements. None of
the 86 retained windows matched all seven gaps within 2 ms in
another file that day. There were 15 files on two dates.

At each supplied target time plus 3 ms, take the last two assigned
marks on each track. Compare mean absolute log peak difference and
absolute log change in inter-click gap. If they disagree, prefer
higher mean pulse similarity. Use the largest deviation from the
local mean within ±2 ms as the peak. Compare unit-length, demeaned
±1 ms snippets by maximum absolute correlation over ±0.25 ms lag.
No future label, later gap or final length enters a choice. The
four-step sample itself requires follow-up and can favor dense
annotations. X means a different row, always charged as an error.

## Comparing the four assignments

| Rule | Hits at steps 1, 2, 3, 4 | Hits / 344 | All four / 86 |
| --- | --- | ---: | ---: |
| Feed back each choice | 80, 78, 82, 84 | 324 | 73 |
| Keep the seed sounds, update timing | 80, 81, 81, 83 | 325 | 75 |
| Feed back using summed level and timing costs | 77, 70, 75, 74 | 296 | 65 |
| Correct after every choice | 80, 79, 83, 84 | 326 | 73 |

No abstentions at the 1e−9 tie tolerance. A third row occurred
five times in three windows. After those targets, only the corrected
tracker skips the update. Correction can change later decisions but
can never restore an already lost perfect window. The perfect count
for the rolling and corrected rules must therefore agree. When both
seed tracks continued without a third, the rolling tracker got
294/308 marks and 68/77 whole windows.

## Changing just the first update

For each first target belonging to A or B, insert it once on its
marked row and once on the opposite row. Run freely in each case,
keeping the sound and mark times identical. Score only the next
three. Two X starts cannot enter this comparison. In 84 trials
the changes in error count were −1 twice, zero 67 times, +1 eight
times, +2 twice and +3 five times. Right vs wrong first updates
gave 78 vs 74, 81 vs 71 and 82 vs 71 hits at successive steps.

| Sample | Trials | Rolling hits, right vs wrong | Extra errors | Frozen sound hits, right vs wrong |
| --- | ---: | ---: | ---: | ---: |
| Both dates | 84 | 241 vs 216 | 25 | 242 vs 231 |
| 20 May 2018 | 77 | 220 vs 198 | 22 | 221 vs 211 |
| 23 May 2018 | 7 | 21 vs 18 | 3 | 21 vs 20 |
| Without sw140a | 70 | 201 vs 182 | 19 | 202 vs 192 |
| Without sw140b | 21 | 61 vs 52 | 9 | 61 vs 59 |
| Without sw143a | 77 | 220 vs 198 | 22 | 221 vs 211 |

Both dates had a positive cost and passed the coverage floors.
The rolling mean, 25/84, misses the planned magnitude. It ranges
from 0.27 to 0.43 on omitting one recorder. These deletions show
sensitivity on dependent recordings. Two dates cannot establish a
population effect. Removing the three windows compatible with a
constant delay across seed pairs (≤8 ms signed lag change assuming
±2 ms mark errors) leaves 22 extra errors over 81 interventions.
Time-varying paths and partial echoes remain possible.

## Checks after seeing the result

[Additional plan](../../experiments/track-drift-checks.md).
At mark 34 in sw140a clip 15, the target rows were ABAB. A right
first insertion gave BAB next, a wrong one gave ABA. Changing
only the timing history or only the acoustic references gave BAB
in both cases. The other four complete reversals started at
sw140a 2 mark 137, sw140b 25 mark 70, sw140b 28 mark 232 and
sw143a 8 mark 151. Count marks from one within each file.

- Across the 84 interventions, changing only the first timing update
  cost nine hits and changing only the acoustic update cost 13.
  They need not add to 25. Later choices update both histories.
- The tracker itself misassigned only **four** of those 84 first
  marks. Correcting that first choice gave eight later hits instead
  of seven across the four. The forced errors include many choices
  the tracker ordinarily got right.
- The initial rule got 73/79 retained and 27/28 omitted starts
  on 20 May, 7/7 and 13/13 on 23 May. This recovers 120/127 overall.
  Requiring four targets excluded most second-day starts.
- Exclude any of the eight peaks below five times its preceding
  noise SD (20 to 5 ms before) or with absolute samples reaching
  .999 full scale within ±3 ms. The 26 remaining windows lost 12
  later hits to forced errors, ten with frozen references.

A separate reader using libsndfile, explicit shifted dot products
and majority votes reproduced all 86 histories, quality flags and
predictions. Its first pass incorrectly updated frozen references
on forced insertion. Keeping them fixed resolved all 15 affected
windows without changing the reported analysis.

## Next test

Independent localization and complete audio on new dates could
separate tracking errors from changes of source and missed marks.
Include real third sources and allow rejection. Count how often a
naturally occurring initial error destroys an otherwise correct
continuation. These worksheet rows alone cannot identify animals,
direct arrivals, a listener or a response.
