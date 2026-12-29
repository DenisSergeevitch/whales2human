# Which labels must we check before saying B waited?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit

[The closest test](../../theories/current/pause-summary.md#what-is-open) blamed B in 76% of simulations with 4% wrong labels when A alone kept time. We share no whale events with it or [T-901](../../theories/failed/who-adjusts.md), reuse all ten cage pairs of [T-2843](../../theories/failed/marmoset-call-again.md) and [T-3566](../../theories/failed/finish-clock.md) (including the together setting of [T-2627](../../theories/current/known-callers.md)), and ask whether checking A alone removes false delays when mistakes persist from cue to return. A genuine planted delay should remain after that check. This tests a new, simple matched comparison, not the unpublished beat-clock classifier.

[T-1232](../../theories/current/wrong-labels.md) noted runs of possible wrong labels. [T-1315](../../theories/current/hidden-beat.md) tested whether such calls fit B's rhythm. Here the danger is that one run both creates a cue and hides the next start. We predict excess false decisions with runs but not independent errors, at the same marginal error. We also try to defeat the check with A's private information about an impending return. No progress check, biological effect or species transfer is at stake.

## Fixed timing templates

Use Landman et al. (2020) [S2627C](../../SOURCES.md#s2627c-marmosets-in-one-cage), [MIT extract by @NikitaZhidkov](../marmoset-call-again/cage-kinds-LICENSE.txt) of recordings with animal-worn recorders. Verify compressed SHA-256 of [cage-kinds.csv.gz](../marmoset-call-again/cage-kinds.csv.gz) as 8451a78dee4c176cc022f2b9c8e83aaeaecde6768a4ecfe10f15dd598dd7338d. Already seen the above studies' summaries, format, digest and source documentation. No scores for this test seen. No known-fault entry. All views are development, no fit or reserved sample. Dates and joins of concatenated recordings unknown. Keep all settings (together, 1-out and 2-out), both directions and all calls grouped by cage pair 1–10. No reuse across splits.

Templates are **copies**. Each animal in turn supplies all B starts and ends, regardless of type. Its mate supplies past activity counts only. There is no live second caller in a copy. A is a synthetic end marker coincident with B's end, standing for an overlapping call ending at the decision time. Zero offset, no propagation delay, two perfectly separable marks before error. This deliberately hard case lets the same end be credited to A by mistake. We know the role by construction, regardless of original assignment. The reported 87% agreement between recording systems does not calibrate errors here. We have no waveform, path, movement, hearing or continuous coverage claim. A missing mark means only no listed start.

Use decimal seconds per pair and setting. For each B consider each call end t, sorted by end then CSV order. Apply these exclusions in order.

1. Outside [first pooled onset + 10, last pooled onset − 2] (fixed retrospective margins).
2. Another B call spans t (start ≤ t < end). No response can already be in progress.
3. At or within 2 s after the last retained end, or the candidate began at or before that end + 2. This keeps future marks out of later anchors. Only compare with the last retained end. No restriction for the first.

At t classify history by whether **another** B start occurred in (t−10,t] and whether any mate start did. Treat history as separately verified. Within pair, setting, B and these two flags, match consecutive retained ends in time, dropping an odd last one. This can be done without future calls in the score at t. Keep the order and matching fixed in every replay. The target is any listed B start in (t,t+2], even after an apparent A. Let m count those starts. Report the full funnel, matched counts, m>0 counts, and by-pair results. Rebuild matches and outcomes independently, test boundary cases and check histories survive removing later starts.

## A chooses, B delays, or both look alike

For each retained snippet independently draw an A cue with probability p=.10 when there was no other recent B start, .05 otherwise. Thus A favors previously quiet periods, at one offer per ten or twenty opportunities. Compare only within matches with identical p. No information after t enters this policy. In the delay world only, with probability .25 given a cue defer **all** B starts inside the horizon beyond it (also try .125). No feedback between separate copies. In an adversarial selection world B stays fixed but A halves p whenever m>0, an oracle for private information unavailable to the analyst. No biological assertion about such foresight.

Leave A markers intact. Wrongly credit each B mark (anchor and returns) to A with marginal .04, a stress level from [T-1402](../../theories/current/pause-summary.md#what-is-open), not its denominator or replacement rule. Compare clean, independent flips and one common flip for the whole snippet. Also break dependence at t by giving all returns one common flip independent of the anchor. Across snippets all flips are independent, independent of timing and planting. The apparent cue X is an A marker or a flipped anchor, the apparent return Y any remaining B start. Separately replace X alone or Y alone with the true value under common flips. Never reselect the risk set. These are ideal audits, with all eligible opportunities recorded even without an A.

## Decision and replay

A match votes only if X differs and Y differs. Count F if the cued side lacks a return, R for the reverse. Call a delay if the one-sided fair binomial upper tail at F out of F+R is ≤.05. Zero votes, ties and unsupported draws give no decision. This tests exchangeability under the matched assignment in the copies. It is not a test of wild animals. Count nonvoting matches too. Calculate expected F and R by summing products of each side's four (X,Y) probabilities. Check against a second implementation. Simulate 4,000 complete assignments per cell via independent multinomial draws of F,R,neither per identical (p,m1,m2) group and cage pair (sequential binomials F then R among remaining), Python 3.15 random.Random(901) reset per cell, sorted by pair,p,m1,m2. Report decisions over all draws and 95% Wilson Monte Carlo intervals. Repeat the decision after dropping the cage pair with most matches (lower ID breaks ties), also report expected F−R per pair. Fix programming errors before interpretation.

Require the lower interval bound above 10% false decisions for common flips, upper below 7.5% for independent flips, broken dependence and each ideal audit, and lower above 80% detection for a quarter delayed with X verified, both full and omitted. These are engineering tolerances (double nominal, nominal plus half and conventional recovery). Otherwise retire this proposed separation, retaining each result. Show clean delay, smaller delay, unchecked delay with common flips and oracle selection even with X verified. Report an actual template locator illustrating a possible false vote. This audit resolves calibration only conditional on the fixed times and explicit corruption model. No absence of listener behavior can be inferred.

Run from repository root with Python 3.15, standard library only.

```sh
python3 -I experiments/serial-credit/score.py
python3 -I experiments/serial-credit/check.py
```
