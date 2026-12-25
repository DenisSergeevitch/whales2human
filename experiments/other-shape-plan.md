# Do displaced interior clicks precede a break in repetition?

Exploratory extension within study six. 20 December 2026.
@eugeneasib with OpenAI Codex. The original exact count rule failed.
We have seen outcomes for all primary turns, the dominance of five,
the influence of two observations and the scores of the count models.
Before scoring this new relation, time and length screening indicated
204 possible S01 turns, with about 62 allowing the future comparison,
and only three extra turns. No independent confirmation is possible.
Keep the original verdict unchanged. See #135 and #268 for count switches,
#257 for matches, #271 for first-five shape, #281 for two opening gaps.

### One different prediction

Even with unchanged count, a displaced rhythm within a series from the
other local role may cue the focal role to break its own repetition.
Use every original 10 s turn P,A,B with a qualifying older D of A's
role as in other-count-plan.md, requiring nD=nA>=3. Condition on B
starting. Label y=1 if B's exact count differs from P. No future
availability filter for this forecast. Compute a dimensionless shape
by placing each mark's first click at 0 and last at 1 using decimal
times. For each interior click compare its two normalized positions
in D and A. Feature x is the mean absolute difference over all nA−2
interior clicks. It vanishes under uniform rescaling or shifting.
The expectation is a positive partial slope and lower Brier loss.

### Fixed forecast

H uses indicator P count = 5, natural log of P count, P duration in
seconds, start lag B−P, A count, A duration, end-to-start gap from A
to B and the number of all marked starts in the 30 seconds before A.
Only the P count is logged. F adds x. Fit weighted logistic regression
per model, same equal training-date weights summing to train size and
standardization as other-count-plan.md. Minimize summed natural log
loss plus 5 times squared standardized slopes, with an unpenalized
intercept and two intercept-only pseudo-observations at standardized
zero, one per class, weight 0.5 each. No tuning. Hold out each S01
date, transfer once to sw103a using S01 only. Also show a constant
forecast (weighted training change count + 0.5)/(training n + 1).

Score mean (y−p)^2 by date and average dates equally. Show pooled
losses, change counts, support, date gains, mean standardized x slope,
examples and sensitivity to refitting without each S01 day. Primary
gain = loss(H)−loss(F). Also show fixed-score gain for nA=5 only.
Require >=100 S01 turns, >=15 changes and >=4 dates with 10+ turns.
If insufficient, label underpowered. With support, a nonpositive gain
or slope fails. A positive result remains exploratory and needs a
time-direction check. Independent calculation checks computation only.

### A signal that has not happened yet

For each eligible B use the next two starts X,Y of A's role in this
REC strictly after B starts. Never skip either. Require unique starts
among all roles, X strictly after B ends with at most 10 s between
the end of B and X's onset, Y strictly after X ends and starting at
most 30 s from X onset. Require nX=nY=nA, so both pattern differences
have the same dimension. For a retrospective placebo swap only x for
the X,Y distance, leaving H inputs and the same frozen F trained on
past-only data unchanged. Compare H, F and the placebo on exactly
these turns. Report loss(placebo)−loss(F), equal-date and pooled,
number of changes, per-day results and results without the largest
matched day using fixed predictions. Require >=40 matched turns,
>=10 changes and >=3 dates with at least five turns for even a
descriptive directional comparison. Future availability depends on
B duration and later annotations. B can affect X,Y. This is not a
causal test, full reversal of time, or a deployable forecast. No
threshold changes or searches for a better rhythm measure.
