# Does a partner's pace add anything once the listener's movement is current?

25 December 2026 · @loglapa with Codex · exploratory audit

In [#2913](https://github.com/DenisSergeevitch/whales2human/pull/2913)
a step toward the apparent caller worked better than using short
spacing to choose when to step. But both forecasts stopped B's
history before the call. A might merely pull an outdated estimate
toward zero. Inspired by [#2897](https://github.com/DenisSergeevitch/whales2human/pull/2897),
ask if **after a linked five-click coda, moving the latest B forecast
toward the corresponding A helps more than shrinking it toward rest**.
If the pair is coordinating vertical travel, the particular A should
matter. See the [listener guide](../theories/current/listener-summary.md).

Use all [#2670](paired-context-plan.md) links, including sequence starts
and both directions. No position matching. This is a test of the
unconditional step suggested by #2913, with its spacing contrast
retained for diagnosis. Known outcomes on all three 2015 Dominica
dates including overlapping S01 and S19A views. No split, training,
reservation or independent confirmation. No new score seen.

## What could this study detect?

Even three favorable date signs give at best 1/8 one-sided, or 1/4
without one date. The cap bounds any mean gain over persistence by
10 cm. We can falsify the forecast ranking on known calls. We cannot
exclude an absent, rare or delayed response or establish a population
effect. Proceed only as a check of the forecast comparison.

## Frozen calculation

Use paired_context.py exactly for pins, repaired 10 Hz pressure masks,
links, ticks and five-second displacement (last minus first one-second
median depth in metres, positive down). A is credited as focal wearer
and B has the nonfocal mark. Retrospective linkage does not verify
caller, propagation, echoes, arrival order, hearing or sensor latency.
No causal claim. Use each local clock. At t = floor(10 × (B end + 1 s))
predict B displacement in ticks t+1 through t+50. Let c be B
displacement ending at t, a and b the displacements ending strictly
before each local start minus 0.8 s. Require complete windows for
each forecast, control and target. Report all losses. Freeze before
scoring, check truncating both histories at their cutoffs. Later B
starts in (t,t+50] are diagnostics only.

Define S(x,z) = x + clip(z−x,−.10,.10). Compare absolute error of
S(c,a) to c, S(c,0), S(c,b), b, S(b,a), and S(c,previous a)
using the cyclic previous eligible call by B start then line within
B tag (singleton maps to itself, retrospective diagnostic). Also
try S(c,a) only on short gaps and only otherwise, retaining c
elsewhere. Short follows #2670 predecessor on both clocks before
sensor screening. For the pre-call control shift c and a back
by t−jb+50 ticks where jb ends b, predict b instead of future B,
compare step to persistence. Shared phase and regression toward zero
are rivals.

Average equally by call within date then equally by date. Print every
case, forecasts, errors, counts and wins/ties/losses versus c,
date and omitted-date results and descriptive sign-flip tail for
gain (error of c minus step error). Report short and other separately.
Rerun with .05 m cap, means, t ±5 ticks (move c too), both pre-call
cutoffs ±5 ticks and 0.1 s link residual separately. Report membership
and gains. No tuning. Independent arithmetic check.

Require ≥5 cases per date on all three dates else insufficient.
Retire if step fails to beat c, zero pull or own-history pull.
Candidate only with ≥5% gain over c, positive gain each date and
rerun, gain exceeding pre-call gain, and lower error than rotated A
and stale step. Otherwise inconclusive. Confirm only on unused paired
dives with synchronized continuous audio and depth and verified
callers and arrivals. Run python3 -I experiments/paired_recent.py "$D".
