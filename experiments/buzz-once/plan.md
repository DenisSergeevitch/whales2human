# T-2061 · Can the same swim explain several apparent responses?

27 December 2026 · @madf12 with OpenAI Codex · exploratory · [movement guide](../../theories/current/listener-summary.md) · [listener map](../../theories/current/listener-map.md)

The closest result [#3156](../buzz-hunt-control/README.md) shares our Mediterranean trio on 10 September 2003 and Dominica pair on 20 May 2018. If its strongest local contrast reflects separate movements toward a companion's feeding buzz, over half should survive **every largest selection of nonoverlapping recipient minutes**, even if one hunt is removed.

A buzz is a rapid run of clicks during a possible pursuit. One swim can follow several listed runs. The [seven-date parent](../../theories/failed/towards-buzz.md) already failed overall. I saw its results, [#3157](../../theories/failed/buzz-depth-decoy.md), [#2066](../../theories/failed/buzz-after-buzz.md), #3156's methods, scores and counts, and [#3503](https://github.com/DenisSergeevitch/whales2human/pull/3503) on overshoot. Its 440 cases include 436 distinct pair-times. I verified the file digest and size only. No disjoint or new forecast scores seen. Checked LOG, the source ledger, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No outreach.

## One exploratory split

Use only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the original field and annotation teams including the Dominica Sperm Whale Project. Supplement f35af43, unmodified clall.txt, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. No separate licence found. Keep the table local. Each view is its full click list, first through last mark. Keep all simultaneous views, excerpts, midnight continuations and reannotations (including S04 in May) together by encounter. No partial dates, reserved data, independent test or assumption of different individuals across encounters.

| Date | Tag | Seconds added to sss | Earlier use |
| --- | --- | ---: | --- |
| 2003-09-10 | sw03_253a | 0 | #1284, #2061, #3156 |
| 2003-09-10 | sw03_253b | 582.55 | same |
| 2003-09-10 | sw03_253c | 2363.91 | same |
| 2018-05-20 | sw18_140a | 0 | #1229, #2061, #3156 |
| 2018-05-20 | sw18_140b | 2093.46 | same |

These are tag streams A (apparent sender) and B (potential recipient). Different deep pressure histories support distinct tracks. They cannot establish continuous attachment, direct arrivals or two independent click sources. See the [clock fit](../../theories/failed/sonar-on.md), [shared trains](../towards-buzz/both-lists-output.txt) and [known faults](../../tools/known-faults.md). No affected skipped-clock, duplicate-tag, sonar, alias or listed short/surface tags here. The trio may have incomplete buzz lists [even so](../buzz-marks/README.md). No count-rate comparison, no assumption of silence, no substitution of other dates to infer completeness. No waveform or independent bound on resolution, offset error, drift, filtering, masking, echoes or travel time. A five-second wait is a convention. Abstain on hearing, causal order and all identified-listener claims.

## Reconstruct the local contrast

Copy [#3156](../buzz-hunt-control/plan.md) including its last, pursuit-matched comparison ([code](../buzz-hunt-control/score.py), [parent](../towards-buzz/towards_buzz.py), repository 779d95d315). This is a retrospective audit. Selection, interpolation, fitting and B's start flag can use the future.

1. Sort (sss, z) by tag, add offsets before differencing in binary64. Each maximal run of ≥10 consecutive gaps <0.1 s spans its first to last clicks. Join successive qualifying runs with separation ≤1 s. Split hunts at gaps ≥480 s, from first through last click inclusive. Keep duration ≥600 s and median click depth ≥200 m. Interpolate depth linearly (constant outside), missing unless a click lies within 10 s.
2. Fit B's 60 s change separately per tag by ordinary least squares at 5 s ticks from each kept hunt start +60 to strictly before end −60, depth ≥200 m, all terms finite. Use intercept, changes over last 60 and 20 s, (depth minus tag median of all click depths ≥200 m)/100 and its square, log of hunt age in minutes and its square. Fix fits throughout.
3. For each ordered pair start g at later first click +70, step 5 s while g < earlier last click −130. Require A at g−5 and B at g in kept hunts at depth ≥200 m and ≥30 m apart vertically. B's hunt must start by g−60 and include g+60. Require finite residual. Each A buzz ending in (g−10,g−5] gives one case. Check 63,32,51,27,40,41 and 93,93 cases (date then sender then recipient alphabetically). Stop on disagreement.
4. Sign B's actual minus fitted change by the sign of A depth minus B depth at the above times. Subtract the mean signed residual over **all** eligible ticks with the same ordered pair, both hunts, sign, floor(B age in seconds/300) and presence of any B buzz start in [g−60,g). This is the exact average over circular reassignments within each such group, including identity. Keep singletons at zero. Positive means farther toward A's side than expected, including overshoots. Controls, histories and fits may overlap. Only the counted outcome minutes will be separated.

## Primary challenge

**140b → 140a** had +4.3791 m, the only one of the three highlighted directions above its local rotation range. Compare the unrounded mean with every maximum-cardinality subset of [g,g+60) windows, touching allowed. Keep coincident cases distinct choices. Sort by g, sender, chronological case number within direction starting at one. For each prefix compare skipping its last case with taking it plus the best prefix ending by its start. Maximize count first. Among ties keep both extremes of summed contrast, divided by that count. Save an attaining case list for each primary extreme. A second calculation will check the counts and bounds from source.

Require the minimum to exceed half the original all-case mean, including after deleting each B hunt separately and reoptimizing against the **same fixed threshold**. This follows the majority criterion of #3156, here applied to repeated weight. Equality or lower defeats robustness. Fewer than two hunts leaves influence unresolved. Give deletion range and largest hunt by original case count (earliest on ties). Report early-first greedy selection and all misses (contrast ≤0). Describe all eight directions and combine both senders to 253a once on their common clock, retaining each pair's own controls. Do not pool dates or infer significance from the number of schedules.

Challenge the primary bounds separately by shifting A alone ±20 s before reconstruction as in #3156, and on the nominal clock by removing cases with any B buzz starting within 3 s inclusive of A onset (possible shared marks, [#2066](../../theories/failed/buzz-after-buzz.md)), holding controls fixed. These are stress tests, not clock bounds or a source classifier.

## Can this help predict the next minute?

A separate descriptive check asks whether adding **2 m toward A** reduces squared error on disjoint minutes. This is the scale discussed in [T-2061](../../theories/failed/towards-buzz.md). Use both selected recipients, combining senders to 253a. No fitting across dates. Use only marks strictly before g for decisions. Evaluate the rule below once, and independently repeat with cues delayed 120 s, two outcome lengths, to break immediate timing. Neither can rescue a failed primary test.

* Start each pair grid as above and continue through the earlier last mark, no end margin. At t use the last depth in [t−10,t), last sorted row for ties. Start a new history at the first click after a gap ≥480 s, including the very first click. At g−5 for A and g for B require current history age ≥60 s and the same depth and separation screens as above. No completed-hunt filter. Require B depth at g−60 and g−20. For B flag any tenth consecutive fast gap ending in [g−60,g), once per uninterrupted run at the tenth gap, using no future mark.
* At g use presence of a merged A buzz end in (g−10,g−5], or (g−130,g−125] for the delay, same A history as at g−5. Five seconds suffice to decide closure since a qualifying continuation must begin within one second and accumulate ten fast gaps in under one more. Check decisions against truncated lists including an extra mark exactly at g, excluded. Compare B's already underway signed displacement in the preceding minute and its next minute. Earlier movement can overlap the cue.
* Forecast B's depth change from the mean change at the five closest earlier eligible ticks u of this ordered pair, with u+60 ≤ g, same two history starts, same sign, same B flag, observed B endpoint at u+60. Eligible means the history and depth screens above without requiring any cue. Rank by sum of absolute differences in B depth, B's 60 and 20 s changes and A depth (metres), latest u first on ties. Five averages several examples while retaining local comparisons. Use all prior ticks regardless of cue. Abstain below five. Compare this with adding 2 m times the sign, leaving everything else fixed.
* In time order take the first supported cue per B then skip starts <60 s after the last taken, sender alphabetically first on ties. Never replace a missing endpoint. Score only if B depth exists at g+60 under the same past-only rule. Print exclusions, case numbers for every loss or tie, mean squared errors, gain (baseline minus adjusted), and leave-one-B-history gain range with decisions fixed. A useful cue should give positive gain on both dates and exceed the delayed gain on both. Missing comparisons are inconclusive. The delay changes sample composition. This comparison cannot separate shared prey, dive phase or persistent movement from hearing.

## What could this study detect?

The exact extremes resolve how much reuse alone can change a published statistic. Two outcome-selected encounters cannot estimate response prevalence or a minimum detectable biological effect. Even two independent favorable signs would occur with probability 1/4 under fair signs, and selection makes that optimistic. No absence inference or new progress check. A new test needs unselected simultaneous tags with verified arrivals, pressure before and after each arrival, pursuit history and measured timing uncertainty.

From the repository root with Python 3.11 and NumPy run `python3 -I experiments/buzz-once/score.py "$D/clall.txt"`. Publish derived summaries only.

## 27 December · after both planned scores, before a local comparison

The minimum fell below half after two deletions. The immediate forecast gained 12.83 and 32.55 m², more than the delay on both dates, but one Mediterranean history reversed its gain. A two-minute delay can move us to a different part of a hunt. Could the same two metres help near the original cases even without the cue? This post hoc diagnostic uses no new dates and cannot change the primary verdict.

Compute the same past-only forecast at all supported ticks. Process scored immediate cases in issue order. Match each to one tick with no immediate cue on that ordered pair, observed endpoint, same two history starts, sign and B flag, within 300 s either way (the phase scale of #3156). Do not let its outcome minute overlap any issued immediate minute for B including missing follow-up, or any previously taken control. Choose minimum sum of absolute differences in the four original matching features and baseline prediction, all in metres. Break ties by closest time, then earliest. Skip unmatched cases. This retrospective pairing uses availability but never the size of the error. A control can include other cues.

Report both mean squared-error gains on matched cases, the difference and the range after dropping each represented B history with matches fixed. Show all matched issue numbers and the two gains. A zero or negative difference on either date challenges specificity, as does a reversal on deletion. Check how often B was already travelling toward A's side over the minute ending at g−60, before the A run started. Use the same past-only depth lookup at g−120 and g−60, requiring both in the current B history and A onset strictly after g−60 (latest qualifying end at g). Report missing or overlapping histories and immediate gain by prior direction (>0 versus ≤0) on all scored immediate cases. This is descriptive only.

## 27 December · after matching, before changing recipients

The matched differences were +69.01 and +82.98 m², but the selected recipients came from favorable directions. Challenge that selection by applying the original two-metre rule and its 120 s delay unchanged to **every other recipient** on the three non-Norwegian dates of the [parent's near group](../towards-buzz/plan.md). This covers the remaining near pair without needing a separate sonar exposure mask. Use all other tags on the same date as candidate senders (including a), earliest supported cue first, alphabetical ties. The additional matching and pre-onset diagnostics above stay confined to the first two recipients.

| Date | Additional B | A | Clock and shared views |
| --- | --- | --- | --- |
| 2003-09-10 | sw03_253b | a, c | Same as above |
| 2003-09-10 | sw03_253c | a, b | Same as above |
| 2018-05-20 | sw18_140b | a | Same as above |
| 2021-08-03 | sw21_215a | b | Add 0 s, full S429C list, #1229 and #2061 |
| 2021-08-03 | sw21_215b | a | Add 13570.05 s, same date and uses |

Same digest, tag caveats and exploratory split, including both views and any continuations of the one Azores encounter. No cross-date fitting. No new scores yet for these recipients under this rule. The [parent outcome](../towards-buzz/output.txt) in the Azores is known (17 buzzes, −2.83 m). No matching [ten-gap run](../towards-buzz/both-lists-output.txt) is no proof of separate sources. No specific listed clock or sonar fault on 215a/b, but [215b may be incomplete](../buzz-marks/README.md). Neither a fresh validation nor a search for the best recipient. For each additional B, report n, mean squared error gain and the delayed gain as above. Count how many beat both zero and delay. A loss is a counterexample to a consistent advantage in these records. Missing scores leave that comparison unresolved. No filtering for favorable counts. Stop after this selection check. Independent evidence requires new synchronized observations.
