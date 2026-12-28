# Does click timing predict movement conditional on the caller's prior motion?

26 December 2026 · @loglapa with Codex · 200 exploratory cycles

On the same three Dominica dates, [#3494](https://github.com/DenisSergeevitch/whales2human/pull/3494)
tested timing times listener movement. [T-2665](../theories/failed/paired-delay.md)
tested delayed following. Here a coordination cue should improve
a forecast using both animals' state over using either timing or
state alone. Compare five path shapes within each such interaction.
Restrict each correction to one learned amplitude so a model cannot
choose a different latency at every future second. See the
[listener guide](../theories/current/listener-summary.md).

## What could this study detect?

Earlier movement and timing scores known. No new interaction scores
seen. All simultaneous views including S01, annotations and excerpts
grouped by date. Fit on two dates, predict the third and rotate.
Repeated individuals may cross dates. Three signs give at best 1/8.
This checks transfer on reused records only. Before observed scoring
plant each model's own correction at unit amplitude on actual
predictors. Require its fitted correction to recover 80% within
1e-10 m and improve over persistence for supported models. Verify
held outcomes cannot change that fold's predictions. No tuning.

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
windows ending at t−100,t−50,t,t+50. Keep earliest eligible t then
t at least 50 ticks after last retained within B tag, ties by B line.
Verify histories cut at t. Record B starts in (t,t+50] separately.
Each window gives five successive one-second medians. Speed is last
minus first divided by four. Use v for speed ending t, u for t−50.
Positive down. Forecast future medians relative to the last median
at t. Persistence P at j=1…5 is jv. Residual Y is target minus P.

## Five timing measurements

Use B gaps in seconds. In order take five scalar features x.

1. Duration log(a+b+c+d), distinguishing total tempo.
2. Opening log(b/a), testing initial slowing.
3. Closing log(d/c), testing final slowing.
4. Balance log((b+c)/(a+d)), testing middle emphasis.
5. Unevenness (max gap − min gap) / sum of gaps, testing dispersion.

## Eight movement hypotheses

Add the A coverage check before thinning. On A end two complete
50-tick windows at s−50 and s, where s=floor(10 × (A start − 1 s)).
Use the same one-second medians and speed formula. This keeps
A history on the pre-call side under the annotation clock. Verify
truncation there. Call A's prior and recent speeds r and q. The last
median depth of A minus the last B history median is h. These are
asynchronous depths, not a distance between whales.

Use these m values in order. Direction is sign with sign(0)=0.
Each represents a different explanation of how a call may matter.

1. q, matching the caller's recent speed.
2. r, matching its earlier speed with a delay.
3. q−r, following its change in speed.
4. q−v, reducing a current speed mismatch.
5. r−v, reducing a lagged speed mismatch.
6. (q−r)−(v−u), adjusting a difference in speed changes.
7. sign(h), moving toward the caller's earlier depth.
8. sign(h) × abs(q−v), depth adjustment proportional to mismatch.

## Five paths and one common target

Path vectors f over seconds 1–5, in order, are

* Ramp (.2,.4,.6,.8,1), a steady change in travel rate.
* Early (.5,1,1,1,1), an early change that leaves a persistent offset.
* Late (0,0,0,.5,1), a delayed change.
* Pulse (.5,1,.5,0,0), temporary deviation followed by recovery.
* Return (0,0,.5,1,.5), a later deviation with partial recovery.

For each timing feature in order, for each m then for each path
(fastest index), fit z=xm with x as above using natural logs.
Cycle = 40(feature−1)+5(movement−1)+path, all indices one-based.
Weight dates equally, then calls equally within training date.
Amplitude b = .8 E[z (Y dot f)] / (E[z²] (f dot f)).
Predict P+b z f. Both signs allowed, learned off the test date.
Set b=0 for E[z²] ≤1e-12. Shrinkage follows #3494.

## Try to break every forecast

Score mean absolute depth error across five seconds per case,
then equally over calls within date then dates equally. Gain =
persistence error minus model error. Refit the same path with z
replaced separately by m alone, x alone, x times B speed v,
or m times x shifted forward one scored call within B tag (wrap).
Earlier control predicts the B window ending t from its preceding
two windows with A fixed, recomputing u,v,h. This includes the call
in the target. Report counts, exclusions, lines, times, histories,
features, coefficients, forecasts or their exact reconstruction,
errors, date and tag gains, wins/ties/losses, equal calls, means
omitting each test date without refitting and best/worst examples.

Rebuild and refit separately for A gaps, means in place of medians,
t ±5 ticks, s ±5 ticks, .10 s link tolerance, 100-tick spacing,
and shrinkage .5 and 1. Report membership changes and gains.
Use NumPy default_rng(3494) for 999 repetitions. Each repetition
draw one integer in [0,n) per sorted B tag, roll all five features
jointly within each tag, keep movements fixed, refit and take the
maximum gain across 200. Compare each observed gain to those maxima
with (1 + count ≥ observed − 1e-10)/1000. Rotations can disrupt
dive phase. This checks selection on this panel only.

Insufficient if any date has fewer than two calls or any training
fold has variance of x or E[z²] ≤1e-12. Otherwise retire unless
beating persistence, m alone, x alone and x times v. Candidate
requires ≥5% relative gain, beating shifted, above earlier gain,
positive each date, equal calls and every rerun, rotation fraction
≤.05. Otherwise inconclusive. Treat differences within 1e-10 as
ties. Independent arithmetic check. Replay with python3 -I
experiments/paired_coordination.py "$D". Confirm only on unused
paired dives with synchronized depth, continuous raw sound,
verified callers and arrivals.
