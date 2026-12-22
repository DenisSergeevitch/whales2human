# Which peak train did the sheet mark?

T-982 · [#982](https://github.com/DenisSergeevitch/whales2human/pull/982)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/99f5134d168023313fed9a8a070667bb3839ba6a)
· [Replay](../../experiments/README.md#choosing-among-peak-trains)
· [Separate calculation](../../experiments/peak_choice_check.py)

**Median energy picked the marked train in 437 of 439 calls
with competitors.** None of 17 alternatives beat it on both dates.
The fraction of energy concentrated in a short window won only
190 times. This is a check against existing labels. It requires
the annotated gaps and approximate times to generate the choices.
We cannot infer which peak arrived by a direct path.

## The choice

In [#972](https://github.com/DenisSergeevitch/whales2human/pull/972)
all 126 complete May 20 comparisons with peaks shifted by +17 ms
favoured the unshifted train on median detector energy. We knew
that result. Here each rule must beat every complete train found
at integer shifts ±3 through ±25 ms. A repeated tuple counts once.
Keep the target train found without shifting. Ties for first lose.

Reuse #972's extended selection on the same 27 paired sheets and
mono FLACs from [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
Use the first worksheet, require at least five marks and take up
to the first eight with gaps of at least 1 ms. Keep the first of
similar cross-tag timings on a date. Exclude competitors within
2 ms on another row. Require complete detector windows over the
full shift range. For each mark find one energy peak within 1 ms,
strictly maximal over ±2 ms and at least four times the median at
16 flanking positions. Retain at least 1 ms between successive peaks.
Require the full train plus at least one distinct rival.

| Date in 2018 | Rows | Short | Duplicate | Other row | Missing target | No rival | Kept | Trains including target |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| May 20 | 586 | 87 | 1 | 5 | 119 | 47 | 327 | 1,735 |
| May 23 | 172 | 41 | 0 | 0 | 14 | 5 | 112 | 767 |

No further edge losses. There were two to nine alternatives including
the target. Earlier shifts, later pulses, echoes and other sources
can compete. A different train need not be a different call.

## Equal weight per file

Use 60 kHz first differences. Detector energy sums their squares
within ±6 samples of a peak. E sums over ±30. The primary rule
maximizes the median detector energy fraction within E. The
[plan](../../experiments/peak-choice-plan.md) defines all 17 scores
in table order. The two local energy ratios divide by one plus
energy in the 48 differences immediately before or after the central
13. No feature uses the shift label. The earliest control uses
the first peak's time. The random control is the reciprocal of the
number of choices per row.

Each fraction averages the within-file fractions over 17 and nine
files respectively. Counts give unweighted wins across 327 and 112
rows or expected counts under random choice.

| Rule | May 20 | Wins | May 23 | Wins |
|---|---:|---:|---:|---:|
| Random | 0.20951 | 80.06 | 0.18369 | 19.23 |
| Earliest | 0.94152 | 303 | 0.85651 | 98 |
| Median detector energy | 0.99756 | 325 | 1.00000 | 112 |
| centre | 0.43263 | 168 | 0.24711 | 22 |
| peak | 0.99292 | 325 | 1.00000 | 112 |
| energy | 0.99893 | 326 | 0.97222 | 111 |
| crest | 0.46920 | 175 | 0.37761 | 41 |
| fourth | 0.53428 | 198 | 0.40577 | 44 |
| moment | 0.43989 | 160 | 0.20224 | 20 |
| variation | 0.98797 | 324 | 1.00000 | 112 |
| prior | 0.58641 | 208 | 0.44779 | 50 |
| next | 0.37671 | 150 | 0.19372 | 14 |
| asymmetry | 0.47054 | 152 | 0.39196 | 45 |
| difference | 0.23267 | 83 | 0.15115 | 15 |
| balance | 0.25040 | 104 | 0.14506 | 21 |
| sign | 0.20702 | 67 | 0.14000 | 22 |
| floor | 1.00000 | 327 | 0.94444 | 110 |
| spread | 0.60894 | 219 | 0.68420 | 77 |
| cosine | 0.33590 | 136 | 0.37690 | 37 |
| jumps | 0.68940 | 231 | 0.74900 | 86 |

The plan required strict superiority over all three controls on
both dates. Nothing could beat the 112/112 energy control on May 23.
Retire the 17 superiority claims. A tie on this panel gives no
basis for preferring either method elsewhere.

On May 20 the two rules beating the point controls were median
E and minimum E (floor). Minimum E won every time. Its gain over
detector energy was .00244 with a paired 95% file interval from
zero to .00594, falling to −.05556 on May 23 (−.16667 to zero).
For the primary fraction the gains were −.56494 and −.75289,
with intervals −.67916 to −.45191 and −.86234 to −.63002.
After dropping any one file the largest gains for the primary
fraction were −.53774 and −.73161.
The replay prints each file, minimum omission gain and intervals
for every contrast. Draw 9,999 paired file samples within each
day with replacement, seed 46972. Files may share encounters.
These intervals describe file composition. They cannot quantify
transfer to another date. No multiplicity correction.

## Can another peak fool the rules?

In sw140a_Coda_15, worksheet row 3, the median fraction at the
target peaks was .56019. A competing train beginning 974 samples
later reached .68713. On May 23, sw143a_Coda_1 row 2 gave .47001
versus .52179 beginning 1,301 samples later. Both rows had eight
choices. The energy control missed sw140b_Coda_25 row 20 and
sw140b_Coda_27 row 10. Neither a high energy nor a marked click
settles which part of a multipulse sound should define the onset.

Where a rival starts earlier, detector energy won 24/24 and 14/14.
The primary fraction won 12/24 and 0/14. Reject any row with a
16-bit rail in any used window of any train, including the samples
needed to compute the first differences. Detector energy then won
232/233 and 19/19, the fraction 134/233 and 8/19. The second day
misses the 30-call floor in that check.

Codex separately read the worksheets and integer PCM, used local
searches instead of the global detector, and rescored all 2,502
trains with direct sums. Every choice set and win agreed. The
detector itself and the human annotation process could both favour
high peaks. To decide which peak is direct requires independent
arrival evidence on synchronized recorders before measuring timing.
