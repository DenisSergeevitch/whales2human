# Does an uneven opening predict a less direct turn?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory · [T01](../../theories/current/dive-intention.md)

A whale turning out and back can finish where it pointed at the start.
[Turn size](../../theories/failed/recipient-turn.md) misses this.
[Total turning](../../theories/failed/cumulative-turn.md) also counts a
steady sweep. Predict the **difference**. Unlike [#103](../../theories/failed/turn-reversal.md)
there need be no turn underway and no left/right reversal. Unlike
[#688](../incoming/plan.md) compare incoming calls with one another.
Shared swimming activity could produce both uneven calls and irregular
movement. Repertoire, movement noise and annotation quality could also
track the situation. I have seen the earlier studies, including
[#874](../../theories/failed/rhythm-disruption.md), the annotation header,
wearer/date counts, file inventory and methods, but have not computed this
contrast. Open #567 studies bank and turn after fast calls, #1272 overlap.

## One opportunity

Use the [#688 files](../incoming/fetch.py) and its checked readers for
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2
and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) v2
([pins](../translator/sensors.sha256)). B is the focal tag wearer. Take A
as a different local voice only under S19A's retrospective Focal 0,
Whale > 1 label. At q = TsTo + 1 s on B, require first two stored gaps
g1,g2 each ≥15 ms and sum ≤1 s. Reject any other row's mark from 100 ms
before onset through q, summing all positive gap slots after its onset.
Greedily take starts ≥4 s apart on each tag, earliest then CSV line.
Count missing follow-up after scheduling. Never screen on later replies.

Require finite pressure, heading, pitch and roll from onset −15 s through q.
Use W02 release buffers from #688, floor seconds × file rate separately
at each tick. Check through onset +6 s for scoring. Use unit forward vectors
from heading and pitch at one-second intervals. For five consecutive vectors
let E = log(1 + sum of four step angles − angle from first to last), degrees.
Forecast E from q+1 to q+5. Expect **larger** E with greater imbalance
|g1−g2|/(g1+g2). Test placement of click two beyond total span.

History H uses depth, pitch, sine and cosine of roll at q, depth and pitch
changes over 2 and 8 s, eight preceding one-second angles, E on the two
successive four-second windows ending at q, count and age of most recent
marked start by role (wearer/other) in the 10 s before onset, age capped
and defaulted to 10, plus g1+g2. No full-call filter or later credit
matching in forecasts. Compare H with H plus imbalance and with repeating
the latest E. Fit each ridge on training rows only, population standardize,
omit constants, unpenalized intercept, penalty 10 on summed squared error.
No clipping. Score mean squared error within date then average dates equally.

## Grouping and attempts to disprove it

Use one view per date, the #688 split. Develop by predicting each date from
other development dates, excluding all matching focal wearer IDs. Freeze
before evaluating later dates once from development with the same exclusion.

| Panel | Recipient tags in date order |
| --- | --- |
| Development | 2014-04-16 106a, Apr 24 114b, Apr 29 119b, 2015-03-02 061b, Mar 19 078a, Mar 26 085a, Mar 31 090b |
| Later, previously studied | 2015-04-07 097a, Apr 10 100b, 2016-04-12 103a, Apr 24 115b, May 13 134a |

Bind every REC, alternate tag and S01 reannotation by date. Do not use
091 or 133 (timing or credit concerns), partial dates or other sources.
078a/085a/090b share 5151 and 119b/097a share 5759. Unknown 103a
cannot guarantee a new wearer. Alternate tags only audit credit.
No untouched encounters or claim about new individuals.

Require ≥4 development and ≥3 later dates each with ≥5 scored rows and
varying imbalance. Otherwise that panel is inconclusive. Score all nonempty
dates. Require ≥1% relative savings over H on development (a practical
target), positive slope fitted to all development, and positive savings
later. A miss on a supported panel retires this forecast. A candidate must
also beat repetition in both, stay positive on deleting each development
date and refitting, beat a backward control (move motion and prior starts
8 s earlier, same cues, target ends 2 s before onset), and beat at least
95% of 999 development rotations (add-one upper tail ≤.05, ties against).
Rotate imbalance within tag and REC in retained order, independent uniform
offsets including zero in sorted groups, NumPy default_rng(688), refit.
Report delete-date range and jackknife SE of absolute saving. Check timing
by shifting motion ±0.1 s, omit flagged 114b/119b/134a, and audit unique
two-tag links against displaced clocks per [#688](../incoming/audit.py).
These are stress tests. No raw paths, perception or absolute clock bounds
are available. Without independent source evidence report only an
annotation-to-motion prediction. Recount independently and show misses.

From the repo root with Python 3.11, NumPy 1.26.4, SciPy 1.16.2 and an
external directory D, run in order.

```sh
python3 -I experiments/incoming/fetch.py "$D"
python3 -I experiments/turn-excess/score.py "$D" --rows "$D/early.csv"
python3 -I experiments/turn-excess/score.py "$D" --later --rows "$D/later.csv"
```

Record source lines, both predictions, observations and all losses.
If the rule fails, seek independent synchronized pairs with direct arrivals
and both movement histories before trying another cue.
