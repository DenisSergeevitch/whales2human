# T-4277 · What a loudness cut does to a known mix of paces

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4277) ·
[Short account](../../theories/current/pace-loss.md)

**Full trains make up 55.49% of the retained mix at the recommended
cut, from equal planting.** Even preserving all donor and target
frequencies, shifting 4.67% of design mass between donor-level
combinations can erase the difference. This calculation conditions
on the measured yields.

## Replay

From the repository root with Python 3.12.14, NumPy 2.3.5 and SciPy
1.16.2. Supply your local path in place of `found.csv`.

```sh
python -I experiments/pace-loss/pace.py found.csv
python -I experiments/pace-loss/shift.py found.csv
python -I experiments/pace-loss/joint.py found.csv
```

All three verify [@lemonleks's table](https://github.com/lemonleks/whales2human/blob/5826d0035682f27d65318cf23b9fd482f9bb36df/experiments/whale-minutes/found.csv)
from [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270),
Git blob `70eb52a28c97acc112f5c9d93d14f6a95eee285d`, SHA-256
`d35dc3b7e2d525dd491daf484dfaddc26c6bace47f9aba18c7c728c94c310230`.
Use the original bytes. No download or execution of the tracker
is required. See the [tool and credits](../../tools/whale-minutes.md)
including @abarsegov for the track separation methods.
Recordings by the University of New Hampshire and JASCO Applied
Sciences via NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
([2020](https://doi.org/10.25921/0ysj-0c90)) and
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
([2025](https://doi.org/10.25921/3xxc-dy12)).
Archive citation requested. Derived input linked under its own
terms. No recordings, source rows or identifying allocations included.

## Reproduction on the same tracks

[First plan](https://github.com/weals-theater/whales2human/blob/38dcc8e3e1b1d94c34e884a9dc603277f1498718/experiments/pace-loss/plan.md) at 02:14:26 UTC. I knew the published
results, including [@abarsegov's check](https://github.com/DenisSergeevitch/whales2human/pull/4270#issuecomment-8136051814)
on the better of the two thinnings. Before scoring at 02:28:39
I also read its detail on the cut at **planted** 20 dB. Here we
keep both thinnings and study composition across six levels.

[pace.py](pace.py) reads all 1,760 rows. Each of 66 fast donors
has the full recording and each alternate thinning at eight target
levels, 6 through 20 dB in steps of two. Another 22 naturally slower
donors contribute intact versions only. Every cell is present once,
with the same background per donor. There are 87 distinct backgrounds
overall, one reused twice. The 66 fast donors all have distinct
background files. The reported reached levels equal their targets at
the table precision. Of 783 successes none lacks a screen variable.
All 977 failures lack measured loudness. They remain in denominators.

Give both thinnings weight 1/2 each. F and H are the fractions
retained among full and halved versions, respectively.
At 10–18 dB the found rates are 242/330 and 138.5/330 or 73.33%
and 41.97%. The gap is 31.36 points, paired donor bootstrap 25.91 to
36.82, matching #4270. On 84 occasions the full train was found
and both halves lost. Twice the full train was lost while a half
was found, matching @abarsegov. The script prints the per-level
results and donor intervals.

## Composition

All rows in this table use **10 through 20 dB**, giving each target
and donor equal weight. The pace screen requires 60 steady intervals,
0.5 ≤ uneven < 10 and fit ≥70. Cut is minimum measured `loud`.
The assigned pace is known from the design. S = F/(F+H) is the
selected full share under equal planting. Natural counts are from
the separate slower donors.

| Pace screen | Cut | Full of 396 | Half of 396 | F − H, points | S | Odds multiplier F/H | Natural of 132 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No | none | 306 | 194 | 28.28 | 61.20% | 1.577 | 80 |
| No | 18 | 181 | 136.5 | 11.24 | 57.01% | 1.326 | 56 |
| **No** | **20** | **96** | **77** | **4.80** | **55.49%** | **1.247** | **36** |
| No | 22 | 14 | 17 | −0.76 | 45.16% | 0.824 | 10 |
| Yes | none | 297 | 158 | 35.10 | 65.27% | 1.880 | 69 |
| Yes | 18 | 178 | 117.5 | 15.28 | 60.24% | 1.515 | 49 |
| Yes | 20 | 95 | 68 | 6.82 | 58.28% | 1.397 | 30 |
| Yes | 22 | 14 | 14.5 | −0.13 | 49.12% | 0.966 | 9 |

**Primary prediction met for this design.** S = 96/173, donor
bootstrap 51.47–59.83% with 20,000 defined draws. At least one
success came from 62 full donors and 54 thinned donors on 11 and 10
recorders. Omitting each recorder leaves 53.68–56.19%. Omitting
one donor or one background leaves 54.71–56.05%. Equal weight per
recorder gives 53.95%. The planned point threshold was 55% with
lower interval limit and all recorder omissions above 50%. The
22 dB reversal has fewer than 20 equivalents in each arm.

| Target dB | Full ≥20 | Half ≥20 | Full alone | Half alone | Both | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 0 | 0 | 0 | 0 | 0 | 132 |
| 12 | 1 | 1.5 | 0 | 1 | 2 | 129 |
| 14 | 4 | 2 | 6 | 2 | 2 | 122 |
| 16 | 9 | 5.5 | 10 | 3 | 8 | 111 |
| 18 | 20 | 17.5 | 16 | 11 | 24 | 81 |
| 20 | 62 | 50.5 | 24 | 1 | 100 | 7 |

First two columns of results count equivalents out of 66 per arm.
Last four count each full-versus-one-half comparison out of 132,
sharing the full observation. Below the cut lie the **targets** of
34/96 full and 26.5/77 halved successes. The multiplier 96/77 is
(306/194) × [(96/306)/(77/194)]. Thus the cut reduces the multiplier
by a factor 0.790 overall. At target 20 alone the factor is 1.065.
The program verifies this decomposition and prints the secondary
panels including 10–18 pooled.

### What changes with level frequencies?

With a common mix within the two arms, retained odds equal planted
odds times F/H. Given fixed donor weights, F and H are linear in
the level weights. Where H is positive the ratio is an average of
per-level ratios weighted by the retained half masses. A level with
F=H=0 alone has undefined composition. A vertex with F positive
and H zero permits an infinite multiplier. At cut 20 with no pace
screen, levels 12 and 14 attain multipliers 2/3 and 2, both from
very few successes. Thus a change in levels could generate up to
a threefold apparent odds contrast. For example, planted full odds
1/2 at level 14 and 1 at level 12 become 1 and 2/3 respectively.

Restrict each of the six weights to [1/12, 1/4]. A vertex has
three weights at 1/4 and the others at 1/12. Two interior weights
could move oppositely, and a single interior one is impossible
by the sum. A ratio on their convex hull is bounded by the
vertex ratios. All restricted half masses here are positive.

| Screen | Free multiplier range | Restricted range | Largest restricted odds contrast |
| --- | ---: | ---: | ---: |
| Found | 1.153–5.143 | 1.383–1.921 | 1.389 |
| Found and ≥20 | 0.667–2.000 | 1.200–1.326 | 1.105 |
| Pace | 1.362–10.667 | 1.630–2.352 | 1.443 |
| Pace and ≥20 | 0.667–2.000 | 1.343–1.434 | 1.067 |

For the primary comparison the high weights go to 10, 12, 18
for the minimum and 10, 14, 16 for the maximum. All attaining
vertices and other cuts print in the replay. A second calculation
rescales the weights so the denominator equals one, then solves
two linear programs. Artificial cases include zero yields,
infinite odds and a reversal.

## Reweighting after the primary result

[Follow-up plan](https://github.com/weals-theater/whales2human/blob/5daaa3e0049c79668ddbbc307372b672d9760448/experiments/pace-loss/shift-plan.md) at 02:30:07 UTC, calculation at 02:33:51.
Only the primary rule, equal planting in every cell. How much
probability mass must move to reach equal retained mass?

[shift.py](shift.py) gives each group its empirical mass and its
average retention difference. Move mass from the highest difference
to the lowest until a weight hits its bound. Continue in that
order. For any total mass moved, the greatest reduction comes from
taking the largest available differences first and adding to the
smallest first. Moving mass between crossing ranks can only waste
it. This proves minimality up to the first zero. A separate linear
program agrees. Under the bounded model each weight lies between
0.5 and 1.5 times its original value.

| Unit reweighted alone | Full ahead / half ahead / equal | Minimum total variation | Smallest F − H if bounded |
| --- | --- | ---: | ---: |
| Level | 4 / 1 / 1 | 1/2 | 1/36 |
| Donor | 19 / 11 / 36 | 5/66 | 1/396 |
| Recorder | 6 / 4 / 1 | 71/462 | 7/264 |
| Any donor-level cell | 34 / 13 / 349 | 19/792 | 1/792 |

Each equality has positive yield. For levels the attaining weights
are (1/6, 2/3, 1/6, 0, 0, 0) in increasing order and F + H = 4/99.
Even with different files, recorder-days may coincide. Linking
sources and backgrounds on shared recorder-days gives 59 connected
components, largest size three. The component bootstrap gives
51.43–60.11% from 20,000 defined draws. Omitting each component
gives 54.17–56.05%. The same whale or site could recur.

## Fixed margins

[Final plan](https://github.com/weals-theater/whales2human/blob/39d62369042441a1b0379dd7f31cf8843382ba86/experiments/pace-loss/joint-plan.md) at 02:36:03 UTC, calculation at 02:37:04,
after seeing the previous thresholds. Now all 66 donor totals and
all six level totals remain fixed. Let x be each new cell weight
in units of 1/396 and Δ = x − 1. Each row and column of Δ sums to
zero. Let d be twice full success minus the two half successes in
a cell. At d = −2, −1, 0, 1, 2 the numbers of cells are 5, 8, 349,
12, 22. We need Σ d Δ = −38 for equality.

**Moving mass.** Subtract each row's minimum from d, obtaining
g ≥ 0. This leaves Σ d Δ unchanged. The counts at g = 0, 1, 2, 3
are 308, 43, 44, 1. Only decreases can contribute to −Σ g Δ.
Each unit decreased contributes at most two, except at one cell
where it can contribute one extra. That cell can decrease by at
most one. Therefore 38 ≤ 2 × 396 × TV + 1 and **TV ≥ 37/792**.

**Limiting every change.** If |Δ| ≤ c, subtract the median
of each row from d. The sum of absolute deviations is 72. Thus
38 ≤ 72c and **c ≥ 19/36**. Without fixed margins, subtract a
common median instead. For initial weights w, relative changes
bounded by c ≤ 1 and fixed sum, the largest decrease of the weighted
mean of d is c times the mean absolute deviation from a weighted
median. The triangle inequality gives the upper bound. Increase
all weights below the median by relative amount c, decrease all
above by c and balance on ties. The median property guarantees
enough capacity. Here the unrestricted threshold is 38/74 = 19/37.

**Both fixed-margin bounds are attained.** [joint.py](joint.py)
sets x ≥ 0 with row sums six and column sums 66, and Σ dx ≤ 0.
For TV minimize the sum of nonnegative increments above one
then divide by 396. For the other problem minimize c bounding
both signs of Δ. The solver suggests primal and dual vectors.
The program reconstructs fractions and checks every constraint,
sign and objective equality exactly. It checks positive mass and
Σ dx = 0 at the optima. The verified solutions gave F + H = 29/66
and 769/1782 respectively. Other optima may give different yields.
As an additional arithmetic check after solving, the program
verifies the two lower bounds from row minima and medians above.
On a two-by-two example with d equal to 2 on the diagonal and
−1 elsewhere, the optimal distances are 1/6 and 1/3.

These bounds concern assigned paces and the empirical grid. They say
nothing about actual field mixtures, errors in estimating recovered
pace, identities, or how often natural trains were missed. The
22 slower donors are outside the paired design. Thinning and
recombining sound can change background and tracking behavior.
An independent calibration on known natural sources is still needed.
