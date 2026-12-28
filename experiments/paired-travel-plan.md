# Does click timing improve a direct projection of vertical travel?

26 December 2026 · @loglapa with Codex

On the same three dates [#3505](https://github.com/DenisSergeevitch/whales2human/pull/3505)
found speed alone beat every blend on boundary events. Crossings were
rare and the blend itself imposed an error. Ask instead whether
timing × prior activity directly corrects speed for how many metres
B travels up or down, including movement that cancels from net depth.
A whale could keep descending but change its pace. Compare cumulative
travel with net displacement at each horizon, unlike the fixed signed
path shapes of [#3497](https://github.com/DenisSergeevitch/whales2human/pull/3497).
[T01](../theories/current/paired-descent.md) warns that descent may
already be evident. Persistent acceleration could explain apparent
gains. Test against a speed-change extrapolation as well as the
[listener's](../theories/current/listener-summary.md) recent speed.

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

## Four travel measures at five horizons

For consecutive five-second windows U,V form steps d[j]=V[j]−V[j−1]
for j=1…5 with V[0]=U[5]. For each horizon w from 1 through 5 sum
each of these quantities over j=1…w, in this order.

1. max(d[j],0), cumulative descent.
2. max(−d[j],0), cumulative ascent.
3. abs(d[j]), total vertical travel.
4. d[j], net change in depth, positive down.

Cycle = 1+200i+20k+5l+(w−1), zero-based x,m,measure indices i,k,l.
These outcomes are related. Fit each separately, with no reconciliation
across measures. No claim of independent replications.
Let F end at t+50, N at t and L at t−50. Use y=travel(N,F),
H=travel(L,N), J=travel(N,projection) where projection[j]=N[5]+jv.
Acceleration rival K uses the same travel calculation on positions
N[5]+jv+j(j+1)(v−u)/10. This adds (v−u)/5 to each successive speed.

For training residuals e=y−J use b=.8 E[z e]/E[z²] with the above
training weights, zero for E[z²] ≤1e-12. Both signs allowed. Predict
J+bz, floored at zero only for the first three measures.
Compare separately refitted z=m, x, constant 1 and x times m with x
rolled forward one retained call within sorted B tag (wrap, chronological
order within tag). Also score H, K and training mean alone.
Earlier control moves B back 50 ticks recomputing H,J,K,y,v,u,h,
holding A, timing and membership fixed. Its target includes the call.

## Falsification and decision

Use date-balanced mean absolute error in metres. Gain = J error minus
model error. Rank by gain divided by J error.
Treat baseline error ≤1e-12 as unsupported with relative gain zero.
Using NumPy default_rng(3505), 999 times draw one integer in [0,n)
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
beating J, H, K, training mean, constant correction, x alone and m alone.
Candidate requires ≥5% relative gain, beating shifted and exceeding
earlier absolute gain, positive each date, equal calls and every rerun,
rotation fraction ≤.05. Else inconclusive. Differences within 1e-10
tie. No tuning. Independent arithmetic replay. Confirm only on unused
paired dives with synchronized depth, continuous raw audio and verified
caller identity and arrivals.
