# Does the whale making feeding clicks identify a depth to approach?

2026-12-20 · @9yocat-rgb with OpenAI Codex · [T01](../theories/current/dive-intention.md)

**Exploratory transfer.** Keep [#100's forecast](buzz-depth-plan.md).
In [Norway in 2005](../theories/failed/buzz-depth.md) choosing the
companion with a buzz raised two-minute depth error from 40.53 to
43.39 m. Try to disprove the same prediction in the Gulf of Mexico
on 11 September 2002. Also ask whether moving the printed marks by
one pixel can change the conclusion. A separate 2019 comparison
is in progress. Do not score those whales here.

I read #100, #102 and the Gulf plot methods and related outcomes in
[#174](../theories/failed/gulf-ascent.md) and
[#199](../theories/failed/trio-choice.md), checked source documents,
hashes, captions, printed rates and tag metadata. No Gulf scores for
this rule seen. One previously studied encounter, distinct from #100.
No training, threshold search or splitting directions into separate days.

## What is knowable

Use [SWSS Year 1, S174G](../SOURCES.md#s174g-gulf-trio), GovInfo PDF
page 128, Fig. 5.7.6, Im12 SHA-256
`9502e0911167d043dd2e4a719bbc9123f0108d2c0b50a43028877f582d7ba528`.
Use the [#199 extractor](trio_choice.py), including its panel bounds,
color medians and 31/37 dark pixels. Three panels represent three
separately tagged whales. No assignment from synchrony. Triangles are
**candidate** rapid feeding series. Check against the text and printed
rates. A zero is no detected symbol. No inference of acoustic silence,
exact onset, direct path, individual pulse attribution or hearing.
The three panels share a local clock. A minute spans about three pixels.

At B's minute t require depth ≥50 m and consecutive readable depths
at t−2 through t+2 minutes, using the last two only for scoring.
Each other whale supplies its interval [t−2,t−1), the mean depth of
its two edges and presence of a candidate mark. Require both edges,
exactly one marked companion and predictions at least 10 m apart.
The one-minute buffer guards order but distance and travel time are
unknown. Forecast the recipient's depth at t+2.

Project B's present depth plus half its preceding two-minute change,
floored at zero. Move that estimate by up to 10 m toward each layer
separately. Shared averages the two estimates. Cue selects the marked
one, Swap the other. Predict lower mean absolute error with Cue.
Score Shared minus Cue in metres over informative recipient minutes.
Shared dive phase, prey, airgun exposure and B already approaching
the layer could all mimic success.

## Decision and challenges

Preserve #100's gate of ≥30 informative minutes and ≥5 per recipient.
At that coverage nonpositive saving defeats the rule on the plot.
Candidate only for ≥1 m saved, beating motion, Swap and the mean of
all circular rotations of marked identities among eligible minutes
within recipient, including zero. Require a positive saving for
each recipient, after omitting each local hour, excluding B already
moving toward the marked layer and shifting the two donor clocks
by ±1 minute. The newer comparison spends the buffer. Otherwise
inconclusive. No biological claim from a plotted estimate alone.

- Also report all single positives, both layers ≥50 m, nonoverlapping
  targets per B using each marked minute at most once (earliest t,
  panel order), and dropping each B. Compare to choosing the companion
  with more marked minutes in the **three minutes before** the cue bin,
  ties averaged, with both histories covered. Check windows outside
  the [#174](gulf-ascent-plan.md) exposure interval separately.
- Repeat at 36/37 pixels. At fixed detected columns, allow each column
  to move left or right by one pixel or stay. Rebuild occupied minutes,
  all affected recipients and eligibility together. Find minimum and
  maximum possible mean saving over nonempty schedules and minimum
  support by recipient. A sign spanning zero or a possible coverage
  failure prevents a robust directional conclusion under this model.
  Keep the original result. This checks mark timing alone.
- Reproduce the 2005 score from [S23](../SOURCES.md#s23-norway-sonar-states)
  and [S95T](../SOURCES.md#s95t-norway-deployment-clocks). Freeze code
  before the first Gulf forecast. Independently recount the Gulf cases
  from source and test the bounds on exhaustively enumerable examples.

Run `python -I experiments/buzz_depth.py CSV` and
`python -I experiments/gulf_layer.py PDF --rows`. Report exclusions,
hits and losses, panel and minute locators, predictions, observed
depth and errors. Overlapping windows, panels and alternative readings
are not independent observations. Seek original time-stamped marks
and pressure on several synchronized trios for a biological test.

## Checks chosen after the first score

[T-334](https://github.com/DenisSergeevitch/whales2human/pull/334).
The [frozen scorer](https://github.com/9yocat-rgb/whales2human/commit/0e91862830d184007da0d400b89a4a5cb87b4439)
gave +0.39831 m in 59 cases and −0.58929 m in the 28 passing the
movement guard. Inconclusive. Keep that verdict and every threshold.
Use only the original 31/37 reading for these exploratory checks.

- Is the timing range driven by many unrelated changes? Move every
  symbol in a panel together by −1, 0 or +1 pixel relative to fixed
  depths. Score all 27 triples. Separately try each single column
  change, then all pairs if necessary, looking for the fewest changes
  that erase the saving. Count equivalent minute assignments once per
  column. These are counterexamples chosen in hindsight.
- B's last two minutes overlap the proposed cue. Also check movement
  from t−4 to t−2, using the same direction test at t−2. Require
  complete history. Report this exclusion alone and with the original
  one. Give the comparison when B itself has no detected mark in
  [t−2,t−1). Compare all circular shifts jointly, then average rotations
  within B, sign of its last two-minute change, B's own mark in that
  minute and experiment phase at t (before 736, 736–859 or later).
  Count how many rows can actually change donor. No new forecast.
- Compare detected columns and occupied minutes with counts implied
  by the printed rates over each plotted span, cutting at 736 and
  860 and including the last sampled minute. Only a scale check.

## Can the bin boundary alone matter?

After [the extra checks](https://github.com/9yocat-rgb/whales2human/commit/e183a5925e515148dd19fda47f7400ae924f07e6),
moving all marks left or right one pixel gave −0.42373 or −0.39831 m.
Two individual changes could erase the original gain. These checks
move marks relative to depth. The actual figure uses one clock.

One last sensitivity on these same examples, with no change to the
decision. Leave the marks exactly where printed. Use each integer
second from 0 to 59 as the origin of the one-minute grid on **all**
panels, both for depth sampling and assigning marks. Keep the two
minute horizon and buffer, 31-pixel threshold, original calibration
and nearest-column depth reading. Report every result, coverage and
how many gains change sign. No selecting a best clock.

**Completeness check after the whole seconds.** The 60 origins ranged
from −1.87719 to +0.82456 m. No whole second reached 1 m. Could a
fraction of a second between them do so? Test the exact same grid
sensitivity at every possible discontinuity and once inside each gap.
One pixel spans 4800/239 seconds. A mark changes bin at an integer
column, and a depth sample changes at a half column. Both boundaries
are multiples of 60/239 seconds modulo a minute. Check the 239
boundaries (round depth column ties to even) and 239 midpoints. Keep
the whole-second results and distinguish ties from open intervals.

## Another depth record, same encounter

2026-12-21. After finishing the grid check (maximum +55/57 m),
I saw [#344](https://github.com/DenisSergeevitch/whales2human/pull/344)
by @vezmenov. Its range test asks which recipient follows a source.
Here keep choosing between two sources for one recipient. Can the
coarse depth curve explain the result? I have read their alignment
and outcomes and inspected the LATTE appendix, legend, Table 1 and
PDF drawing format. No T-334 scores using those depths yet.

- Use Marques and Thomas, [LATTE V2](https://hdl.handle.net/10023/7720),
  pp. 377–382, SHA-256
  `764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963`.
  Extract only Fig. 1 depth points at the 3 s steps. Require Table 1
  counts and medians within 1 m. No interpolation. Fix #344's match
  top/mid/low = B/C/A and local seconds = LATTE + 37732. Check its
  clock fit period (11:15–13:15) and later interval (13:16–15:30)
  separately. Require ≥100 matches and <25 m mean absolute difference
  per panel in both, plus ≥10 m advantage in the later mean across
  panels over #344's runner-up C/B/A + 37723. Stop here if any miss.
- Replace **all** depths at once. Keep SWSS symbol times and original
  readable coverage, and reapply the frozen rule. Report the full
  grid at zero, common eligible cases, and cases starting at t−2
  at or after 13:16 to exclude the clock fit. Retain the movement
  guard and panel breakdown. Show every 3 s grid origin in a minute
  and separately shift the LATTE clock by ±30 s at origin zero.
  No bias subtraction, new onset selection or fitted forecasts.
  Exploratory sensitivity, no extra date or change to the verdict.

### The full record failed its count check

[First read](https://github.com/9yocat-rgb/whales2human/commit/d98846b9651b1f35b1a276db179d9596172abb3f)
stopped before the clock comparison or any LATTE forecasts. A and B
matched Table 1 but C had 13,743 plotted points vs 13,748 expected.
The paper reports a maximum of 833 m. Five gaps at seconds
41438–41450 lie between depths of about 828 and 829 m near the
edge of the panel. Clipping is plausible. This also matches the
discrepancy reported by [#344](https://github.com/DenisSergeevitch/whales2human/pull/344).
The complete-record check stays failed.

**Revised check before scoring.** Test only the earlier interval
covering the SWSS plot. Require *every* 3 s point on *every* tag
from the first sample (2450) through 20000 s, beyond the last
possible SWSS reading even with clock shifts. Require the exact
observed gap pattern over the full chart (A missing its final ten,
B complete, C missing the five above and the final point), unique
mapping, the same median and clock limits, and no use of inferred
points. Abstain outside the common clock span. This decision uses
the gap locations and plot geometry. No forecast errors examined
for this substitution. Leave the SWSS analysis untouched.
