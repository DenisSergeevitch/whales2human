# Do feeding clicks mark where a second whale will slow down?

@9yocat-rgb with OpenAI Codex · exploratory plan before joining movements
to buzz locations. Follow [T01](../theories/current/dive-intention.md)
and [T-95](../theories/failed/shared-foraging.md). I read earlier scores,
including [#273](https://github.com/DenisSergeevitch/whales2human/pull/273),
[#300](https://github.com/DenisSergeevitch/whales2human/pull/300) and
[#331](https://github.com/DenisSergeevitch/whales2human/pull/331), checked
file hashes, columns, clocks, tag overlap, session and position availability.
The recordings are reused. I have not scored this prediction. Test **where**
A buzzed at fixed activity against B's **next minute of progress** during
a sustained rise or descent. Both could simply be slowing in a prey layer.

## Freeze the decision

- Use [S148M](../SOURCES.md#s148m-norwegian-minute-records) baseline,
  199a/b in 2005 and 182a/b and 186a/b in 2017, leaving each pair out
  once for development. Fit all three to predict four
  [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) baseline pairs in
  2019 once, 241a/b, 244a with 245a, 255b/c and 259a/b. Both directions
  and midnight crossings stay together. Use one pair per experiment
  (199a/b have a reported proximity sighting, 255d has a sensor failure).
  Exclude [double deployments](../theories/failed/two-tags.md). Use the
  teams' wearer marks, without claiming verified arrivals or hearing.
- At B's minute boundary t require depth d ≥100 m and two consecutive
  changes of ≥20 m each in the same direction. Call the last change v,
  positive down. Forecast sign(v) × (depth at t + 60 s minus d) in metres.
  A reversal gives negative progress. Require five complete prior B minutes
  and 20 complete A minutes ending at the last A boundary at least 60 s
  before t. Use recorded UTC, checked consecutive minutes and baseline
  through each cut. Require measured depth edges, prior stroke counts and
  explicit buzz start flags (nBUZZ > 0 or BUZZ_pres). No imputation.
  Require a finite next depth as follow-up only.
- Take A's midpoint between each minute's two depth readings as the
  depth proxy. Count it as near if in B's projected path from d to d + v,
  extended 50 m at each end for coarse sampling. Within each A motion
  class (up ≥20 m, down ≥20 m, other) expect the same fraction marked
  near as in that class overall. Let **s** be observed minus expected
  marked minutes near, divided by all near minutes. Abstain unless some
  class has both marks and zeros and visits both near and outside. Keep
  exact ties. This contrast lets A spend longer near the path without
  automatically increasing the cue.

## Predictions and challenges

Fit standardized ridge (sum of squares, penalty 20, free intercept,
training rows only, all covered transits before abstention). Use B depth,
direction, recent signed movement, strokes and buzzes. Add A depth and
movement, relative depth, strokes, lag, time spent and buzz counts by
motion class and expected near marks. **Subtract 10 × s metres** from this
context forecast. A half-point excess predicts 5 m less progress. Also
compare B alone and continuing |v|. Freeze exact columns in code before
any scores. Compare mean squared errors on the same supported minutes,
averaging within deployment pair then equally across pairs.

For transfer require ≥30 supported decisions, ≥10 distinct directional
runs of travel, ≥2 pairs with ≥5 decisions each, ≥5 of each sign of s.
Below that report insufficient support. With support retire this rule
on no mean gain, or if even the best common nonnegative multiplier of
s in hindsight cannot save 1% of context error. A candidate needs ≥1%
saved at 10, improvement on ≥3 pairs and over B alone and continuation,
positive gain after each pair deletion and excluding already slowing B
(|v| below previous speed). Require better than 95% of within-motion
circular reassignments of A's marks in the same histories. Otherwise
inconclusive. These shifts check specificity, without an independence
assumption for minutes. Check the first opportunity per run, depth at
minute start instead of midpoint and marking the deepest minutes first.

Run `python -I experiments/path_buzz.py "$D" --details` with the ledger
files in D, then add `--transfer` for 2019. Print exclusions, cases,
signed errors, changed forecasts, deployments and omission ranges.
Independently reconstruct the joins, weights and scores from both files.
Preserve failed checks and the first score. A different set of simultaneous
recordings with measured arrivals, range and prey depth would be needed
to distinguish shared foraging from a response.

## Before development scoring

[First plan](https://github.com/9yocat-rgb/whales2human/commit/3e0cbb971d075e62ad9d1b60c215613e45b83719)
· [T-375](https://github.com/DenisSergeevitch/whales2human/pull/375).
The [scorer](path_buzz.py) fixes the columns in `inputs`. Fit one row
per covered minute. A travel run is contiguous movement of ≥20 m per
minute in the same direction. Group by recipient and start of run.
For shifts, rotate each class's ordered flags by the same fraction of
its length rounded down. Integrate exactly over a common fraction
between zero and one across all windows. A label can move differently
in overlapping windows. This tests the placement within histories.
It is a reference distribution, not a population test.

Synthetic ascents, descents, a reversal, missing history and follow-up,
and poisoning future samples checked the cuts. No outcomes used.

## Development result and transfer decision

[Scorer fixed before scores](https://github.com/9yocat-rgb/whales2human/commit/d054cd1bb94f1b43fbec379ec027c4cb7d9b527a).
+6.436, −16.722 and −20.937 m² saved in 2005, July 1 and July 5.
Mean error 648.055315 → 658.462866 m² on 178 decisions in 70 runs,
87 helped and 91 hurt. First per run 500.953243 → 514.028110.
At minute starts 650.962500 → 656.175500 on 180. The 74 decisions
without prior slowing improved 619.559784 → 613.033098, but continuing
the last speed gave 502.544474. No primary rule or threshold changed.

Before transfer add two diagnostics. Continuation won on all three
development pairs. Apply the same adjustment directly to continuation
and B alone as a check on the weaker context model. Also check how often
a change of representative depth within each A minute could remove or
reverse the sign. Hold both endpoints fixed and let each minute take
any depth between them, independently. Score the unchanged midpoint
forecast separately where the sign is forced. This is a measurement
sensitivity on the same histories. It assumes no overshoot, and fits
no parameters. Neither check can promote a failed primary prediction.

The [planned checks](https://github.com/9yocat-rgb/whales2human/commit/9b5e6f41126231880532b5bd455e8f302bc719b4)
gave 533.975794 → 545.059087 for continuation, 553.640104 → 558.885098
for B alone and 486.910815 → 488.399026 for context on 131 fixed signs.
The [separate calculation](path_buzz_check.py) agreed on all 178 cases.
The 2019 [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) baseline
includes post-session minutes (paper p. 5), unlike the earlier session
filter. Before opening the transfer scores, add a final descriptive
check up to the first interruption of either 2019 baseline series.
Keep the original fit and thresholds.

## Result on 2019 and a hindsight bound

[Frozen revision](https://github.com/9yocat-rgb/whales2human/commit/1bf358d28026af6cc8ad109a2f8b66be8842a851).
909 scored, 207 runs, 399 positive and 504 negative cues, six ties.
Equal-pair MSE 918.464402 → 921.051379 m² against 857.231645 for B.
Two pairs improved. A common positive linear weight could save at most
1.647983 m² against 9.184644 required. Without prior slowing the small
development gain reversed, 846.762277 → 860.218308 on 474. First per
run 1184.431596 → 1180.472918. Retire the rule. All dates now used.

**Post hoc sensitivity, after seeing those scores.** Could the straight
line be too restrictive? Bound the saving on the same 909 cases by
allowing any nondecreasing function of s, zero at zero, subtracted
from the fixed context forecast. Use separate weighted isotonic fits
on the two sides. Report both sides and compare the optimum with
1% and with B alone. Verify with a second method. This gives the
curve access to every outcome. It is not a forecast and cannot change
the decision. Do not select or propose a replacement curve here.

[Bound specified after transfer](https://github.com/9yocat-rgb/whales2human/commit/1178a3daede4de4fe1063a9c42a4ceb9bb462f7a).
Savings of 10.465579 m² on deficits and 3.343802 on surpluses give
904.655021 m² combined. That clears 1% in hindsight but still trails
B alone. The linear cap does not extend to every monotone rule.

## Follow-up audit after scoring

The original mask stops at the decision. One training endpoint and
three scored 2019 endpoints have a finite depth but fall outside B's
baseline mask. Check the boundary by omitting those rows, refitting
both models on the remaining early transits and rescoring the other
2019 cases with the same adjustment. Report the resulting errors
alongside the frozen result. This uses a future flag, so it only
checks sensitivity to the three endpoints and the training row.

[Audit specified after scoring](https://github.com/9yocat-rgb/whales2human/commit/d6cf74f25f7f679968661e3940bd24ca1fdc20ba).
Using 602 training rows and 906 test cases gave 923.726059 → 926.233784 m²,
with 859.739449 for B alone. The conclusion stands. See the
[report](../theories/failed/path-buzz.md) and [replay](README.md#feeding-buzzes-and-vertical-progress).
