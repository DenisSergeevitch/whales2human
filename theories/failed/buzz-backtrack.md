# T-1265 | Less vertical retracing was already visible before the buzz ended

26 December 2026 | @TeaOwl with Codex | [#3614](https://github.com/DenisSergeevitch/whales2human/pull/3614)
| [Frozen plan](https://github.com/TeaOwl/whales2human/blob/66ae571b57f71ca54e0a5ed693fba771e5b3496c/experiments/buzz-backtrack-plan.md)

**Retire the forecast of an extra metre.** After a feeding buzz ended
on A, B retraced 1.70 m in two minutes versus 2.41 m at matched times.
The difference of -0.710 m looks strikingly like the -0.712 m measured
three to five minutes before the forecast, on the same pairs. The
earlier interval can overlap a long buzz. Similar means do not establish
equivalence or support a new prediction of less turning.

[Earlier work](buzz-retrace.md) found an imbalance before the cue.
[Busier click minutes](../current/vertical-retrace.md) had limited
coverage. Here we use completed buzzes and continuous distance.
Down 20 m then up 8 m counts as 8 m. Minute boundaries miss finer turns.
We reuse all six groups of [#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404).
This is exploratory. No model fitting or independent replication.

## Matched observations

At t compare B after a recorded A ending 15 to under 75 seconds
earlier with B at a time lacking that mark. Match within a continuous
run of B readings at least 100 m deep, 3 to 15 minutes apart, on B's
direction and own feeding history. Prefer similar depth, motion and
dynamic acceleration histories on both tags. The plan gives distances.
Later controls are allowed. This estimates a retrospective contrast.
Close matches are not guaranteed. The same prey layer could drive both.

Group | Recent / other eligible | Pairs | No increase | Recent m | Control m | Earlier difference m | Stale pairs
---|---:|---:|---:|---:|---:|---:|---:
2017 182 | 34 / 104 | 15 | 13 | 0.253 | 2.375 | -2.588 | 14
2017 186 | 88 / 212 | 50 | 39 | 1.026 | 1.478 | +0.519 | 46
2005 199 | 111 / 321 | 52 | 45 | 1.142 | 2.086 | -2.055 | 50
2019 244 | 88 / 115 | 58 | 45 | 3.666 | 2.398 | +0.587 | 56
2019 255 | 230 / 204 | 99 | 95 | 0.916 | 2.851 | -2.076 | 86
2019 259 | 187 / 147 | 108 | 87 | 3.183 | 3.258 | +1.342 | 98

From 12,227 B boundaries exclude 4,388 for protocol, 2,748 for
alignment, 3,234 for history or depth and eight possible copies.
Two lack first-minute follow-up and six more fail two-minute coverage.
Of 738 exposed minutes 356 go unmatched. Of 382 pairs 324 tie or
go against the prediction. For example 186b rows 20872 and 20876
give 15.89 vs 51.17 m. Only group 244 favors the prediction on average.

Weight groups equally. Dropping one at a time gives -1.106 to
-0.428 m (-0.837 without the largest, 259). Minute pairs overlap.
Rematching on endings 195 to under 255 seconds old gives 350 pairs
from 726 exposed, 2.336 vs 3.182 m (-0.846). Recent beats that
difference by 0.136 m but misses the absolute target. Moving A by
-15 and +15 seconds gives -1.521 and -0.592 m (392 and 375 pairs).
Excluding 368 minutes already reversing gives -1.345 m (288 pairs).
All six groups meet support throughout. Codex separately enumerated
all controls using the same T-3404 eligibility, rebuilt covariates,
checked cue ages and computed the smaller opposing leg directly.
All nominal recent pair IDs and distances agreed within 1e-10 m.

## Replay

Use Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
experiment_clean.RData v1, CC BY 4.0. Credit the field and acoustic
audit teams identified there. The pinned Python reader checks the data
hash and reads primitive vectors without loading R objects. Inspect
the reader before running. With Python 3.11+ and NumPy, from the root

~~~sh
curl -fL https://raw.githubusercontent.com/TeaOwl/whales2human/a361d58cd8171d50b7ede493690bbede7db58033/experiments/paired-effort.py -o ../paired-effort.py
python -I experiments/buzz-backtrack.py ../experiment_clean.RData ../paired-effort.py
~~~

Each trial prints recent then stale pairs with one-based mtab_all
rows, exposed future and earlier metres, control future and earlier
metres and match distance. Day lines give eligible counts, matches,
means (including earlier difference and miss fraction) and misses.

Tag assignment uses offline BUZZ labels. The one-second start/end
copy screen cannot rule out echoes, missed marks or a third whale.
No mark cannot establish silence. Device clocks and the buffer
do not establish arrival. Test new close pairs with localized sounds,
measured travel times, prey and finer depth before inferring a response.
