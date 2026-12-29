# Does faster coastal clicking in company require a shared minute?

26 December 2026 · @raphaelorlev with OpenAI Codex · exploratory audit of [T-2564](../../discoveries/crowd-pace.md) · [minute guide](../../tools/whale-minutes.md)

On the Virginia to Florida recordings shared with #2564, **shorter intervals when the only other track lies entirely before or after the focal track** would show that the association can occur without overlapping detections. Mixing clicks of the two visible tracks is then a weaker explanation. Fast days, selective detection and splitting one animal's train remain possible. #2564 ran a related check in the Gulf of Mexico. [#1978](../../discoveries/shared-pace.md) compared similarity of pace, a different outcome.

We saw the published slopes (−2.3% per doubling, −2.6% after filtering), corrections, earlier development results, [#3141's pair counts](../../tools/whale-minutes.md#which-whales-clicked-in-the-same-minute), documentation, table headers, recording identifiers and digests. No new slopes or overlap contrasts. All dates and reanalyses are used together. No reserved split, new sound, listener forecast or test of absence of a response.

## Inputs and bridge

Use the committed summaries at 134da06d4 only. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO, ADEON and NOAA NCEI, as processed by @abarsegov and @lemonleks. Under `experiments/` take `crowd-pace/atlantic.csv.gz` and `atlantic-even.csv.gz`, `whale-minutes/recorders.csv`, `days.csv`, and all `*.csv.gz` beginning BLE, CHB, HAT, JAX, SAV, VAC or WIL under its `recordings`, `whales` and `minutes`. Verify SHA-256 of the 88 files concatenated in path order, `ae2d2d75f36db87a8254e5b8d6bf124110fe4a165685b04759dc9c521453296a`.

* As in [#2564](../crowd-pace/even.py), align the old files by row, checking recording IDs. Keep region `Off Virginia to Florida`, first all rows, then only unevenness <0.10. Within each old recorder regress natural log of interval on log2 of the number retained in its recording, pooling demeaned rows by ordinary least squares. Stop if counts or slopes rounded to one decimal differ from 8,459 and 7,193 above.
* Link **recordings only** by station (first three recorder letters, case insensitive), AMAR number and exact UTC start (remove AMAR prefix through the period in the old recording). Check uniqueness of new keys. The old file lacks track identifiers. Report unmatched recordings and differences in retained counts. Compare slopes on each full table and restricted to recording keys with eligible tracks in both. Keep the original recorder definition per table.
* For the main audit use all seven stations of [#2986](../../tools/whale-minutes.md#use-it). Within each deployment and recording, keep tracks (local `whale`) with day kind other than `other` (empty allowed), recording fit ≥70, 0.5 ≤ uneven <10, steady ≥60, positive whole-track interval and at least one minute with clicks >0. Day is first eight UTC start digits. Require unique day, recording, track and track-minute keys and matching metadata. Missing numeric values fail that screen. Count exclusions in this order.

## Compare like track lengths

Count retained tracks N per recording. **Solo** means N=1. **Shared** means at least one other retained track with clicks >0 in a minute where the focal track also has clicks >0 (minute index within recording, as in [pairs.py](../whale-minutes/pairs.py)). Otherwise with N>1 label **separate minutes**. The stricter **disjoint** subset requires zero positive-duration overlap of the focal tracking window [first−30,last+30) seconds with every other retained window. Compare marks, without assuming continuous detection or silence.

**Primary** compare disjoint tracks at N=2 to solo. This fixes the increase at exactly one doubling. Match exactly on deployment, ceiling of recording seconds divided by 60, and tracking duration last−first+60 seconds. In cells with both groups regress log interval on the indicator of disjoint company, demeaning both variables within cell and pooling all tracks equally. For every coefficient b report 100 × expm1(b). Negative means faster. Count supported tracks, recordings, dates and weeks.

Group every station and deployment together by ISO week of recording start (UTC). Refit after removing each supported week, dropping cells losing either group. With W such weeks, use the full coefficient ±1.96 times the square root of (W−1)/W times the sum of squared deviations of deleted coefficients from their mean. Transform both ends as above. **Require a negative upper limit and a negative point estimate after dropping each station in turn** to retain the association without temporal overlap. A nonnegative point estimate fails the directional prediction. Otherwise inconclusive if a guard fails. Fewer than 20 supported weeks, fewer than two stations or any undefined deletion is inconclusive. This measures influence and approximate uncertainty on reused recordings only.

**Descriptive challenges**, no extra votes. Keep the primary matching and fit unless stated.

* Compare separate minutes and shared each to solo at N=2, shared to disjoint at N=2, and disjoint to solo allowing all N>1. Also compare shared to disjoint within a single recording at any N, matching only recording, then recording and tracking duration.
* Repeat the primary with deployment alone, with UTC day added to the primary cells, and on common recording keys only. Separately keep only days marked `sperm`, raise fit to ≥90, raise steady to ≥120 (recompute N and groups each time), and drop recordings with any rejected track. Report support losses. No replacement if a comparison lacks support.

Run `python3 -I experiments/crowd-overlap/score.py` and check the main result independently. No hydrophone here verifies identity, reception or order of a response. An independent test would need verified sources, detection coverage and the same animal's pace before and during another's arrival.

## 26 December, post hoc after the planned comparisons

Shared versus solo was −3.70% and disjoint versus solo −1.08%, yet shared versus disjoint was +1.63%. The three fits used different cells and weights. To show the comparison at a common mix of track lengths and deployments, keep only primary cells containing all three groups (solo, N=2 disjoint, N=2 shared). Average each group's cell mean log interval with the **same** weights, proportional to the number of disjoint tracks in the cell. This targets the lengths and deployments represented by the disjoint tracks. Report the three pairwise differences on the same percent scale, repeating the week jackknife above with support and weights recomputed each time. Show the cell with most disjoint tracks (ties by deployment, recording length bin, then tracking duration, ascending). No change to the decision.

## 26 December, archive correction after the counts

The original plan named only ADEON. The 88 files were selected by station code. [The deployment inventory](../start-stop/inputs.csv) lists Wilmington AMAR371 (`WIL2020-371`) under [AEON](../../SOURCES.md#s-aeon-aeon-recordings), also from University of New Hampshire, JASCO and NOAA NCEI. Keep the frozen files and decision. As a post hoc check omit this deployment alone from the newer table, report the counts and overall slope, and repeat the primary comparison including the week jackknife. No new sound or holdout.
