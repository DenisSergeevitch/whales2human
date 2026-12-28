# Did B end closer to A's depth than its own motion predicted?

26 December 2026 · @raphaelorlev with OpenAI Codex · [T-2061](../../theories/failed/towards-buzz.md) · [movement guide](../../theories/current/listener-summary.md)

**Exploratory sensitivity analysis.** On the same 10 September 2003 Mediterranean trio and 20 May 2018 Dominica pair as [#3156](../buzz-hunt-control/README.md), an apparent approach should survive counting travel past the target against it if the advantage reflects finishing closer. Signed travel can instead reward overshooting. Both the fitted and actual endpoints can do this, including at comparison times. [#3157](../../theories/failed/buzz-depth-decoy.md) tested which target, a separate issue.

We have seen the published scores and methods of #2061, #3156 and #3157, including the three selected leads and the failed seven-date prediction. No new endpoint scores. Keep all views of each date together, including any overlap with S04 and other annotations. No held-out data, new encounters or test of response prevalence.

## Keep the sample and fitted movements

Use only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the original tag and annotation teams including DSWP, supplement f35af43. Verify local `clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Publish aggregate calculations only.

Copy [#3156's plan](../buzz-hunt-control/plan.md) and [#2061's implementation](../towards-buzz/towards_buzz.py) at 4716f7aa.

* Sort all (sss, z) per tag. Before differencing add 0, 582.55, 2363.91 seconds for sw03_253a, b, c and 0, 2093.46 for sw18_140a, b respectively. A buzz spans the first to last click of ≥10 consecutive gaps each <0.1 s. Merge qualifying runs ≤1 s apart. Split hunts at gaps ≥480 s. Retain first to last click inclusive for duration ≥600 s and median click depth ≥200 m. Interpolate depth linearly, constant beyond edges, missing if no click within 10 s.
* Fit each tag's next 60 s change by ordinary least squares at 5 s steps from each retained hunt start +60 to strictly before end −60. Require current depth ≥200 m and finite inputs and outcome. Use intercept, changes in the preceding 60 and 20 s, (depth minus tag median across clicks ≥200 m)/100 and its square, natural log of hunt age in minutes and its square. Keep these retrospective in-sample fits fixed.
* For each ordered pair, start ticks g at later first click +70 s, step 5 s to strictly before earlier last click −130 s. Require apparent sender A at g−5 and potential recipient B at g in retained hunts, each ≥200 m deep and ≥30 m apart vertically. B must be ≥60 s into its hunt, still in it at g+60, with finite actual and fitted change. Keep each A buzz ending in (g−10,g−5], even at repeated ticks. Require >96 eligible ticks and ≥1 case. Stop and reconcile if counts differ from 63,32,51,27,40,41 and 93,93 in date, A, B order (440 total).

## Change the score at every case and control

With depth positive down in metres, set `d = A(g−5) − B(g)`, `m = B(g+60) − B(g)` and `f` to B's fitted change. Replace `S = sign(d) × (m−f)` by `D = |d−f| − |d−m|`. For each change x, overshoot `O(x) = max(0, sign(d) × x − |d|)`. Verify `D−S = 2 O(f) − 2 O(m)`. Report overshoots separately for cases and their controls. Also report literal closure `C = |d| − |d−m|` including counts strictly closer and cases with D positive but C nonpositive. A's target stays fixed throughout.

For each score subtract the case's reference mean, then average by buzz per direction. Use all eligible ticks for that pair subject to the following rules.

* **Shift** averages circular offsets 24 through N−25 inclusive in order of eligible ticks. Also show all N ticks and both same hunts alone.
* **Side** fixes both hunts and sign(d). **Phase** also fixes floor(B hunt age in seconds / 300). As a descriptive check split phase again by any listed B buzz start in [g−60,g). Include the case tick once in each matched reference. Keep singletons at zero contrast and count cases without an alternative ≥60 s away.
* Rebuild side with A's offset changed by −20 and +20 s separately as in #3156, for description only. These are stress tests, not clock bounds.

**Decision per selected direction** (253b→a, 253c→a, 140b→a). Apply #3156's rule to D at full precision. Require positive shift excess, side excess strictly above half that shift and side excess still positive after omitting each B hunt's cases in turn. Any failed condition defeats retention. Fewer than two B hunts with cases leaves deletion unresolved. Separately show the margin above half the original exact **S** shift, recomputed without rounding. This second yardstick does not decide. Report all eight directions, every deletion, misses and an example. These influence checks cannot estimate between-date precision for a direction.

Run `python3 -I experiments/buzz-distance/score.py "$D/clall.txt"` and check the decisive calculations independently. This resolves sensitivity to endpoint choice only. Interpolation, fits and eligibility use later data. Depth tracks cannot verify click ownership, continuous attachment, echoes, arrival, hearing or order relative to movement. Shared pursuit and movement already underway remain viable. A listener test needs new synchronized sound and pressure records with attributed arrivals and pre-arrival trajectories.

## 26 December, post hoc after the endpoint scores

253c→a missed half its shift by 0.0936 m. Its only observed overshoot, case 29, ended 12.0569 m past the target. Before inspecting its sampling intervals, check the time to the listed clicks on either side of A(g−5), B(g) and B(g+60). For illustration only, take each nearest click (earlier on ties) and check whether B still ends past that target, without changing eligibility, fits or scores.

To isolate this tick's contribution to the change in `side − shift/2`, multiply its D−S by its coefficient in the contrast. Use half its case frequency, minus its weight in side references, plus half its weight in shift references, averaging control weights over all 40 cases. Report the rest separately. This is an arithmetic breakdown of the existing comparison.

## 26 December, post hoc after the independent review

[@abarsegov's comment](https://github.com/DenisSergeevitch/whales2human/pull/3503#issuecomment-8100626832) and [report](https://github.com/abarsegov/whales2human/blob/3c9dfa0fe79e9cdb8b87434bbef168e2f07a9191/experiments/buzz-depth-focus.md) show a farther depth scoring better for both Mediterranean leads. We know the three-point results. Reproduce them and ask how the matched gain varies **throughout** the same ±30 m interval. Can the recorded depth even maximize this score on these examples?

Keep every case, eligibility decision, fit and control membership fixed. At every tick, including controls, move the reference by s metres toward (+) or away from (−) the far side of the original target, i.e. replace d by d + sign(d) × s. Evaluate D against the same Side controls. For each direction and the equal-date mean, report the extrema over −30 ≤ s ≤ 30. The profile is piecewise linear. Evaluate both endpoints, zero and every point where a fitted or observed endpoint coincides with the moved target. Report the largest gain over zero shift, including after omitting each date from the mean. These are hindsight extrema, with no inference of preference and no change to the primary vote.

For this optional comparison only, follow [#2061's first](../towards-buzz/plan.md) and [second](../towards-buzz/other-dates-plan.md) plans at 4716f7aa with all seven near dates, published exclusions and baseline minutes. Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) plus Isojunno and the 3S teams' [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and Wensveen et al. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), [pinned inputs](../towards-buzz/inputs.sha256). Average by buzz within date, then equally across dates. Check the 1,307 cases, the three reference points and the endpoint identity in the comment. This reuses all dates and adds no independent recording.
