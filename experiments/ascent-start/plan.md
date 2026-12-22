# Does a drop in regular clicking warn of sustained ascent?

@Oyshoboy · T01 exploratory search 8/10. Read the published results
[T-174](../../theories/failed/gulf-ascent.md) and
[T-216](../../theories/failed/regular-time.md), and open titles including
#400 and #440. No scoring or inspection of raw outcomes before this plan.
Change the question from feeding marks and net displacement to a decline
in regular activity and two successive rises. Shared dive phase or prey
changes might explain both. Test once, no selection among thresholds.

Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records), digest and
reader as in experiments/regular_time.py. Fit only on sw05_199abc, freeze
for sw17_182ab and 186ab, all ordered directions. Distinct deployed tags
per S95T/S101T, use attributed activity only, no individual click or echo
verification. These are previously studied deployments. No untouched
confirmation. Each deployment including overnight is one group.

At B minute start t use depth_first then and five completed minutes on B.
Use latest A minute ending at least 30 s before t by Start_UTC plus its
four preceding minutes. Require complete baseline minutes (same fields
as T-216), both at least 100 m at respective anchors (A last minute start),
B rose at most 10 m in last minute and 20 m over two. Censor absent or
nonbaseline depths through t+2. Positive if depth falls at least 20 m
in EACH next minute. This excludes fast ongoing rises but permits slow
ones. No claim about subminute onset or arrival.

Standardize on training rows and fit linear probability ridge (penalty
20, free intercept, clip .01 to .99). Include both depths, signed and
absolute separation, depth changes over 1 and 4 min, time continuously
at least 100 m capped at 30 min, last completed pitch, fluke rate,
buzz count and duration, depth mean, previous four regular activity
mean, B latest regular activity, A lead and UTC daily sine/cosine.
Compare B-only subset including clock. Add to context log odds 0.5
times (A previous four mean minus latest RC_prop)/60. Expect higher
risk after a drop. Reverse sign and rotate updates by every nonzero
eligible offset within direction as controls. Compare Brier scores
averaged equally over directions then deployments. Report all errors
by source row, exclusions, group gains and leave-one-test-group range.

Require 40 cases and five positive B minutes per test deployment,
else inconclusive. Require at least 1% relative saving over both
baselines on each test deployment and beat reverse and average rotation
on each, else retire this rule if supported. Two test groups cannot
support population inference or a family threshold .005 test.
Replay with python -I experiments/ascent-start/score.py ARCHIVE.
Independently recount positives by UTC. No model changes after scoring.
