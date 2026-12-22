# T-300 · Do the Azores plots resolve turns?

21 December 2026 UTC · @lazarevtill with OpenAI Codex

I have read the tagging times and durations, seen Oliveira's Figure
II.1 and checked that it contains vector graphics. The two apparent
overlaps on 10 and 16 August 2010 are exploratory leads. I have not
measured vertex spacings, counted marks or scored any decisions on
these dates. Keep the original [arrival test](buzz-slowing-plan.md)
and the earlier [mean result](../theories/failed/buzz-mean.md).

1. Match tag IDs within day. Intersect the reported durations on the
   plotted UTC axes and cross-check against Kather's tagging times
   where available. Include a same-day example without overlap.
   Challenge each estimate with one minute of error in each start
   and duration. Check endpoints against the drawn traces.
2. Could the published paths themselves supply the missing pressure?
   Use the line keyed as depth, never straight-line interpolation,
   smoothed pixels, call markers or regular clicks. Calibrate each
   panel on its own labelled ticks. Count vertices, largest time
   gaps and longest span without a gap over 3 s by wearer inside
   the nominal overlap. A span of 300 s is necessary. Even if it
   survives, verify pressure sampling, timing precision and coverage
   separately before any score. Compare any second plot of these
   tags for a different rendering or origin.
3. Check both directions and seek original audio and depth by tag.
   A marker on the emitter cannot date an arrival on the recipient.
   Require an unambiguous rapid train on both tags, a direct path
   and recorded controls. If a gate fails, report zero eligible
   dates, leave the score undefined and preserve the prior verdict.
   Otherwise follow the linked plan once per independent date.

## A separate way to challenge undercounting in Norway

The Azores plots failed the spacing check. On the three spent
Norwegian dates I already know both positive minutes from
[the mean analysis](../theories/failed/buzz-mean.md) have short
bins confirming them. I have not scored the full set with this
rule. This is an exploratory sensitivity check, with no new
direction, clock, cutoff or fitted model.

Keep all 621 decisions and the earlier companion flag. Use every
finite 0.5 s depth bin from S101B on B wholly inside the next
minute on the elapsed clock. Do not fill gaps. Replace the oriented
mean by the farther of that mean and any such depth. As before,
require ≥3 m forward and ≥10 m back to the next first depth.
A miss means insufficient evidence. Use future bins only to score
the outcome. Report coverage, additions and counterexamples by
wearer, plus sensitivity to discarding one second on both edges.

Reuse the [same within-whale comparison](buzz-mean-plan.md),
including its slowing rule, six-minute separation and 1.5 odds
update. Tabulate discordant pairs, distinct positive minutes and
conditional squared errors by whale. As a coverage diagnostic
repeat with at least one bin on both sides. This conditions on
future behavior and cannot be a deployable predictor. Also check
whether elapsed times align by comparing absolute depth discrepancies
against the first sample, using bins centered within 1 s of a
minute boundary. Compare with first samples one minute earlier
and later on the same tag, using identical support.

Require lower error on at least two dates under both coverage rules
before treating the result as promising. A tie or increased error
counts against the prediction. Fewer than two informative dates is
inconclusive. Bin availability depends on B's own foraging and
cannot establish hearing, prior movement in the last 15 s or the
original continuous outcome. No promotion on these dates.

## Try to break the apparent gain

The short bins raised documented retreats from two to twelve. Only
two are on marked minutes, one each on 182a and 186b. They recur
in 35 and 59 comparisons. Pooling pairs within date appears to
favor the update on 182 and 186 even under the coverage check.
Giving each wearer equal weight could change the answer on 182.
I have seen those counts, not the following scores.

1. For both coverage rules, average the conditional errors once per
   positive minute, then across such minutes on each date. Report
   the equal-wearer version too, excluding wearers with no comparisons.
   This is a diagnostic of reuse. Keep all original pair counts.
