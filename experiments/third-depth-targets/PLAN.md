# Can a vertical step distinguish the caller from the other companion?

T-4229 · @Shetalin with OpenAI Codex · 2 January 2027 · exploratory methods check

**Retrospective public plan.** We knew [@a-sido's result](../../theories/failed/third-listener-depth.md) and had seen movement on these dates. All results of this check were known before this commit. We first specified the nominal comparison, a second mapping for C and a requirement that every clock combination allow opposite directions. After seeing those results we added the upper bound below. We then specified a fresh selection on the repaired labels. The final provenance check on the two added entries was descriptive. No holdout or new encounter.

## What could the score tell us?

A Focal coda attributed to tag A ends at time t. In T-4229, B is the third tagged whale whose next 60 s of vertical movement were scored. Call the remaining tag C. Keep the event and tag B fixed. Change only the depth used as the target from A's to C's at t. If B is above both or below both, a step towards the caller is also a step towards C. A shared dive or ascent could give that direction without a choice of companion. We expect few decisions that could separate these two directions.

Let a, b and c be the three depths at the end, b0 B's depth 60 s earlier, and y any future B depth 60 s later. With D(z) = copysign(1, z), the [original excess score](../third-listener-depth/score.py) for target depth x is

```
S(x) = D(x-b) (y-b) - D(x-b0) (b-b0).
```

Compare the two coefficients of (y-b), then the two subtracted terms. Agreement in both makes S(a) and S(c) identical for every y. A single disagreement defeats that identity in that case. Never evaluate y. Use only a mask to check future data availability. This is a retrospective screen for a possible comparison. It cannot test the presence or absence of a behavioral response.

## Files and clocks

Use the original [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag et al. and nine [S06](../../SOURCES.md#s06-depth-and-posture) v2 records from Jacobs et al. (DSWP), pinned by [SHA-256](../inputs.sha256). Repeat from scratch with both default repairs of [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) by @sergey-nechaev, using [mend.py](../s19a-rows/mend.py) with no options. No inferred silence from a missing annotation.

Each line gives A, B and C, seconds to add to A's local time to obtain B and its radius, seconds to add for C directly and via B, then C's margin. Use the printed constants as Python floats. [T-4229](../third-listener-depth/plan.md) supplies the six directions and B radii. Use its duplicate-screen clocks for C. On 2 March C's margin is the other B radius. On 19 and 31 March use the sum of the two B radii. The alternative route subtracts the other caller's mapping to the same B. The two routes need not agree. These are sensitivity ranges, without a probability model.

```
A     B     C       B      radius     C direct    C via B   margin
061b  061a  061c   4986       5      -3833.84    -3833.84       2
061b  061c  061a  -3833.84    2       4986        4986          5
078a  078b  078c  -1224.22    5      -2466.838   -2466.8344     6
078c  078b  078a   1242.6144  1       2466.838    2466.8344     6
090a  090c  090b  -4789       5      -1449.715   -1449         10
090b  090c  090a  -3340       5       1449.715    1449         10
```

061, 078 and 090 are 2, 19 and 31 March 2015 off Dominica. Tags have prefix sw in S19A and sw15_ in S06. Use [wear times](../behaviour-labels/deployments.csv) in seconds and [pressure repairs](../../tools/s06.py) below. From each prh10.mat read p and fs (10 Hz). Expand each listed fault by ten samples either side, clip at zero, interpolate linearly over good sample indices with constant ends, then retain the first 10 × cut samples where given. First sample at zero, last at (length−1)/10. Check times before rounding. Take the nearest sample with Python round(10 × time), ties to even. For 078c exclude times after 16346 s.

```
tag   on   off    cut    faulty sample indices, inclusive
061a   0   15109    -    0–12
061b   0   26738 26800   0–11
061c   0   21743 21860   -
078a   0   35538 35570   0–12, 39991
078b  642  18930    -    0–12, 35240–35276
078c   0   36143    -    -
090a   0   36851    -    -
090b   0   32423 32480   0–10
090c 1806  30124 30140   0–12
```

## Count decisions before comparing targets

1. Keep Focal 1 or 1.0 after stripping whitespace, n = int(float(nClicks)) ≥ 2 and positive intervals ICI1 through ICImin(n−1,40). End = TsTo plus finite positive Duration, otherwise plus the sum of those intervals. Reject a duplicate if another tag that day has an eligible Focal coda with equal n, each gap within 0.002 s and start within 2 s of the directly mapped start, boundaries included. Check both other tags.
2. Require both mapped start and end on B's record. Require on ≤ end < off on A and B. On each, require the full interval [end−90,end+60] on record, respecting the 078c exclusion. Require finite depths at whole seconds from ceil(end−30−1e−12) to floor(end+60+1e−12) inclusive, finite a and b each ≥5 m, |a−b| ≥10 m, and finite observations on B 60 s before and after the end. Verify the [published selection counts](../third-listener-depth/output.txt) for the original version.
3. One decision per row and route. Number rows from 2. Compare these keys across versions, distinguishing new rows, lost rows, changed end times, changed sample indices and changed classes. The first part retains a split row's number. Count dates and B tags separately. Repeated windows and split rows do not supply independent trials.
4. Classify C at the directly mapped end in order. Unavailable if outside record, wear or the 078c limit, or nonfinite. Otherwise flag c <5 m, then |c−b| <10 m. For the rest count equal and opposite signs and test score identity. Repeat the classification via B. Do not equate an unavailable C with agreement.
5. For each fixed decision hold A still. Include all B indices between the two endpoints (time minus radius, time plus radius), rounding **after** applying the offsets. For C use the earlier of the two times minus the margin through the later plus the margin. Include both rounded endpoints. A robust opposite direction must hold at every combination within valid, worn ranges. For an optimistic upper bound ask if **any** pair of finite recorded samples with b,c ≥5 has b−a ≥10 and c−b ≥10, or a−b ≥10 and b−c ≥10. Even drop wear, 078c and interval requirements for the shifted samples. Check every possible b against the largest and smallest eligible c. This permits independent changes for each decision. Never reselect or move A in this bound.
6. Ask whether ≥20 opposite cases span ≥3 dates and ≥3 B tags, adapting the parent study's coverage floor to this new question. Check the robust set and disjoint windows too. For each B take the earliest center and then the next strictly more than 1200 samples later, counting touching windows as overlapping. If the upper bound is zero, all those counts are zero. If any candidate exists, report it and withdraw the zero bound. Never use these counts to revise the parent study's movement statistic.
