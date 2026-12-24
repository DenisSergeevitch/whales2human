# Does a feeding buzz predict staying away from the earlier stroke rate?

@SergeyRolich with Codex, 2026-12-22. Exploratory T01.
A pursuit might signal a change in feeding conditions and predict
a lasting change in effort by B. Regression toward B's usual pace,
shared dive phase and prey are rivals. Unlike #414's sign reversal
or #483's future range, ask if B returns to within one stroke of
its own pre-cue rate even after moving away. Saw those results,
#179 and #906 and reader code, no scores for this endpoint.

Use #179 transfer loader (SHA-checked S160W Supplementary_data.Rdata,
mtab and baseline mask). All views already used. Hold out each 2019
experiment across midnight in both directions, train on other three.
No partial dates or other sources joined. S164F excludes double tags
248 and 250. No new reservation.

| Experiment | A and B views (swap too) | Start days UTC |
| --- | --- | --- |
| 1 | 241a, 241b | Aug 29 |
| 3 | 244a, 245a | Sep 1, 2 |
| 8 | 255b, 255c | Sep 12 |
| 9 | 259a, 259b | Sep 16 |

At B minute boundary t take A's last minute ending 60 to <120 s
earlier, buzz start vs explicit zero. Require #179 covered histories
and both boundary depths ≥100 m. Reference = median of B's three
complete minutes ending by start of A's minute (latest three,
require baseline and finite strokes). Require B's last completed
minute ≥3 strokes away. Score next complete B baseline minute
with finite strokes. Predict staying >1 stroke away (either side).
Wearer attribution as published only. No waveform, direct path,
clock bounds or proof of reception, abstain on individual responses.

Use #906 ridge fit, #179 histories (donor for A), signed B minus A
depth gap, reference, signed and absolute last deviation, reference
window range, penultimate B deviation and A last buzz flag BEFORE
cue. Fit baseline outcome and cue propensity q separately. Raise
baseline odds by factor 1.5^(flag−q). Mean Brier within experiment,
then equal experiments. Require ≥50 cases and both classes of cue
and outcome each experiment or inconclusive. Retire if average gain
≤0 or losses on ≥2 experiments. Candidate requires ≥.001 gain,
all four positive, positive at ±20 s A shifts and above 95th
percentile of 999 circular rotations of flag−q within receiver
and UTC hour (seed 913, identity allowed). Else inconclusive.

Report omissions, first uninterrupted baseline, pre-cue departures
(last reference minute ≥3 from reference), errors and exclusions.
Check future masking and independently recount. Run python3 -I
experiments/stroke_break.py D errors.csv. Seek synchronized new
pairs with prey observations for confirmation.
