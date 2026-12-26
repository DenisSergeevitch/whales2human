# Plan: do small drifts beside large errors explain our 314 other pairs? (#2233)

Written 2026-12-25T13:25Z, before any split of our pairs was computed. **Exploratory:** the score of the 314 pairs together (+0.07) and of our 217 matched pairs (+0.34), and the author's own table for 260 pairs, were known. Read before writing: the author's `experiments/aeon/weak.py`, `weak.txt` (branch claude/recounted-from-sound, commit fc3022e95), `adeon/far.py`, `aeon/aeon.py`. Read, not run.

## The author's definition, as read from the programs
- Drift: straight line through the bearings of the half minutes in which both whales have a track (pair: 120 s together, 4 steps each, 12 degrees apart).
- Error: root of 2 x max(scatter squared, 0.05 degrees squared) / sum of squared times. z = drift / error, cut at 3 on both sides.
- Group by the smaller |z| of the pair: 2 or more, 1 to below 2, below 1.
- "Signs agree": mean of sign(cos x z1 x z2), weighted by |cos| of the angle between the two whales. Size of z has no weight here.
- Clear share of a pair: erf(|z1|/root 2) x erf(|z2|/root 2), averaged with the same weights.
- Likeness = signs agree / clear share in the group "2 or more". Foretold = likeness x clear share of the group. In the first group it equals what is seen, by construction.
- Range: whole weeks (from Monday) drawn, 95%. The author draws 4,000 times; I draw 100,000 with two seeds.

## Our pairs
First run (`mine.csv`), whole tracks, 531 pairs: 217 whose two tracks belong, one to one, to a pair of the table (as in `round2.py`, part 12), and the 314 others. My list must give 217, 314 and +0.0705 again, or I stop.

## What I compute
1. The author's three groups for the 314 and for the 217: pairs, signs agree with range, foretold by the likeness (a) of the same set's own first group, as the author does, (b) of our matched pairs' first group, (c) of the author's first group (their 260 pairs, recomputed by my program; it must give their table).
2. All 314 against all 217: seen; what the errors alone take off, likeness of the 217 (all groups: seen / clear share) x (clear share of the 217 less clear share of the 314); and the rest, D = seen in the 314 less likeness of the 217 x clear share of the 314. Weeks drawn together for all sets.
3. The same as 2 with the weight of our posted score, |cos x z1 x z2|, in which badly measured pairs already count little.
4. Sensitivity: our plain error (no root of 2, no floor); weeks from Thursday.

## How I will read it (step 2, gap G = seen in the 217 less seen in the 314)
- **The errors do not explain it:** the 95% range of D lies below 0.
- **They explain it:** the range of D includes 0 and does not reach -G (the case in which errors explain nothing).
- **The numbers cannot tell:** anything else.
Step 3 is read the same way and reported even if it says something else.
