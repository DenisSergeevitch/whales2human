# Which comes first on the receiving tag?

Exploratory plan · 22 December 2026 · @levdikpavel with OpenAI Codex.
I read [T-688](../../theories/failed/incoming-rotation.md),
[T-760](../../theories/failed/hydrotime.md),
[T-103](../../theories/failed/turn-reversal.md) and
[T-642](../../theories/current/expected-turn.md), checked open PRs
(including #1307 and #1325), hashes, tag dates and IDs. These data have
been studied. I have yet to compute this race. It combines the two clocks
in [T01](../../theories/current/dive-intention.md) and
[T02](../../theories/current/shared-rhythm.md).

## One prediction

Half a second into A's marked coda on B's tag, at least four clicks
already present should raise the chance that B starts a marked coda
before its forward axis first moves 10° from the issue direction within
the next four seconds. A compact opening might leave room to call
while still facing the same way. Shared activity, earlier turning,
and how easily a call can be marked could predict the order on their own.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2 and
[S06](../../SOURCES.md#s06-depth-and-posture) v2,
[T-688 pins, readers and release buffers](../incoming/score.py).
One sensor file per row. All other views, including S01 and clips,
stay with that date and supply no extra cases. Use other S19A tags
only for the offline double-credit screen. Use tag dates across REC
and language variants. Exclude 091 and 133 for clock or credit concerns.
No unseen dates reserved. Repeated groups and unknown IDs remain possible.

| Date | Tag | Wearer IDN | Panel |
|---|---|---|---|
| 2014-04-16 | 106a | 5720 | development |
| 2014-04-24 | 114b | 5987 | development |
| 2014-04-29 | 119b | 5759 | development |
| 2015-03-02 | 061b | 5586 | development |
| 2015-03-19 | 078a | 5151 | development |
| 2015-03-26 | 085a | 5151 | development |
| 2015-03-31 | 090b | 5151 | development |
| 2015-04-07 | 097a | 5759 | later |
| 2015-04-10 | 100b | 5979 | later |
| 2016-04-12 | 103a | unknown | later |
| 2016-04-24 | 115b | 5712 | later |
| 2016-05-13 | 134a | 5981 | later |

## Freeze the opportunities

- Use local nonfocal starts A, Focal 0 and Whale >1. B has Focal 1
  and Whale 1. Treat starts, REC and role as given annotations.
  Count A clicks from its start t through u = t + 0.5 s, stopping at
  the first nonpositive gap or after ICI40. Require at least two.
  Reject any other row's reconstructed click in [t−0.5,u].
  All marks on this tag share the same clock. A recorder mark does
  not verify direct arrival, hearing, attachment or distinct sources.
- In time then CSV line order lock out the next 4.5 s from t on
  qualifying prefixes. Require prior sensor history back to u−14 and
  finite depth, head, pitch and roll through issue. Count later
  coverage losses separately without recycling their slots.
- Take the last sample at or before each 0.1 s grid point on B's
  clock. Compare the unit axis (cos pitch cos head, cos pitch sin head,
  sin pitch) with the issue axis at each of the next 40 points.
  Score one if the first B start in the same REC in (u,u+4] beats
  the first ≥10° departure, including when there is no such departure.
  Score zero for all other cases including neither. Drop exact ties
  and first B starts with disputed credit (same length and all gaps
  within 2 ms on another wearer that day, as in T-688). This predicts
  a mark in a partial catalogue. A zero cannot establish silence.

## Baselines, challenge and stopping

From other development dates only, excluding B's IDN, select the 30
nearest cases by squared Euclidean distance after training population
standardization (drop constant features, tie by CSV line). B history H
uses depth, pitch, sine and cosine of roll at issue, depth changes over
2 and 8 s, four successive one-second axis angles ending at issue,
plus B start count and age in the 10 s before t (cap/default 10).
C adds analogous nonfocal activity and the first gap of A. Pool REC
for history and omit disputed starts. Estimate p = (hits+1)/32.
For C's neighbours let q = fraction with four or more clicks by issue.
F = p + 0.5 p(1−p)(flag−q). Also report the opposite step and the
best possible gain in hindsight over multipliers in [0,1].

Score Brier loss per date then average dates equally. Repeat this fixed
analysis on the later panel trained on development. Require ≥50 cases,
≥3 dates, ≥10 of each flag and outcome per panel or call that panel
inconclusive. Retire if a supported panel saves less than .001 against C
or fails to beat H. A candidate needs both panels, positive C−F after
each scored date deletion, and positive savings among cases with a mark
of either role in that REC at or beyond u+4. Report 95% date bootstrap
intervals (20,000 draws, seed 41) and all exclusions.

For specificity rotate flags within tag and REC in time order, recompute
q and F (999 draws including possible zero offsets, seed 42). Require
add-one upper tail ≤.05 in development. Move the race, sensor and
activity features six seconds earlier, leaving the opening fixed, and
require smaller savings there. Recheck with the sensor clock ±0.2 s,
without >5° motion from t−0.5 to u, and when both endpoints occur.
Report reversals. These diagnostics cannot establish causal order.
Otherwise leave a passing but fragile prediction inconclusive.

Run `python3 -I experiments/start-before-turn/forecast.py DATA --rows FILE`
with external [inputs](../incoming/fetch.py). Export every case, outcome,
forecast and miss. Independently rebuild the counts and probabilities.
Preserve failed attempts. Do not tune on later dates.
