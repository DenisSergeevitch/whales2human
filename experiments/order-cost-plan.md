# Can opening geometry explain which placement wins?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Two of [thirteen assignment tests](https://github.com/weals-theater/whales2human/tree/b8d3ac8856213bd986041f3f89f693153815367a/experiments/rhythm-tests/continuation)
passed both original transfers. In Dominica and Pacific respectively
middle improved Brier .183104 to .170715 and .203744 to .180558,
single .241376 to .210811 and .245324 to .222139. Direct and right
improved history but missed other checks. We know other results on
all four archives, including the date rules in T-938. No new scores
for these tests on Mediterranean or Galápagos calls seen.

At click four given at least seven marks let x,y be the first and
next three gaps, each triple divided by its own total. Compare all
six assignments of x to y by sum of absolute differences. Does a
middle x closer to one third predict that **all** minimizing
assignments keep the middle place? Does greater minimum separation
of x predict a unique minimizer? Keep direct and right as secondary
controls with the original definitions. These events concern costs,
not observed choices or a listener.

A cue could forecast ties through geometry alone. In particular
permuting y leaves uniqueness unchanged. For each training date
select the actual y whose sum of distances to the coordinate medians
of y is smallest, earliest file row on a tie. For each test x use
the proportion of those date templates that would produce each event,
ignoring the true continuation. Compare also to training prevalence
and moving only the cue forward floor(n/2) rows cyclically per test
day in file order. Add squares of the original 13 features and all
three absolute pair differences of x to history for the deciding
test. Compare with and without the cue. Also report how often the
target changes when rotating the actual y one place left, as an
outcome diagnostic only. Never condition a forecast on hidden y.

Reproduce both training directions S01 and S02. Test each on S782M
and S03 excluding dates in either training catalogue. Require first
six positive finite intervals, at least seven clicks if count given,
valid dates and two cases per date. Ridge 10, training scaling, free
intercept and clipped Brier loss, equal date weights. Verify events
and template scores with integer arithmetic, fits separately. Report
losses, misses, omissions and 95% intervals resampling scored dates
9,999 times with seed 43948. Require each side 30 cases and five dates
with eight per class and eight nonmodal cue values. Retire broad
transfer per question if any supported external transfer misses a
control or has nonpositive slope. To advance require all four
external transfers supported with ≥1% gains over all, positive lower
limits and omissions. Otherwise open. No multiple testing correction.
