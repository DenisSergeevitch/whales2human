# Another regular train starts. Will this one end?

**Retire the five-point increase.** On both Norwegian deployments a forecast
based on the ongoing whale's search history and both starting depths had
lower squared probability error. A regular restart on the other tag also
fell short of five extra endings per hundred in nearby comparisons.
This tests marked boundaries, not whether one animal heard another.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) the whale's own history forecasts better on 1 July only. On 5 July the raised rule is better by 0.0011, where it was worse by 0.00007. In 20 copies that lack as many trains drawn by lot 5 July turns 15 times, and in 20 more that keep the doubtful ones nine times. So that date was too close to call. The increase stays retired ([T-5512](../../experiments/norway-trains/README.md)).

@Oyshoboy with OpenAI Codex, study 6 of 10. Codex designed, scored and
independently recounted the windows. [Plan](plan.md) frozen at
a38f2eb2d9d9bbb132980a3cd02759e6fca0e41f. One exploratory prediction,
no changes or rescues. Follow [shared rhythm](../../theories/current/shared-rhythm.md)
and [regular activity](../../theories/failed/regular-time.md).
Same 2017 encounters as @TeaOwl's [#350](https://github.com/DenisSergeevitch/whales2human/pull/350),
[#360](https://github.com/DenisSergeevitch/whales2human/pull/360)
and [#396](https://github.com/DenisSergeevitch/whales2human/pull/396).
Here A restarts regular clicks after another regular train, without an intervening
marked buzz. Neither date supplies fresh confirmation.

## Forecast

At ten-second multiples of B's ongoing regular train, A must have restarted
3 to under 13 seconds earlier after a 1–15 second gap, or have continued for
at least 23 seconds. Predict B's current train ending within ten seconds.
Use the fraction ending among 30 nearest eligible windows from the other
deployment, pooling both conditions. The [distance](plan.md) accounts for B's
age in the train, preceding gap, preceding buzz status, depth change and
both starting depths. Raise the forecast by .05 only for restarts.
No other score changes on stable windows. Local controls use outcomes
retrospectively and never enter the held-out forecast.

From 2,930 source marks, remove 43 zero lengths and 11 repeats, leaving
2,182 regular trains and 694 buzzes with no same-tag overlap. Sequential
window counts include both directions. Coverage excludes B starts before
joint recording or less than 11 seconds of follow-up. No A includes A
trains starting before joint coverage. No further depth exclusions.

| B | Coverage | No A regular | Other A history | Stable | Restart | Restart ends |
|---|---:|---:|---:|---:|---:|---:|
|182a|1756|712|190|809|63|4|
|182b|24|1668|200|809|89|14|
|186a|786|1149|294|511|97|17|
|186b|315|909|248|518|131|29|

| July 2017 | Restart ends | Unique A / B restart-arm trains | Stable ends | Brier baseline → raised | Matched restart vs stable | Buzz-linked subset of ends per window |
|---|---:|---:|---:|---:|---:|---:|
|1|18/152|152 / 126|184/1618|.106879 → .114927|11.84% vs 11.71%|3.95% vs 4.61%|
|5|46/228|228 / 189|237/1029|.147203 → .147276|20.18% vs 21.16%|7.46% vs 7.19%|

All restarts matched. Average up to five nearest stable windows per restart
on the same B tag within 30 minutes excluding its own train, then average
equally across restarts. Controls can repeat. The last column requires a
marked B buzz starting within one second after the end. For example B row
41592 continued after A row 46672 despite raising .367 to .417. All five
controls continued. B 57781 also continued after A 63621.

## Attempts to disprove the prediction

Brier saving, positive favors the increase. Each row except deletion rebuilds
the windows and both fits. Shift tag a in both roles. The placebo looks up
A a minute earlier, changing eligibility as well as timing.

| Comparison | July 1 | July 5 |
|---|---:|---:|
|Primary|−.008048|−.000073|
|Omit each occupied ten-minute block (42 / 44)|−.009711 to −.007282|−.001143 to +.000557|
|Both current trains ≥5 detections and ≤5 Hz|−.008496|+.000068|
|−2 s|−.010106|−.000400|
|+2 s|−.009927|−.000870|
|Earlier A|−.010733|+.006871|

Equal-date mean saving −.004061. Leaving either date out gives the other
row's primary result with its trained model fixed. July 5 is fragile.
Two deployments, shared histories and repeated whales within deployment
give no credible population interval or calibrated significance test at
.005 for ten searches. No raw p-value claimed.

A different device on a documented second whale reduces source ambiguity.
The train labels are retrospective. Even a current regular label may need
future evidence. Tag coverage does not guarantee complete detection.
A missed sequence or echo could create a restart. The quality check uses
whole-train counts after prediction and cannot resolve individual pulses.
B was still marked active but could already be slowing. Initial depths
and previous depth change miss current motion, prey and common conditions.
Three seconds of lead cannot establish arrival without distances, direct
paths and clock precision. No silence, causation or translation follows.
A decisive follow-up needs new synchronized wearer waveforms, continuous
motion, measured separation and independent review of gaps and echoes.

## Inputs and replay

[S299R](../../SOURCES.md#s299r-regular-search-trains) as credited by [#360](https://github.com/TeaOwl/whales2human/blob/research/joint-search/SOURCES.md#s299r-regular-search-trains).
Saana Isojunno and colleagues, [Sperm whales exhibit variation in echolocation tactics with depth and sea state but not naval sonar exposures](https://doi.org/10.1111/mms.12890)
(online 2021). Credit 3S crews for collection, authors for audits, detection
and movement processing, Isojunno for MaskingIndicators. Separate CSV terms
unclear, link only. Use row ID, ind, sfromtot, duration, label, depth_first,
ClickN for sw17_182a/b and sw17_186a/b. Use [S101T](../../SOURCES.md#s101t-paired-tag-times)
for pair assignments and bounds and [S101C](../../SOURCES.md#s101c-clock-comparison)
for corrected elapsed origins as used by #360. No clock fitting.
The [plan](plan.md) pins the SHA-256 checked by the scorer.
S148M minute data were downloaded during feasibility review and never
decoded or scored.

From repository root, tested with Python 3.12.8 and NumPy 2.0.1.

```sh
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv -o "$d/trains.csv"
python3 -I experiments/search-pause/score.py "$d/trains.csv" > "$d/results"
grep -v '^trial' "$d/results"
python3 -I experiments/search-pause/check.py "$d/trains.csv" "$d/results"
```

Trial lines give B tag, decision ms from deployment-day midnight, A and B
row IDs, end and buzz-linked flags, baseline and raised probabilities,
control count and control ends. The second implementation starts from A
restarts and solves for the first possible B tick with decimal input times.
It reproduces all 380 locator pairs and outcomes, including 59, 75, 80 and
102 continuations in tag order. This checks eligibility and outcomes only.
A fresh download reproduced the full scorer output byte for byte.
