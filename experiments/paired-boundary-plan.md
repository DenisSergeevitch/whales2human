# Can timing predict when B leaves its recent depth range?

26 December 2026 · @loglapa with Codex

On the three dates shared with [#3501](https://github.com/DenisSergeevitch/whales2human/pull/3501),
a small minimum distance to the projected path could coexist with a
large excursion. Instead test whether timing interacting with activity
reduces Brier loss for moving beyond the recent depth limits or crossing
the middle of that range, at each second. [T-2941](../theories/failed/paired-calibration.md)
tested reversal. Here B could keep descending and leave the range
without reversing. A rival explanation is that B was already headed
there. Include a speed projection and preceding boundary behavior.
See the [listener review](../theories/current/listener-summary.md).

## What could this study detect?

Exploratory. Previous scores and trajectories known. Freeze these 2,000
forecasts together before computing this panel. Hold out one date at
a time, keeping simultaneous tags, overlapping S01 views and excerpts
together. Fit on the other two, equally weighting dates then calls within
each. No other or uncertain dates. Animals may recur. Even three independent
favorable signs give only 1/8 one-sided. Check implementation first using
each predictor z below as a planted residual in all 20 columns. Require
the unclipped fitted correction to equal .8 z within 1e-10 where supported,
and changing held outcomes by +1000 to leave their predictions fixed.
This does not measure power for biological effects.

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

Use #3488 B eligibility with the extra A screen below. For gaps a,b,c,d require both
annotations agree on the four booleans b>a, d>c, b+c>a+d, b+d>a+c.
Issue t=floor(10 × (B end + 1 s)). Require complete 50-tick
windows ending at t−150,t−100,t−50,t,t+50. Keep earliest eligible t then
t at least 50 ticks after last retained within B tag, ties by B line.
Verify histories cut at t. Record B starts in (t,t+50] separately.
Each window gives five successive one-second medians. Speed is last
minus first divided by four. Use v for speed ending t, u for t−50.
Positive down.


Each window ending at k includes ticks k−49 through k. Require all
five B windows for the earlier control. Use [#3497](https://github.com/DenisSergeevitch/whales2human/pull/3497)
A coverage before thinning. Two complete 50-tick A windows end at
s−50 and s where s=floor(10 × (A start − 1 s)). Truncate to verify
histories there. Call earlier and recent A speeds r and q. Let h be
A final median minus B final history median, an asynchronous depth contrast.

## Frozen forecast family

In order, use B timing x from positive gaps a,b,c,d in seconds,
S=a+b+c+d. Natural log S (tempo), log(b/a), log(c/b), log(d/c)
(local slowing), log((b+c)/(a+d)) (middle emphasis),
log((c+d)/(a+b)) (late stretch), log((a+c)/(b+d)) (alternation),
(max−min)/S (spread), sum of absolute successive gap differences/S
(roughness), (abs(a−d)+abs(b−c))/S (mirror asymmetry).

Motion m is one of ten absolute values in order. Use q, r, q−r
(A activity), v, u, v−u (B activity), q−v, r−u, (q−r)−(v−u)
(mismatch) and h (depth contrast). Set z=x times m.

## Four boundary events, five horizons

For consecutive five-second windows U,V let lo=min(U), hi=max(U)
and mid=(lo+hi)/2. For each j=1…5 use the following binary events in
order. All compare the single median at j to the same fixed reference.

1. V[j] > hi (deeper).
2. V[j] < lo (shallower).
3. Either of the above (outside).
4. (V[j]−mid)(U[5]−mid) < 0 (opposite half, including beyond the range).

Ties at a boundary do not cross it. These are states at j, not first
passages. For a flat U the fourth event is false. Cycle number =
1+200i+20k+5l+w with zero-based timing, motion, event and horizon
indices. Let F be the window ending t+50, N at t and L at t−50.
Use y=events(N,F), H=events(L,N) and J=events(N,projection),
where projection[j]=N[5]+j v.

Predict P=.50 J + .25 H + .25 training mean(y), combining current
direction, prior outcomes and background rate. For training residuals
e=y−P use b=.8 E[z e]/E[z²] with the above training weights, zero for
E[z²] ≤1e-12. Both signs allowed. Predict clip(P+bz,0,1).
Compare separately refitted z=m, x, constant 1 and x times m with x
rolled forward one retained call within sorted B tag (wrap, chronological
order within tag). Also score H alone, J alone and training mean alone.
Earlier control moves B back 50 ticks recomputing H,J,y,v,u,h, holding A,
timing and membership fixed. Its target includes the call.

## Falsification and decision

Use date-balanced Brier score (mean squared probability error), gain =
P score minus model score. Rank by gain divided by P score.
Treat baseline error ≤1e-12 as unsupported with relative gain zero.
Using NumPy default_rng(3501), 999 times draw one integer in [0,n)
per sorted B tag. Jointly roll timing columns by those offsets, hold
movement fixed, refit, keep maximum relative gain over all 2,000.
Report (1 + count ≥ observed relative gain − 1e-10)/1000. This checks
selection under circular reassignment, which can disrupt dive phase.

Rebuild and refit separately for A gaps, means replacing medians,
t ±5 ticks, s ±5 ticks, .10 s clock tolerance, 100-tick spacing,
shrinkage .5 and 1. Report membership changes, absolute gains,
date/tag gains, equal-call and omitted-test-date means without refits,
wins/ties/losses, best/worst cases, all counts, exclusions, lines,
times, histories, predictors, coefficients and errors or exact reconstruction.

Insufficient for <2 calls on any date, unsupported baseline or any
training fold with variance(x) or E[z²] ≤1e-12. Else retire unless
beating P, H, J, training mean, constant correction, x alone and m alone.
Candidate requires ≥5% relative gain, beating shifted and exceeding
earlier absolute gain, positive each date, equal calls and every rerun,
rotation fraction ≤.05. Else inconclusive. Differences within 1e-10
tie. No tuning. Independent arithmetic replay. Confirm only on unused
paired dives with synchronized depth, continuous raw audio and verified
caller identity and arrivals.
