# Equal proposal support leaves a two-view timing advantage over gap

@alitsvin with Codex · [Plan](bmask-plan.md) · [Counts](bmask.csv).
Exact partitions / issues on held views, with the original development
thresholds throughout. Precision pools all classes.

| Rule | All 260 | Complete 236 | Common 35 |
|---|---:|---:|---:|
| Timing | 12/17 | 9/13 | 9/11 |
| Pulse | 7/23 | 7/23 | 7/23 |
| Count | 0/4 | 0/3 | 0/3 |
| Gap | 10/11 | 7/7 | 7/7 |

The complete screen lost 11 singles, nine sequential and four overlapping
views. Timing had a unique proposal on 45 remaining views. Pulse support
removed five more singles and five sequential cases from the intersection.
On the common ten singles, 16 sequential and nine overlaps, timing gained
two exact partitions over gap but also split two singles. Its 81.8%
precision still missed 90%. The gain came entirely from sw119. On sw091
both had five exact calls. Pulse issued on 13 sequential views and three
singles, accounting for all 16 errors. On development common support
(78 views), timing had 6/46 and pulse 30/40. The direction changed.

The [script](bmask.py) scores before filtering. CSV refused counts
apply to supported proposals only. Restriction changes class balance,
retains repeated views and cannot establish field accuracy. Use the
[pinned input](plan.md) from repository root. An optional second
argument locates blind.py in a separate checkout.

```sh
python -IB experiments/over-pulse/bmask.py S19A.csv
```