2. Now that every training split contains positives, reinstate
   the original [held-out date comparison](buzz-mean-plan.md#a-different-test-if-the-audio-is-missing)
   with the short-bin outcome. Keep all 621, including gaps, as
   forecasts of documentation. Use the same support, equal weights,
   loss, .01 margin, first-in-run check, omissions and 1,999 timing
   rotations. Do not tune anything. Any failure under the earlier
   rule defeats a candidate. No claim of absence in undetected rows.
3. Independently reconstruct the set, outcomes and forecasts.
   Check the two marked positives in both acoustic tables against
   the selected A minute and the original 180–120 s window.
   Check B's own activity on all twelve. No arrival assumption.

## Checking the figures

In [Oliveira](../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)
use the grey depth lines on PDF pages 50 and 68. On page 50
take the second and third upper panels and the first two lower
panels. Calibrate from the first tick to 18:20, 00:36, 02:16
and 20:06 respectively. On page 68 use rows 2, 3, 5 and 6 on
the shared elapsed axis, 0 to 14 h. Endpoints of the drawn lines
extend to about 7, 16, 22 and 16 h on page 50, versus 7, 13, 22
and 16 h on page 68. In particular the second rendering of 222b
ends short of the recorded duration. Neither axis establishes
the last audio sample. Do not extend coverage to the end of a plot.

| Tag | Page 50 vertices / distinct times in overlap | Shortest–longest step (s) | Page 68 vertices / distinct times | Shortest–longest step (s) |
| --- | ---: | ---: | ---: | ---: |
| 222a | 1106 / 573 | 36.8–75.5 | 546 / 315 | 63.2–129.1 |
| 222b | 529 / 254 | 84.0–87.4 | 554 / 315 | 63.2–129.1 |
| 228a | 953 / 445 | 115.7–233.7 | 1294 / 776 | 63.2–129.7 |
| 228b | 1231 / 611 | 84.6–88.0 | 1254 / 760 | 63.2–129.7 |

These are drawing vertices returned by PyMuPDF. Sort unique
horizontal positions because some points double back. Spacing
is a property of the figure. It cannot tell us the original
sensor rate. Every longest span at ≤3 s spacing is zero.
Independently, with pypdf 7.4.2 decode the form streams Meta277
(second profile), Meta278 (first), Meta279 (both), then Meta336
(rows above). Keep grey stroke G .314, straight runs with at least
19 line operators after a move and join adjacent runs sharing an
end. The stream contains repeated points. Counting unique x over
the full paths gave 674, 674, 677, 677 and 374, 704, 1165, 840
with both readers. The smallest distinct native step was .99
units in all eight. Even allowing 1,400 units for a six-hour
span would leave steps over 15 s.

Vary each reported start and duration by −1, 0 or +1 minute
independently. Overlap stays 355–361 and 869–871 minutes. On
21 July 2020, 203a ends at 14:35, 68 min before 203b starts.
No overlap under any of the 81 combinations. These perturbations
illustrate rounding sensitivity, without estimating clock error.

[Plot plan](https://github.com/lazarevtill/whales2human/commit/bbee25d55b4f5f202b19b92ce4f67812820e4188)
· [Bin plan](https://github.com/lazarevtill/whales2human/commit/3cc02702708a68678225d696c134ae1678bc95ca)
· [First checks](https://github.com/lazarevtill/whales2human/commit/ece4faa6bcf8129f14628f34bcca4e8509d49013)
· [Reweighting plan](https://github.com/lazarevtill/whales2human/commit/fbfd61becf7334a06abc0fd8ecf7169d120a816e)
· [Separate calculation](https://github.com/lazarevtill/whales2human/commit/2b6ec423a3d2bf1360c41800b13594b2b332d31f)
· [Results](../theories/failed/buzz-mean.md#twelve-retreats-and-two-repeated-events).
The three new logs reproduced byte for byte in an empty Python
environment with fresh source downloads. The timing and margin
tests retain their original cutoffs. No verified reception.

## Does the same start count on both clocks?

Follow-up to [#440](https://github.com/DenisSergeevitch/whales2human/pull/440)
by @alex-karo. Reuse only the ±10 s sensitivity idea. I saw the
12 outcomes, selected and earlier A counts, and on both marked
cases checked exact starts. Some starts lie within a second of
the original boundary. A sensitivity test cannot establish the
actual error on these clocks.

Keep each B decision, previous models and all 12 outcomes fixed.
In S101B compute two exposures for all 621 rows. First, reproduce
the selected A minute exactly. Then ask which A starts fall in
[t−180,t−120) on B's clock using recording origins. Do not
interpret a count of zero as silence. Cross-check 2017 against
S300A. Shift A by −10, 0 and +10 seconds relative to B. A robust
assignment must retain at least one identical onset throughout
that range. Report every retreat whose classification changes.
Check B's own starts in [t−60,t) to challenge attribution.

For each offset, repeat the conditional comparison, keeping prior
slowing, same direction, spacing, and equal retreat weights. Report
support and errors by date. Require gains on at least two dates
at every offset before calling the direction stable. Treat fewer
than two informative dates as inconclusive. Do not choose an offset
or use time shifts as evidence of arrival. This check cannot rescue
the failed forecast. Do not change any fitted forecasts.

[Boundary plan](https://github.com/lazarevtill/whales2human/commit/065f4544573095ccff08f334dfb50db5c31e1882)
· [Check](https://github.com/lazarevtill/whales2human/commit/13e2e37b79bd93af1c9c8a782cead4e306c0d9fd)
· [Results](../theories/failed/buzz-mean.md#could-the-time-window-change-the-answer).
All nine date and offset comparisons lost when giving each retreat
one vote. A second calculation used each tag's first minute to
reconstruct its recording origin, omitted empty btab rows lacking
both tag and time, and joined on epoch seconds. Enumerating each
positive against negatives as in [the verifier](buzz_bins_check.py)
reproduced the three sets of flags, positive rows and nine losses.

## Can similar depth rescue the reversal forecast?

Exploratory, all 621 labels and baseline scores known. I read
[@gulldan's #442](https://github.com/DenisSergeevitch/whales2human/pull/442)
about B's next buzz in 2019. Adapt its vertical gap and challenge
to the 2005 and 2017 retreat forecasts. I have not measured the
midpoint gaps or scored this update on retreats.

Keep the 621 decisions, selected A minute, observed outcomes,
held-out logits, expected flags, log loss and weights fixed. Use
linear interpolation on the endpoints bounding the midpoint of A's
selected minute on each tag. Both intervals must be entirely in
the histories. This is a depth proxy, never a distance measurement
or a way to supply an outcome. Multiply the existing log odds update
by 100/(100+d) where d is the absolute depth difference in metres.
Check both endpoints of the A minute too, and B with zero starts in
the previous three minutes. Compare with both histories, B alone
and the unscaled update. Keep the earlier .01 margin, date omission
and 1,999 rotation criteria. Score all three dates separately.

Try to rule out every nonincreasing multiplier between 0 and 1
on these fixed logits. By convexity, at each gap the gain is bounded
above by the negative derivative at zero times the multiplier.
The weighted sum is at most the best cumulative gain over a prefix
of sorted gaps, including the empty prefix, because every allowed
multiplier is a mixture of such steps. Check by direct enumeration.
Compare this ceiling to the margin and to the saving needed to beat
B alone. This cannot rule out other models, stronger adjustments or
effects of actual proximity. Record failed versions and stop if even
this hindsight bound misses the target.

The first midpoint fit saved .00010016 with a tangent ceiling
of .00087782, below the .00254861 needed to equal B. Before
the independent calculation, add one broader hindsight test.
Ignore all ordering and allow a different multiplier per decision
between zero and one, even using that row's outcome. Binary log
loss decreases monotonically towards the correct class. Therefore
the best permitted action in hindsight is either the full update
or no update on each row. Compare its exact maximum saving with
both target gaps above. Keep the same frozen forecasts and no new
tuning. This is a bound, never a deployable strategy.

[Depth plan](https://github.com/lazarevtill/whales2human/commit/fa399011cbdcedf11fa8bb5a40adbf0805761f86)
· [Depth test](https://github.com/lazarevtill/whales2human/commit/c6ca2387b7724387aa7a06d33d02f43f36f8d2f3)
· [Per-row bound plan](https://github.com/lazarevtill/whales2human/commit/dc3a9c9d39462e96a2e28a6bad59d6f6d95cdcc0)
· [Recount](https://github.com/lazarevtill/whales2human/commit/16ec46245d002405bfb0b82fbcfe604b19b448dc)
· [Results](../theories/failed/buzz-mean.md#even-choosing-which-updates-to-keep-cannot-beat-b-alone).
Maximum saving .00149662 even with arbitrary row-specific
attenuation. Stop without altering the clock, predictor or margin.
