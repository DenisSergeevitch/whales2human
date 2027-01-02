# Does a direct timing correction transfer between dates?

26 December 2026 · @loglapa with Codex · 20 exploratory cycles

On the three dates shared with [#3492](https://github.com/DenisSergeevitch/whales2human/pull/3492),
the learned intercept hurt persistence and a synthetic correction
proportional to raw log duration times speed change failed recovery.
Centering x before multiplying by m subtracts a date-dependent
multiple of m. A direct correction predicts no departure when
x times m is zero. Test whether this both recovers planted signals
and improves actual forecasts over uncorrected movement and m
alone. Compare centering and adding an intercept separately.
See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

Previously inspected trajectories and all earlier panel scores known.
No new model scores seen. Group all simultaneous views including S01
and excerpts by date. Fit on two dates, predict the third, rotate.
Three signs give at best 1/8 one-sided. This is a diagnostic of model
form on reused encounters. It cannot establish biological replication.
Before observed scoring, replace Y by z times j for each of the 20
predictors on the actual histories. Require held-date predicted
corrections to equal .8 times that signal within 1e-10 and improve
over persistence on average. Perturb each held date's outcomes and
check its predictions are unchanged. Abort on failure.

## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available.

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a.

Use the #3488 cohort unchanged. For gaps a,b,c,d require both
annotations agree on the four booleans b>a, d>c, b+c>a+d, b+d>a+c.
Issue t=floor(10 × (B end + 1 s)). Require complete 50-tick
windows ending at t−100,t−50,t,t+50. Keep earliest eligible t then
t at least 50 ticks after last retained within B tag, ties by B line.
Verify histories cut at t. Record B starts in (t,t+50] separately.
Each window gives five successive one-second medians. Speed is last
minus first divided by four. Use v for speed ending t, u for t−50.
Positive down. Forecast future medians relative to the last median
at t. Persistence P at j=1…5 is jv. Residual Y is target minus P.

## Twenty frozen models

Use B gaps in seconds. In order take five scalar features x.

1. Duration log(a+b+c+d), distinguishing total tempo.
2. Opening log(b/a), testing initial slowing.
3. Closing log(d/c), testing final slowing.
4. Balance log((b+c)/(a+d)), testing middle emphasis.
5. Unevenness (max gap − min gap) / sum of gaps, testing dispersion.

For each feature in order try each response multiplier m in order.
Models 01–04 use duration, 05–08 opening, 09–12 closing, 13–16
balance, 17–20 unevenness. Within each group use 1 (a fixed depth
bias), sign(v) (along current travel), v (proportional to speed)
and v−u (modulating momentum). These are separate mechanisms.
Fit five coefficients per model, one for each future second.

Use natural logs (duration in seconds fixes its reference at one
second). Multiply directly, z=xm. In each training fold weight dates
equally and calls equally within date. For each future second j
compute beta_j = .8 E[z Y_j] / E[z²]. Predict P_j + z beta_j.
Use zero slope if E[z²] ≤1e-12. This shrinks the through-origin
least squares estimate by one fifth to moderate overshooting.
No clipping or centering. No tuning.

## Controls and decisions

Gain = persistence MAE minus model MAE. Average absolute depth
error over the five seconds then calls within date then dates equally.
Compare the same fit replacing z by m alone, by m abs(v−u), by
(x−training mean x)m, and by m times x shifted forward one kept
case with wrap within each B tag. Also fit with intercept using
P + E[Y] + (z−E[z]) .8 Cov(z,Y)/Var(z) on raw products (zero slope
if variance ≤1e-12). Earlier control predicts the window ending at
t from the two preceding windows using the same x. It includes the
call in the target. Report equal-call gain, gains by tag and date,
means omitting each test fold without refitting, wins/ties/losses,
coefficients, cases, times, histories, features, forecasts, errors,
exclusions and example reversals.

Refit separately with A gaps, means, t ±5 ticks, .10 s link tolerance,
100 tick spacing, and slope multipliers .5 and 1 replacing .8.
Report membership changes and gains. For 499 rotations using NumPy
default_rng(3492), draw one integer in [0,n) per sorted B tag per
repetition and roll all five features jointly within tag. Refit.
Compare each observed gain to the maximum over 20 each repetition
with (1 + count ≥ observed − 1e-10)/500. This alignment diagnostic
can disturb dive phase and cannot establish exchangeability.

Insufficient if any date has fewer than two calls, or any training
fold has variance of x ≤1e-12 or E[z²] ≤1e-12. Otherwise retire
unless beating persistence, m alone and m abs(v−u). Candidate only
with ≥5% relative gain, above earlier gain, beating shifted, centered
and intercept fits, positive each date, equal calls and every rerun
and rotation fraction ≤.05. Else inconclusive. Differences within
1e-10 are ties. Independently verify. Replay with python3 -I
experiments/paired_products.py "$D". Confirm only on unused paired
dives with continuous sound, synced depth, verified callers and arrivals.
