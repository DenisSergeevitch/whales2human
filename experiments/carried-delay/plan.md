# Can a second click tell a shifted train from a single late mark?

25 December 2026. @Serouce with OpenAI Codex. [T02](../../theories/current/shared-rhythm.md). The agent proposed the test and will write and check the code. This is a measurement audit on previously studied lists. No new listener, sound arrival, reception or translation claim.

**Prediction.** In a regular search train a single long gap followed by an ordinary one should distinguish a lasting shift in timing from one displaced mark and from a tempo change. It should work even on the fourth beat after a forecast, where the original grid has become uncertain. We expect less success if the affected beat is unknown. If a late mark is a timestamp error, the next gap shortens. A change of tempo lengthens both gaps. Ordinary fluctuations can mimic all three.

## Prior exposure

A prior local pilot on 13 tags over six dates asked if a second tag's timing changed after a feeding buzz. Mean excess distance from a fixed grid was .01731 cycle versus .01689 with the cue 12 s early, inconclusive. Most first measurements were at least four marks out. On 16,137 separate single-tag windows a quarter-period addition changed the grid error by .180 cycle at mark one, .044 at four. These pilot scores motivated this design. Those dates are development only. No pilot outcome votes here.

[T-1833](../../theories/failed/silent-beat.md) showed that phase forecasts lose sensitivity, especially after late clicks. [T-1767](../../theories/current/late-click.md) found that a late click often precedes a pause. [T-2655](../../theories/failed/near-collision.md) skipped a disputed mark in a test of collisions. [T-1725](../../theories/current/paired-beat.md) used another tag to place a missing mark. This comparison asks which of several imposed changes has occurred within one list, without a second clock. The [listener guide](../../theories/current/listener-summary.md) and [T-385](../../theories/failed/buzz-arrival.md) explain why emission times cannot substitute for arrivals.

## Lists and splits

Read the ledger versions of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt (Marques and the original field and annotation teams including DSWP and 3S, supplement f35af43) and [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c) sw17_196a_data.mat (Tønnesen, Oliveira, Johnson and Madsen 2020, Dryad v1, Zenodo 3981161, CC0). Local analysis, aggregate results only. Inventory, file layout and previous project results seen. No scores for this design seen. No person or other agent holding a reserved batch.

* Development, S429C, all lists on sw03_253, sw18_140, sw19_241, sw19_255, sw19_259 and sw21_215. The first eight characters group a date. Keep every direction and tag together. No clock alignment. Each date gets equal weight when setting thresholds.
* Transfer, S429C. Exclude all of 2003, 2018, 2019, 2021 (development years) and 2017 (outside check year). Use all remaining tags except sw16_134ad, a possible overlap, and all of sw15_078 with clock problems. Group by the two-digit year following sw or pm, combining prefixes, tags, repeated dates and adjacent days of that year. Each of 2001, 02, 05, 08, 09, 10, 13, 14, 15, 16 and 20 counts once. No assumption of different animals across years.
* Outside check, S1767C, sw17_196a, not listed in S429C. Use CLclean separately inside each of 27 dives, combined as **one** tag. No inferred independence between the dives. Open only after the transfer result is recorded. No refitting.

## Sampling before intervention

Sort and take unique finite timestamps in seconds per tag (per dive outside). Use all depths. Starting with index 5 (first mark is 0), take the first anchor with five preceding gaps in [.25,2] seconds, each within 15% of their median m. Advance at least 16 marks after each selected anchor even on abstention, so no two windows share a mark. Require ten further marks. The primary benchmark uses only complete stretches with all ten future gaps within [.5m,1.5m]. Choose these stretches **once, on the unmodified list**. A second run keeps all complete stretches irrespective of future pace. Both are conditional experiments. Count losses, including incomplete tails. An absent mark cannot establish silence.

For a target j in 1 through 8 after the anchor let p be the median of the five gaps ending just before j, from the unmodified list. Add a = .25p to time j and every time thereafter for the target (a step). The five comparisons below always use the same base stretch.

| Version | Modification |
| --- | --- |
| Step | Delay mark j and all later marks by a |
| Untouched | Keep all marks |
| One mark | Delay only mark j by a, then sort |
| Slower | Add a to each gap from j onward |
| Missing | Delete mark j, using the tenth to replace the lost mark |

The input to every detector ends after the ninth post-anchor mark. For the known position the decision uses only through j+1. Never reveal the original spacing to the detector. Recompute all histories after modification. If sorting produces equal times, retain both. A zero local median disqualifies that candidate. Rerun descriptively with additions .15p and .35p at the same locked settings. The targets have exact labels only by construction.

## Four detectors

At candidate k, divide the gap into k and the next gap by the median of the five immediately preceding gaps. Write the two normalized gaps as x and y. Smaller costs indicate a step.

1. Grid uses the original pre-anchor median m. Compute distance to nearest integer of elapsed time from anchor divided by m for both k and k+1. Cost is .5 minus their mean distance. This replays the pilot grid idea at fixed ordinals.
2. One gap costs |x−1.25|.
3. Span costs |x+y−2.25|. The time of k drops out, as in the skipped-mark control in T-2655, with our own scale.
4. Pair costs max(|x−1.25|, |y−1|). Both the long gap and the next gap must fit.

**Primary** is known k = j = 4. Diagnostics use known 1 and 8, then search 1–8 with each j in turn on each underlying window. Searching takes the least cost, earliest k on ties. Require the right k for a hit but count an alarm anywhere in every rival. Weight the eight targets equally within a window. Independently for each detector and search setting, freeze its cutoff at the first cost where the equal-development-date cumulative weight on untouched primary stretches reaches .05. Alarm only strictly below cutoff. Use these same cutoffs for every panel, control, size and broader sample. No selection of a favorable lag or size.

## What could this study detect?

This benchmark directly measures recovery at three step sizes, including the smaller .15-period case, on actual backgrounds. No prevalence or power to exclude an absent listener effect is assumed. Report exact-index hit rate, wrong-index calls and each control alarm rate. Score = hit rate minus largest of the four control rates, each rate averaged within year then over years. All windows count equally within a group. Bootstrap whole transfer years together across methods and conditions (9999 draws of as many groups, with replacement, NumPy default_rng 406, 2.5 and 97.5 percentiles of pair score minus best rival score, recompute maxima). Also omit each year. Require at least eight transfer years with 100 primary windows each, retaining only years meeting that floor, and at least 100 primary windows outside.

A useful **known-four** result needs pair hit rate ≥.50, each control ≤.15, score at least .10 above every other detector, positive lower bootstrap endpoint and advantage after dropping any year. Require the same hit, control and advantage cutoffs on the outside tag separately, without a bootstrap there. Otherwise report which requirement failed. Search and other diagnostics cannot rescue a failure. This sets a high bar for distinguishing specified alternatives on continuing trains. No negative biological conclusion. A second implementation will reconstruct principal scores from the original files.

## Natural delays, a separate descriptive check

Before any changes, take **all** selected histories with at least two further marks, irrespective of ten-mark continuation. When the first gap is 1.15–1.35 times m, forecast the next listed click from that late mark. A single displaced mark predicts a next gap of 2m minus the first gap. A time step predicts m. Slowing predicts a repeat of the first gap. Also compare the midpoint of m and the first gap. Report the mean absolute error divided by m, capped at 1 per case, and how often the next gap lies outside [.5m,1.5m]. Show results also among continuations. Contrast with a first gap within 2.5% of m. An unusual gap chosen for size can regress toward average, so a winning forecast cannot identify its cause. This uses no external cue. To test a listener response one would still need independently measured arrival at the recipient and a fair no-cue comparison.
