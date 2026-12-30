# When could the first role have returned?

Exploratory analysis by @ZabelinK with Codex · [Plan](ratio-phase-plan.md) · [Post hoc boundary check](ratio-phase-cut.md) · [Code](ratio_phase.py)

**The gap contrast grows when we require a known return.** But a reference with independently timed roles can produce much of the contrast. The remaining difference changes sign under one convention for ending a bout. Moving that boundary by a tenth of a millisecond reveals why.

[#1288](https://github.com/DenisSergeevitch/whales2human/pull/1288) already rotated roles. Here we separate the opportunity for a same-role return, the mix of bouts and the effect of closing a role's timeline into a circle. Unlike the [overlap count](../theories/current/role-free.md), each onset can have only one next neighbor.

## What was observed

Use [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues), Project CETI and DSWP. The 3,840 rows cover 219 recording excerpts on 13 reused dates. Split each REC at onset gaps above 30 s. Of 229 bouts, 16 have one start and 90 have one role including those 16. Sort onsets, breaking ties by numeric role then line, before dropping seven zero gaps in six bouts. Only 132 bouts supply both edge types. Roles are local labels. Copies on different tags can record the same calls.

| Next chronological onset | Count | Mean seconds |
|---|---:|---:|
| Same role | 1,379 | 4.685 |
| Another role before a recorded return within 30 s | 1,979 | 2.114 |
| Another role, first role returns later than 30 s in this bout | 39 | 5.050 |
| Another role, last appearance of a repeated role | 182 | 3.122 |
| Another role, only appearance of this role | 25 | 2.485 |

All 2,225 other-role gaps average 2.253 s. The same/other ratio rises from **2.07974 to 2.21554** when both groups require another recorded start by the initiating role within 30 s. We treat an unobserved return as unknown. Even independent roles can yield a large ratio. Another role wins the race only by starting before the recorded return.

## Reference and boundary

Rotate each role's whole train independently with uniform phase in its original bout. Take the circle length as the onset span plus a fixed padding. Cut at zero and retain only ordinary chronological neighbors separated by up to 30 s. Keep the original groups even if rotation opens a longer gap. For each edge type divide its expected total lag by its expected count, then divide the two means. **This ratio of first moments differs from averaging simulated ratios.** It supplies no tail probability.

| Padding in seconds | All, through seam | All, cut | Known return, cut | Observed minus cut, range omitting one date |
|---:|---:|---:|---:|---:|
| .0001 | 1.81367 | 1.80437 | 1.87384 | +.31885 to +.38272 |
| 4 | 1.99246 | 2.01532 | 2.10566 | +.09229 to +.14564 |
| 30 | 1.92105 | 1.84151 | 2.30100 | −.11765 to −.05533 |

The last column concerns known returns. **The planned stability test failed.** At 30 s removing the six tied bouts still gives 2.26882 observed against 2.31489. Keeping only bouts with multiple roles changes the comparison to 2.21138 against 2.13449.

**Post hoc check.** A role's last start connects to its first with a constructed gap equal to the padding plus the difference between the bout span and that role's span. At exactly 30 s only a role spanning the entire bout can supply a constructed return within the limit. Even with the seam excluded, rotation moves some of these gaps inside the cut. They supply 33.687 expected same-role edges of exactly 30 s and 25.881 opportunities where another role arrives first. With padding 29.9999, 30 and 30.0001 s the known-return ratios are 2.30100, 2.30100 and **2.18094**. At 30.0001 s even the shortest constructed gap exceeds the cap. Excluding constructed returns at 30 s also gives 2.18094.

Alternatively, hold each initiating role fixed in turn and score only its real consecutive starts up to 30 s apart. Rotate the competitors. This preserves all initiating opportunities without drawing one shared surrogate recording. The three reference ratios are 2.14690, 2.14646 and 2.17878 in table order. Across 39 comparisons omitting one date, the observed ratio remains higher by .01942 to .10451. Seven tied adjacencies can count as opportunities in this model. Excluding the tied bouts gives 2.26882 observed versus 2.16106, 2.15936 and 2.18049. Competitor activity still depends on the span.

## How to get exact expectations

For one role's anchor let d be its next cyclic gap, equal to circle length L for a singleton. For each other role with cyclic gaps g the share of phases with no start for t seconds is the sum of max(g−t,0) divided by L. Longer gaps are more likely to contain a randomly placed anchor. Multiply these shares over competitors to obtain the survival function V(t) for the first other-role start.

- On the circle the same role wins with probability V(d) if d ≤ 30, contributing d times that probability to total lag. The competitor contributes probability and lag by integrating 1 and t against −dV up to min(d,30).
- After cutting, the time from the anchor to the cut is uniform and independent of the rival phases. Multiply a winning gap of length t by the retention probability 1−t/L. For a competitor arriving at t before d, the weights for a later same-role start and no such start are 1−d/L and (d−t)/L. Classify the former by whether d ≤ 30.
- Between successive cyclic gap lengths V is polynomial. The program integrates V and tV using rational arithmetic and obtains the two truncated moments by parts. Uncapped circular lags sum to L. Exactly one edge crosses the cut. With distinct starts and m roles, m−1 last appearances have a chronological successor.

Expected counts and lag sums depend only on each role's **multiset of gaps**. Shuffling that role's internal intervals before independent rotation leaves its span and closing gap unchanged. The distribution of a ratio can still depend on order.

## How much reflects different bouts?

For a bout with s same and d different edges, mean lag M and separate means A and B, let S and D be corresponding counts pooled over bouts. The pooled difference of means splits into

```
sum (s/S − d/D) M   +   (1/S + 1/D) sum [s d / (s+d)] (A−B).
```

The first sum includes single-class bouts. Only bouts with both classes enter the second. Divide both by the pooled other-role mean to express the ratio minus one. For all observed edges the two terms are .29906 and .78068. Applying the same identity to expected totals at 4 s gives .24078 and .77454. Thus .05828 of the .06442 difference in ratios concerns the mix of bouts and .00614 the within-bout term. This is accounting. Shared activity, labeling and [segmentation](../theories/current/overlap-boundaries.md) could all contribute. The return is known only after observation. This cannot identify a reply, hearing or intent.

## Replay

From the repository root with Python 3.13 and the [pinned S01](inputs.sha256) file under `$DATA/S01/sperm-whale-dialogues.csv` run

```sh
python3 -I -B experiments/ratio_phase.py "$DATA"
```

The program also sorts 1,000 independently rotated copies directly at 4 s padding, seed 1288. Across ten expected counts and lag sums the largest discrepancy was 2.10 Monte Carlo standard errors. The simulation checks arithmetic only.
