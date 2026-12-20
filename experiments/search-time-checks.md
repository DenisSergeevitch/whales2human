# T-127 decision log

[Plan](https://github.com/ormeilu/whales2human/commit/bcfa59faea8b6af37b2891423b07f96bfb81aca4)
· [PR #127](https://github.com/DenisSergeevitch/whales2human/pull/127).

## Before scoring either 2017 group

Development on 2005 only. All 586 marks had usable times. The 251
scored rows gave H 1.06149371, C 1.02043887 and F 1.08584651 in sample.
Every recipient lost. Opposite sign 1.02096823, 25,391/43,776 rotations
as good as F. A separate SQL join and QR fit agreed. The implementation
takes natural log duration in seconds, applies updates before clipping,
uses positive waits only and evaluates shifted joins with the original
fits. For a reuse tie check each tied deletion separately.

A rival explanation for the loss is the subtraction of B's last gap.
It may undo a good history forecast even if A's pace helps. Split the
fixed update around the mean transformed A gap on training trials:
add only 0.1 × (A − mean), or only 0.1 × (mean − B). Also ask whether
**any** weight from 0 to 1 could meet 2% in hindsight for the original
difference. Minimize the clipped quadratic separately per day by
checking the endpoints and interior minima between clipping points.
These are diagnostics, never replacement forecasts. Delete one UTC
hour of B ends at a time, keeping training fixed. No change to plan
criteria or exclusions.

## After both reserved scores

At [23fbdb5](https://github.com/ormeilu/whales2human/commit/23fbdb50946701ab215add66e1f5a278aa583d34)
the 2017 errors went from 2.55306639 to 2.75834081 on 58 cases and
1.94858395 to 1.96323553 on 84. Both groups are spent. Keep that failure.

Three post hoc checks on these same observations:

- The [audit method](https://doi.org/10.3389/fevo.2018.00200) can use later
  regular clicks to mark buzz ends. Refit H and C on the 2005 trials
  with B's **previous** duration, depth and speed. At B's current marked
  onset, keep the just-completed gap and A selection. Predict time to
  B's next marked onset, including the current buzz, still capped at 600.
  Apply the same update. This tests dependence on knowing B's current
  end and movement. Keep the paired sample fixed, including retrospective
  eligibility. It cannot certify live onset detection or filter latency.
- The earlier subset improved on both test days. Delete each A mark in
  turn there. The plan's parenthesis about prior pace was imprecise:
  B's previous **end** predates A's start, but the B gap closes after A.
- C beat H on both test days. Rotate A's duration, depth and velocity
  jointly over distinct used buzzes within tag, recompute depth distance
  and keep age fixed. Compare C to these decoys with the frozen fit.
  This checks alignment of A's attributes conditional on its timing.
  It cannot test the value of age itself or eliminate shared dive state.

The onset comparison also lost (1.56111 to 1.72984 and 1.32358 to
1.34876). The earlier subset changed sign on deleting one A per date.
Context rotations equalled or beat C in 123/168 and 19/306 cases.
All primary detail lines agreed byte for byte with the locked run.

Finally, inspecting quality fields after scoring showed that 57/58 and
78/84 test cases had classifications on all five marks. Only 24 and 4
had fine-filter flags on both current marks. Report a retrospective
restriction to the classified five-mark sets with forecasts fixed.
Never use class values as features or skip over excluded marks. The
fine subset is too small to resolve attribution.

On the classified subsets C to F was 1.04688 to 1.10672 (226 training
cases), 2.55324 to 2.75033 and 1.88156 to 1.90845. No threshold or
primary score changed. The [report](../theories/failed/search-time.md)
retains the failed rule and the counterexamples.

## Clock correction after review

The [review](https://github.com/DenisSergeevitch/whales2human/pull/127#pullrequestreview-6431590407)
flagged the clock discrepancy found by @Waland2 in
[#148](https://github.com/DenisSergeevitch/whales2human/pull/148).
The [original submission](https://github.com/ormeilu/whales2human/tree/1cf4e3d45ebdb714b52c82678a24ef795624d9fd)
used the printed attachment labels. Its ±10 s shifts did not cover
the 182a discrepancy. Both test dates have been seen.

Before recalculating the forecast, I checked all seven origins using
[the T-119 reader](buzz_clock_check.py) on S148M and S101B. Apply
−7200 seconds to all three 199 tags, −282 to 182a and +5 to 186b.
Leave 182b, 186a and the absolute experiment windows fixed. Reselect
from all marks, refit on 2005 and repeat every comparison unchanged.
Compare by B key and report both A keys, original and revised leads,
loss of eligibility and new entries. Check future cues at B start
and B end separately. Keep the original replay. This corrects the
time convention without reserving any new evidence.

The [corrected report](../theories/failed/search-time.md#recording-origins)
supersedes the attachment results above. Of 142 forecasts, 103 kept
the same A, 22 changed A and 17 were lost. Nine entered. Thirteen
old A ends were later than forecast time. Training was unchanged.
On July 1 error went from 2.04953054 to 2.16587545 (50 cases), on
July 5 from 1.95648492 to 1.97220127 (84). The earlier subsets now
lose on both days. One hour deletion reverses the July 5 loss.

A separate SQL join and QR fit matched all 385 corrected trials,
the rotation counts and all 151 rows in the [pair comparison](search-time-pairs.csv).
The old-clock detailed replay matched the original byte for byte.

## Can 20 forecasts use distinct marks?

No. In a post hoc check of the [corrected forecasts](../theories/failed/search-time.md#recording-origins),
I allowed each buzz to appear only once across all five roles, including
the outcome. Even the largest possible subsets have 14 of 50 trials on
July 1 and 15 of 84 on July 5. Both miss the [plan's](search-time-plan.md)
20 per date under this extra restriction. These are counts of disjoint
trials. They still share encounters.

To see how selection affects the score, scan each date by B end time
and keep a trial whenever none of its five keys has been used. Repeat
backwards, starting with an empty set. Keep the forecasts fixed and
average squared log errors equally across recipients as before.

| Date | Order | Trials by recipient a / b | Context C | Pace F |
| --- | --- | --- | --- | --- |
| July 1 | Forward | 6 / 8 | 0.87272 | 0.94907 |
| July 1 | Backward | 7 / 7 | 2.12862 | 2.19765 |
| July 5 | Forward | 11 / 3 | 1.46394 | 1.56598 |
| July 5 | Backward | 5 / 9 | 1.32933 | 1.29207 |

The July 5 comparison flips with scan order. Neither order has enough
cases for a verdict under the restriction. The original failure stands.

To reproduce the upper bound after [setup](README.md#time-to-the-next-buzz),
take the larger of two exhaustive branches at each step. Either skip
the first trial or keep it and remove every trial sharing a mark.

```sh
"$P" -I experiments/search_time.py "$D/feed1.zip" --test --details > "$D/trials.txt"
"$P" -I - "$D/trials.txt" <<'PY'
from functools import cache
from pathlib import Path
import sys

lines = Path(sys.argv[1]).read_text().splitlines()
for group in ("sw17_182", "sw17_186"):
    rows = [set(t[1:6]) for t in map(str.split, lines)
            if t and t[0] == "trial" and t[1].startswith(group)]
    overlap = [{j for j, b in enumerate(rows) if a & b} for a in rows]

    @cache
    def maximum(pool):
        if not pool:
            return 0
        i = min(pool)
        return max(maximum(pool - {i}), 1 + maximum(pool - overlap[i]))

    print(group, len(rows), maximum(frozenset(range(len(rows)))))
PY
```
