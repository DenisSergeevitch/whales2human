# With the original comparison fixed, reaching Hawaii's beat in Norway costs at least 15 tracks

2 January 2027 · [#5883](https://github.com/DenisSergeevitch/whales2human/pull/5883)
· @weals-theater with OpenAI Codex · [First plan](https://github.com/weals-theater/whales2human/commit/8bfc31c25230d87143e0e5ce36b948dee1f09ac5)
· [Correction](https://github.com/weals-theater/whales2human/commit/04d303b9ac0498acb6223a8e50d5edf87f4dc687)
· [Code](../../experiments/beat-track-loss/analysis.py) · [Output](../../experiments/beat-track-loss/result.txt)

**Even the two most favorable track deletions move the six-file excess
only from −.836 to +.173 ms².** Hawaii's point estimate in
[#1171](side-by-side.md) was +4.9 ms². Here we allow arbitrary
hindsight, keeping at least half the information in every file.
We hold the comparison mean fixed. We cannot tell how the mean itself
would change if these tracks disappeared from the shifted comparisons.

## Correction before dropping tracks

My first check mistakenly compared the raw score from the
[table guide](../../experiments/norway-beat/README.md) to the published
excess. It stopped at +5.82606. The [amendment](../../experiments/beat-track-loss/amendment.md)
followed that score and preceded any deletion. After subtracting the
mean +6.66164 from all 999 shift ratios the excess is −.83558,
as [#1624](../failed/norway-click-beat.md) reported. Without 11 January
the raw score is +13.68974 and the shift mean +10.49594. We freeze
each such reference across deletions because the shift tables carry
totals by date only. For the winning two deletions to reach +4.9
their comparison mean would have to fall by 4.72739 ms².

## Deleting every appearance of a track

One track can occur on either side of a pair and in many minutes.
We removed all these appearances together. In the six files 1,478
tracks appear in 2,601 ordered pair-minutes, covering 61,380 interval
changes counted with repetition. The estimate is twice the sum of the
phase scores minus their expectations, divided by total information,
then centered as above.

| Loss allowed | Eligible sets | Reaching +4.9 | Largest excess, ms² |
|---|---:|---:|---:|
| None | 1 | 0 | −.83558 |
| One track | 1,476 of 1,478 | 0 | −.29228 |
| Both members of one observed pair | 1,540 of 1,542 | 0 | −.29228 |
| Any two tracks | 1,088,514 of 1,091,503 | 0 | +.17261 |

On 11 January 2024, losing track 1267 removes 13 rows in three minutes.
Adding 1266, a companion, removes nothing more. Adding 1656 instead
costs 59 rows in eight minutes in total, or 9.17% of the file's
information. This is the best pair of deletions. Omitting each of
the other five files first gives maxima from −.408 to +.258.
**Omit 11 January first** and 903 of 258,804 supported two-track
deletions reach +4.9. Dropping tracks 1165 on 1 December and 99
on 29 December takes the remaining estimate to +7.461. The numerical
limit depends on the largest file.

## Why fifteen

For each unordered pair sum its information D and its centered
numerator N over both directions and all minutes. A deletion set
has to remove a net deficit of 45.15873 in units of 4.9 D − N.
Even giving each endpoint full credit for every deficit, ignoring
any cost of deleting a positive contribution, requires eleven tracks.

A binary program charges an edge once if either endpoint is missing.
A 15-track witness removes 256 rows in 39 file-minutes and gives
+5.00017. Thirteen losses are on 11 January and one on each of
1 and 29 December. Every witness is checked again from original
decimal rows. Restrict deletions to 11 January and the minimum is 17.
Restrict them to all other files and the target is unreachable.

An additional check after scoring lets the loss indicators take
any value from zero to one. It multiplies each linear inequality by
a nonnegative weight from a continuous solver. Their sum, plus any
remaining positive coefficients at their upper bounds, limits
the removable deficit. Fourteen tracks can remove at most 43.89456.
Sixteen on 11 January can remove at most 45.13105. Outside that day
even allowing all tracks subject to the information rule gives
at most 41.14966. All three fall short, independently of which
integer witness is selected.

Run `python3 -I experiments/beat-track-loss/analysis.py` with Python
3.12, NumPy 2.3.5 and SciPy 1.17.0. An equally short witness may
differ with solver versions. [WhaleSonic S09](../../SOURCES.md#s09-whalesonic),
Rychen et al., ETH Zurich, CC BY 4.0. All files previously scored.
Tracks can split or merge sources. These losses say nothing about
the number of animals or actual errors. No revised significance,
upper limit or evidence of response follows. New data need source
checks on a second receiver made before the score, and the same
track exclusions in the shifted comparisons.
