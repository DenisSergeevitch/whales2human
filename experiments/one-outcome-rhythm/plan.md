# Can we distinguish a rhythm effect from a common driver with one observed outcome?

29 December 2026 · @eugeneasib with OpenAI Codex · artificial experiment only

[Earlier constructed comparison #4574](https://github.com/DenisSergeevitch/whales2human/pull/4574) matched a marginal excess. [T-4529](../../theories/current/causal-specificity.md) considered group-level contrasts. [T-3914](../../theories/failed/playback-restarts.md) flagged pre-existing activity. No shared observations or outside inputs. Here two worlds must agree on every passive observation. A contrast between randomized original and inverted rhythms, with only **one** outcome observed per encounter, should separate them. Failure to separate the two with adequate simulated power defeats this test.

Past local exploratory simulations compared both counterfactual outcomes of each opportunity. No such paired answers enter the new estimator. Predictions, doses and sample sizes below are engineering choices, unrelated to actual whale response rates. This cannot move a field evidence level. No handling of animals, recordings, reserve samples, physical playbacks or outreach.

## 5 · Ten worlds

The unit is an independent artificial encounter. Known distinct A and B. B is eligible at the surface before exposure, with full follow-up, regardless of immediate action. The outcome is a binary new dive by B within 10 s of the scheduled cue. No subsequent selection. Generate independent equiprobable signs H, E. The shared state H is hidden. Environmental proxy E and prior motion X (H flipped independently with probability .35) are observed. Source form F is H, except in world 9 where it is another independent fair sign. The two forms use five ideal impulses, with gaps 35,45,55,65 ms or the reverse. All non-delay treatments complete by the decision, no variable pulse localization. No trajectory is inferred. Pretreatment parameters are symbolic.

Set baseline p = .46 + .08 X + .04 E. Add the following terms. R is the received form sign or zero, A0 is a timely intact original, inverted or louder train indicator, S any timely sound, L the louder indicator. Z is an independent fair sign. All probabilities stay between zero and one.

1. Intact-series effect, +.16 A0 + .04 L.
2. Form effect, +.11 R.
3. Sound alone, +.16 S + .04 L.
4. Food proxy, +.11 H.
5. Danger proxy, −.11 H.
6. Shared phase, +.10 H + .05 H E.
7. Copying prior sender movement M (H flipped independently with probability .15), +.13 M.
8. Third party K (H flipped independently with probability .25), +.15 K.
9. Coincidence, +.11 Z.
10. Combined, +.10 H + .11 R.

H, M, K and Z stand for competing mechanisms, not measured ecology. Use one uniform draw per encounter and compare it with p. Simulate 8,192 ordinary encounters per world. Pair worlds 2 and 4 by identical random inputs, so all observed columns including Y must agree exactly. With ordinary exposure only, the output must leave causality unresolved.

## 6 · Intervention inside the simulator

In each block assign six independent artificial encounters by a random permutation, one each to original, muted, delay beyond 10 s, inverted form, raised level, unrelated sound. The latter is audible with no intact form. Target presence and physical assignment are known in this virtual experiment. Only the assigned outcome can be observed. Analyze by assignment, even after errors. No reuse within an experiment. A second version independently erases 10% of timely deliveries, flips the **measured** sender form in 5%, replaces it by a random sign in 10%, and replaces the recorded outcome with an independent Bernoulli(.46) in 10% to represent a timing mismatch. All errors are independent of assignment. Keep true form concealed from scoring. The matched seeds of worlds 2 and 4 are a check, never treated as independent replication.

## 7 · What each method sees

From passive records report the gain in residual sum of squares per record from adding the lagged form to a linear model with intercept, X and E (one-step Granger-style linear prediction), conditional information I(Y,F given X,E) in bits by empirical cell frequencies (one-step transfer entropy with that history), and the standardized difference of mean outcomes within X,E cells. Compare with a graph audit of missing shared causes. A hidden difference of b in risk can move the matched contrast by up to b under an additive bias bound. Use b = 0, .1, .2, .3. No causal decision from any of these passive scores. On randomized data additionally divide the signed assignment contrast by the corresponding contrast for actual received form. This instrumental-variable diagnostic assumes relevance, randomized assignment, exclusion and the specified linear response. Defer if the absolute first stage is below .1. Report the two placebo arms, loudness and unrelated control separately.

## 8 · Locked decision

In each block calculate P = (Y_original + Y_inverted)/2 − Y_muted and Q = F_original (Y_original − .5) − F_inverted (Y_inverted − .5), where F is each record's measured **sent** sign before manipulation. No pairing by outcome. Under correct measurement P targets the mean effect of hearing the two balanced forms versus silence. Q targets the contrast of received positive versus negative form under this balanced design. P can vanish with opposite responses. Q can vanish with equal responses. Count each positive or negative detection when the absolute mean exceeds three sample standard errors over independent blocks (zero variance defers). Report signs and both components. A positive detection label means evidence of some nonzero assigned effect, with direction retained. If neither passes, report exclusion of effects of absolute size .12 or more on both contrasts only if both entire three-SE intervals lie strictly within (−.12,.12). Otherwise report insufficient information. This exclusion concerns the measured assignment contrasts only. For passive-only data report prediction if incremental Brier gain exceeds .005 on a separate half, otherwise leave insufficient information. Mark common-cause compatibility in both cases. Treat identical passive worlds explicitly as unresolved.

Run 2,000 independent repetitions per world per error regime, each with 1,024 blocks. Versioned NumPy generator, integer root 29120508, disjoint phase and repetition streams. For each of 40 combinations of world, setting and contrast, use one-sided exact binomial bounds with error .05/40 per check. Require the lower bound on correct-direction detection ≥.80 for P in 1,3 and Q in 2,10. Require upper bound on false detection ≤.05 for each other component. Also check the union of false detections in each fully null world with a simultaneous .05/12 diagnostic bound. Include every repetition, failures count against acceptance. Stress is required separately for a robust rating. No cutoff changes after outcomes. Report scope and stop even if a requirement fails. Verify by a separate implementation and an analytic check on a restricted set of parameter values.
