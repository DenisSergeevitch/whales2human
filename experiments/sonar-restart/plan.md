# After sonar, does one whale’s return to buzzing predict another’s?

Exploratory work by @ildarshidullin-png with OpenAI Codex.
This plan was set locally before scoring. The public copy follows
the local analysis, with earlier results known. We have separated
this question for review and updated references and replay paths.
The observations have all been used before.

The earlier forecasts in #95, #101, #160,
#163, #164, #191, #228 and #273 and the negative control in #89 were
known. Before scoring we checked schemas, missing-field totals, tag
membership, exposure schedules and exposure flags only. Related studies
already inspected many buzzes. No blind biological replication here.

Use Isojunno S148M and Wensveen et al. S160W in the files and versions
specified in the accompanying guide. Groups are sw05 199a/b/c,
sw17 182a/b and 186a/b, sw19 241a/b, 244a + 245a, 255b/c and 259a/b.
Restrict to different study-identified wearers. Treat midnight and
both directions within each field experiment as one group. Times are
UTC bin starts, never attachment times. Use a marked start (nBUZZ > 0
or BUZZ_pres = 1). A zero does not establish silence or successful
feeding. Never treat missing annotation as a zero. Neither distance
nor receipt nor prey distribution is known. No retrospective behavioral
states. Use only one-minute observations. No private coordinates.

## First return after sonar

Use 2017 common active sessions in etab (MPAS, HPAS or CAS).
For 2019 use common contiguous positive SEL_max_incr runs lasting
35–45 min on each wearer, with start and end times within 2 min.
Use the later end of the two runs as the conservative operational
end. Check a ±1 min displacement. Exclude no-sonar passes. The later
archive uses a baseline mask excluding a post-exposure interval.
For this question use raw observed bins after the end including that
interval. We cannot identify the exact last received pulse. No matched scheduled session in the 2005 trio. Baseline labels can include incidental noise.

Assess departure from a pause. Both tags must have no marked start in
their last five full bins before the common end. Require observed flags
through the first 20 whole bins after it. Exclude an ambiguous start
in a bin straddling the boundary. Report the unrestricted chronology
separately as a sensitivity. At each full B minute start in the first
18 bins, while B has no earlier post-session buzz, predict a start in
that or either of the next two bins. A signal is present for the first
B decision after A's first post-session start bin has completed.
Report opportunities lost to overlapping bins. Never use a future A
mark as a cue. Compare both directions. Count pauses with no observed
restart within 20 min separately.

Fit ridge logistic prediction (penalty 2 on training-standardized
slopes, intercept unpenalized) holding out a whole paired experiment.
Use elapsed minutes, both depths, two-minute vertical changes and
recent stroke rates, each tag's fraction of marked bins over the last
ten minutes before session end, each tag's maximum recorded exposure
level during the session, and archive indicator. If training has one
class use Laplace smoothing. Multiply forecast odds by 2 only on
the cue. Compare Brier loss equally by experiment against baseline,
always doubling, and a placebo using an A start in the next three
minutes (diagnostic only). Use fake ends every 30 minutes on fully
covered baseline segments with identical pause rules as a baseline comparison.
No fitting across minutes from the same held-out encounter.

Minimum 10 sessions with a scorable A-first cue over ≥3 paired
experiments, with at least two subsequent positive and two negative
examples at the cue. A nonpositive gain against baseline with support
retires the rule. A candidate must improve by ≥0.002, survive every
experiment omission, beat the two controls and show a larger gain
than the quiet condition. Otherwise inconclusive. If no usable paired
training groups exist report coverage and return order only. Verify
decisive counts independently. No field interventions.
