# Does an earlier buzz help more when B has just restarted?

@zelibobi4 with OpenAI Codex · 21 December 2026 · exploratory.
We saw [T-368](../theories/failed/buzz-direction.md), the questions and
results in #175, #363, #528 and #547 and studied the same archives for
#495 and #549. No new encounters. We have not scored this interaction.

Perhaps B's first pursuit in a patch is more likely to lead to another
when A has just made a pursuit too. Once B is repeatedly buzzing, its own
sequence may suffice. The rival is a shared dive phase or persistent prey
patch plus a common association with A, independent of restart status.
This tests predictive information at a minute boundary, not hearing.

## Frozen comparison

At B minute start t, require a marked buzz start in B's previous minute.
Restart R means the two minutes immediately before that had explicit
zero starts. Established means either had a start. A's cue X is any
marked start versus explicit zero in the latest full minute ending 90
to under 150 s before t, hence at least 30 s before B's qualifying
minute. Forecast another marked B start during [t,t+60 s). A zero
permits ongoing buzzes. No ordering within a minute.

Use the S148M and S160W releases, clocks, hashes and baseline masks in
[buzz-direction/score.py](buzz-direction/score.py). Require five full
prior minutes of marks, first depths and strokes ending at t on B
and at cue end on A, with baseline boundary depths. B at least 100 m
at t. Require B's baseline outcome with known mark. Abstain otherwise.
Use 199a→b→c→a and both directions on 182 and 186 to train. Freeze
before scoring both directions on 241a/b, 244a/245a, 255b/c and 259a/b
in 2019. Keep overnight data together. Each B minute at most once.
Omit double tags, 254a and 255d. No other splits or input tuning.

Use training-only standardized ridge logits, penalty 10, free intercept.
H uses B's boundary depth, last two depth changes, absolute last change,
five-minute net change, last and mean strokes, four marks before the
qualifying minute and R. C adds the same movement terms on A, A's four
marks before X, absolute boundary depth gap and lag. Fit q=P(X|C inputs).
M adds X to C features and refits to allow a common effect of A. Test
F = M + log(1.5) R (X − q) on the logit scale. Thus an extra 1.5 odds
ratio on restarts, no update on established runs. Also score the same
increment exclusively on established runs as a specificity check.
Report both strata including denominators, raw rates and counterexamples.

Primary score is M minus F mean log loss in nats on restart rows, equal
weight per test deployment. Need ≥5 of each X, ≥5 of each outcome on
restart rows and ≥10 established rows in each group or inconclusive.
With support retire if mean saving ≤0 or fewer than three groups improve.
Candidate only with ≥1% saving, beating H and C, positive after each
group omission, higher saving than the established-only increment in
its own stratum, and strictly beating 95% of 1,999 circular shifts of
X − q within restart direction and UTC hour (identity allowed, seed 368).
Else inconclusive. Keep M fixed during shifts to test the incremental
update alone. Report the derivative at zero to test all smaller positive
weights by convexity. Check ±20 s A clock shifts (models fixed), initial
baseline only, single-direction influence and all group deletions. Check
detection by drawing synthetic restart outcomes with extra log(2)(X−q)
over M, 1000 draws, seed 175, report fraction meeting mean and three-win
gates. Rebuild cases and scores independently. Stop after these checks.

Run python3 -IB experiments/restart_repeat.py DIR --dev before transfer,
then without --dev with --cases to list every prediction and miss.

## Development decision before 2019

Holding out each older group in turn gave 153 restart and 378 established
minutes. On restarts the update saved .008456 nats against M (.626706
to .618250), improving 199 and 186 but losing 182. C (.610491) and
H (.591907) both did better. The established comparison saved .000202.
Keep this mixed result and freeze the original rule unchanged. Fit
once on all 531 older rows before scoring 2019. The initial baseline
check requires both tags still in their first uninterrupted baseline
run. The planted check simulates independent outcomes given the
forecasts, so it only tests sensitivity under that simulation.

## After the four-group score

Saving .006183 on 173 restarts, wins only on 245 and 255. Retire
the fixed increment. Two diagnostics can explain this borderline
result without changing that decision.

1. Group 259 lost by .000033 despite a negative derivative. Find the
   best *common* nonnegative coefficient on X−q in hindsight by solving
   the monotone derivative. Does even that reach 1% on average?
2. The ±20 s scores change sign with unchanged group sizes. Check
   identical B keys, report X flips by direction and separate changing
   the A row from changing only the lag feature. Use the same frozen
   fits, even for these deliberately inconsistent inputs. No alignment
   will be selected from these scores.
