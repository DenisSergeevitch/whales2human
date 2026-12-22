# Can a moving sound delay flag a new search train?  ·  T02

Local plan, 21 December 2026, @eugeneasib with OpenAI Codex. Exploratory.
Read #292, #299, #312, #350, #385 and #401, data inventory, field methods
and old outcomes on these deployments before this plan. Neither encounter is
new. No new scores or chains inspected. #385 tested search ENDINGS after a
buzz. Test regular search ONSETS after regular search here. Norway's paired
tags have reconstructed positions separate from the response intervals.
The close Dominica coda data (#81, #297) do not supply such ranges.
This is a test of a proposed detector, not a language or intention test.

## One forecast, two overnight deployments

Use Isojunno et al. S299R Supplement_data.csv (6727f0d7…5587d),
sw17_182a/b and 186a/b. Take published S101T windows and S101C/S148M
clock corrections via #119 and #385. Milliseconds, origins 60953, 62236,
61431, 83338 seconds respectively. Check printed GMT seconds and no overlap.
Joint intervals [62236,108052), [83338,128792) s since first UTC midnight
(later of attachment and recording). Cut 30 s from both ends. Drop empty
and duplicate intervals before use. RC = marked regular clicks, BUZZ = fast
feeding series. Use both wearers irrespective of vessel focal status.
No identities inferred from rhythm. Use only starts in the cut interval.
No raw rows or locations in the branch.

At t on UTC multiples of 5 s after 120 s of joint history with t+5 inside,
B must be in an RC train for >=2 s, A's latest RC or BUZZ start <=120 s old.
Half-open train intervals. Outcome = a NEW marked B RC start in (t,t+5].
No mark means no marked outcome, never verified silence. Hold out a whole
deployment, train on the other, both directions together. Swap. No tuning.
The strongest rival is B's own foraging cycle and shared activity.
Assume onset labels and ongoing status are known. This is a retrospective
emulation, since tracks are smoothed and the annotations are offline.

For each A RC onset s, use its position and the latest B mark starting at
or before s, age <=120 s, irrespective of future B behavior. Use a 6371 km
sphere minus depth and the 3-D chord d. No future B location to predict
travel. No usable fix means no cue for ANY clock. Warn once per grid bin
if at least one s + d/1500 lies in (t-5,t]. Thus the response is measured
within 0–10 s of modeled arrival. No warning for a buzz. Raise probability
by .025 (cap at 1), a proposed practical increment. Compare on EXACTLY the
same windows to no warning, to emission (zero delay) and to fixed 30/38 s
by pair as in #385. Also compare 750 and 3000 m/s as deliberately false
speeds. Zero-delay uses the same onset labels including marks at t.

Fit logistic ridge with unpenalized intercept, penalty 5*sum(beta^2)/2
on training-standardized features (population SD, constant scale 1).
Own features: log(1+B age seconds), its square, B depth and pitch at
start, counts of B RC and BUZZ starts in (t-120,t], log(1+last interval
between B RC onsets, capped or missing at 120 s). Context adds the two
A counts, A latest age (log1p), A buzz flag, A initial depth, current
approach and active sonar indicators per #385. Replace missing depth or
pitch by training medians. Compare all warnings on the context baseline.
No full train lengths or click totals as predictors.

Use Brier gain (mean baseline squared probability error minus updated,
higher is better). Report direction, encounter and each hour omitted.
Require >=50 physical warnings and >=5 hits per deployment or call that
deployment underpowered. Retire the fixed positive update on a supported
loss or tie vs context on either deployment. A candidate must improve both,
beat emission, fixed and both false speeds on both, hold under each
hour deletion vs context and exceed the 95th percentile of 999 rotations
of the warning flags within B tag x UTC hour on eligible bins (seed
2112, random circular offsets including zero). Diagnostics, no population
p values. Otherwise inconclusive. Check 1400/1600 m/s, +/-2 s arrival
offset, no current approach/sonar, and A cues with >=5 detections at
<=5 Hz (retrospective only). Show if the data could distinguish clocks:
count disagreeing flags, and inject known improvements on the real grid
at +.025 and +.10 over context in independent Bernoulli simulations
(500 draws, seed 2113). These are sensitivity checks, never observations.

## Separate physical falsification

Order all RC starts on both tags. Take consecutive alternating A-B-A
triples with each positive gap <=90 s in the trimmed interval. No skipping,
both directions, count overlaps and missing geometry. Can BOTH replies
fit? Use the three endpoint positions for this audit only. At 1500 m/s
each leg must cover its chord by the next onset. Stress at 1600 m/s with
1 km error per endpoint and one unknown constant relative clock offset
in [-2,+2] s, opposite signs on the two legs. Also check the sum alone
at this speed and error: if the total A-to-A time is too short for both
legs, NO constant clock offset can save that proposed chain. Report a
larger 3 km per endpoint stress and a greedy disjoint recount. These are
assumptions, not bounds supplied by the archive. Exclusion only applies
to the specified marks and paths. Prior clicks, shared context, non-hearing
and timing errors remain possible. No viable chain demonstrates hearing.
