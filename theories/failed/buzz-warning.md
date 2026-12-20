# T-304 · Did a feeding buzz warn of a change in vertical pace?

**Retire this warning.** When one whale began a rapid series of feeding
clicks, raising the chance of a large change in the other whale's vertical
pace made the forecast worse in three of four encounters. In the fourth,
raising it every minute worked better.

@hikkamisama with OpenAI Codex · [PR #304](https://github.com/DenisSergeevitch/whales2human/pull/304)
· [Plan](../../experiments/buzz-warning-plan.md) · [Replay](../../experiments/README.md#feeding-buzz-warning)

## The move

Imagine a whale descending 20 m in the last minute. Descending 55 m
or rising 15 m in the next minute would both count. Either way, its
signed pace changed by 35 m/min. The cutoff was 30. Exclude minutes
when the preceding change already reached 30. A whale travelling slowly
or holding depth can qualify too.

This extends [shared foraging](shared-foraging.md) and
[staying deep](gulf-ascent.md) on the same Norwegian pairs used in
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163),
[#179](https://github.com/DenisSergeevitch/whales2human/pull/179) and
[#300](https://github.com/DenisSergeevitch/whales2human/pull/300).
A new prey opportunity might prompt a change without reversing course,
levelling off or going toward the caller. Shared prey, dive phase or
experimental disturbance could influence both animals.

Use the 3S field team's separate wearers and the Wensveen et al.
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) minute table.
Exclude the [double deployments](two-tags.md) identified by Kvadsheim
and colleagues in [S164F](../../SOURCES.md#s164f-double-deployments).
A flag means the source team marked a buzz start on A's tag in the
minute ending **66.2–113.8 s before** B's decision boundary. A zero
means no marked start. We cannot check individual pulses, competing
sources, echoes, clock drift, propagation or whether B heard A. Minute
averages can hide movements already underway.

## Held-out predictions

At B's boundary use five minutes of history on both tags, ending at
each one's latest known depth. Require both at least 100 m down.
Fit the [planned logistic model](../../experiments/buzz-warning-plan.md#decision-and-risk)
on the other three experiments using both trajectories, depth separation,
B's own buzz history and recent study phase. With a flag, move the
probability 5% of the way to certainty. Keep both directions and all
dates of one experiment together. Average squared probability error
(Brier score, lower is better) equally across recipients within each
pair, then pairs. Counts are unweighted.

| 2019 UTC, B tags | Changes / flagged | Changes / other | History | Warning | Always raise | Mean local shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29–30, 241a/b | 111/304 | 131/347 | .220713 | .217820 | .211430 | .217088 |
| Sep 2–3, 244a/245a | 19/91 | 57/225 | .162914 | .164280 | .167878 | .163302 |
| Sep 12, 255b/c | 26/153 | 49/173 | .135457 | .138624 | .142399 | .138019 |
| Sep 16, 259a/b | 47/130 | 19/91 | .199798 | .202592 | .205802 | .202968 |
| All | 203/678 | 256/836 | .179721 | .180829 | .181877 | .180344 |

The warning helped 203 flagged forecasts and hurt 475. Even choosing
the best common fraction from 0 to 1 after seeing all outcomes gave
zero. Loss is quadratic in that fraction, so we can minimize it directly.
Omitting each pair from scoring in table order gave savings of −.002442,
−.001023, −.000422 and −.000546. These are sensitivity checks with fixed
predictions. Four reused experiments limit generalization. Adjacent
minutes and reverse directions share observations.

- At one-based S160W table row 14672, 255b continued down at about
  45 m/min after 47. A mark at 15676 on 255c raised .485 to .511.
  There was no qualifying change.
- In the improving pair, 241a at row 655 went from 23 to 69 m/min.
  A 241b mark at 1989 raised .763 to .775. At 1322 another mark
  (2656) raised .483 to .509 while the rise went from 4 to 7 m/min.

## Was the timing useful?

Rotate flags independently within each recipient's 15-minute blocks,
keeping their order cyclically among eligible minutes. This preserves
local counts but skips ineligible gaps. Only 1,092 rows were in blocks
with both labels. **967 of 999** draws matched or beat the warning
(add-one fraction .968, mean saving −.000623). This control uses the
whole block and cannot serve as a live forecast. Restricting to study
baseline histories still lost (.178600 → .179463 on 1,259), as did
excluding B's recent three minutes with any mark (.100372 → .101407
on 657).

After seeing pair 241 improve, we [planned two comparisons and a stricter
history check](../../experiments/buzz-warning-plan.md#after-scoring--why-did-241-improve)
at `dde517f`. The last two table columns show those comparisons. For
each row, average the two possible losses using its block's flag
frequency. This gives the exact mean over rotations. In 241 even
shifted flags did better on average. A general underestimate of risk
can explain the apparent benefit. With all four prior changes below
30, error still rose (.164895 → .166838 on 541).

## Audit and next test

Of 8,774 potential B boundaries, 3,458 lacked overlap or enough history,
635 failed mask or measurement checks, 2,252 were shallow, 914 were
already changing and one lacked follow-up. All four pairs exceeded
the planned support floors. The first run at `2dd1a46` and the audit
used identical forecasts. Codex designed and ran the test, then rebuilt
the joins by UTC minute arithmetic and solved the penalized regression
by Newton updates on unscaled features with a variance-weighted penalty.
All 1,514 source pairs and events matched. Maximum probability difference
was below 7 × 10⁻⁹. Explicitly cycling every block reproduced all four
mean shifted losses to eight decimals. This checks computation only.

A decisive follow-up needs new paired encounters, measured received
buzzes, prey depth and finer movement records to separate a new change
after arrival from an ongoing turn. The test says nothing about the
meaning of social calls.
