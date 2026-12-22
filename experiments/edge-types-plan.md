# T03 · When does a missing endpoint change the type label?

Local plan before scoring, 21 December 2026, @weals-theater with OpenAI Codex.
Exploratory, upstream text snapshot 9fd51e07215717dc339d3bd649c5a0ab28373ac2.
Known before this test: project results, related PRs including #114, #710,
#723, #724, #780, #840, #852, #859 and #867–871, table layout, initial rows,
date, type and clan support. No class predictions or edge comparisons seen.
The endpoint here is the original archive type. We do not estimate a missing
time, decide which deletion best matches a shorter archive, or locate a caller.

## Data locked

Sharma et al. (2024), Project CETI and DSWP, [S01](../SOURCES.md#s01-dominica-dialogues),
DominicaCodas.csv, commit 7228c8eed2cc27ddd23b74c51aeccec9d762389e,
SHA-256 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45.
Parse dates day first, use 2005–2009 for training, 2010–2012 for testing.
Exclude later tag years. Keep entire dates on one side. There is no
encounter ID in this table. Date is the deletion unit, not a guarantee
of distinct animals. All versions follow their parent row. One observation
per supplied row. Use positive annotated intervals in their original order.
Ignore padded fields, Duration, unit, clan, IDN and catalogue row number.
Exclude NOISE and unlabeled rows, never score them as a named type.
No additional audio, detection assumptions or manual selection.

Primary targets are all five named five-click types 1+1+3, 2+3, 5R1,
5R2, 5R3. Controls include all named actual four-click types 1+31, 1+32,
4D, 4R1, 4R2 (literal table strings). Expect 1,286 and 1,911 fives
on 39 and 39 dates, 142 and 333 fours. Some types have very few dates.
Do not infer that the original labels themselves were learned on our split.

## Classifier fixed before creating altered inputs

Fit one coordinate-wise median of natural log gaps in seconds per named
class on intact earlier rows. Even-sample median averages the two middle
logs. No fitted priors. Only after fitting, consider each held five as
intact, missing first (drop ICI1) and missing last (drop ICI4). No hidden
duration or absolute onset. Never change the reference label. Add intact
held fours as a control for false promotions. No restoration of times.

The **mixed** rule sees only the surviving gaps. An intact five can only
match the five-click templates (closed four/five universe). With three gaps
allow either an intact four or a five clipped on either end. Score a label
by the smallest root mean square distance on visible log gaps across legal
alignments, no penalty. For a given five use the better of its two three-gap
slices, never the true deletion side. This gives fives two ways to match.
Rank distinct labels by distance then ASCII name. Always name the first,
or abstain unless best ≤ 0.25 and best ≤ 0.70 times second and second > 0.
Fixed design tolerances only, not estimates of timing or omission rates.

**Restricted** control: original count five is supplied, but deletion side
remains hidden. **Side-known** control: also supply which endpoint is
missing and use only that alignment. Compare both to isolate possible
confusions with genuine fours from loss of positional information. Also
repeat the mixed forced decisions with median gaps in raw seconds, RMS
distance and no rejection, to check dependence on the log metric.
The two alignments, competing shorter labels, natural variation, label
construction and shifts in date composition are rival explanations.

## Quantities, uncertainty and refutation

At the end of a visible row, an error means disagreement with the original
named CodaType. Primary contrast: mixed forced error after losing first
minus losing last, averaged within each test date then equally over dates.
Predict at least +5 percentage points (one extra error per twenty cases)
because removing the first gap may erase a distinctive opening. Require
positive sign for every one-date deletion including full refits after
removing each training day. Also show clean baseline, 2010-only and raw-gap
sensitivity. Fewer than 20 test dates or fewer than 20 paired rows with
different correctness means inconclusive. Otherwise a missed criterion
retires only this directional rule. Do not flip it after scoring.

Report counts pooled, by input class and date, changes from correct to
wrong, wrong to correct, any label flip, rejected fraction, errors among
accepted and errors per original row. A rejection is neither correct nor
an error. Compare forced and selective on the same rows. Print accepted
denominators, including zero. Rank directed confusions by fraction of
the true class, also report absolute counts and how many appeared after a
correct clean label. Show all types and retain rare ones with caution.
Repeat pair rankings for the restricted control. Show representative lines
and counterexamples. Jackknife the whole date, including training dates,
for the primary contrast and the stability of the leading pair. Use a
paired bootstrap of held date effects (20,000 draws, NumPy default_rng
seed 20261221, 2.5% and 97.5% quantiles) to describe fixed-model spread.
No biological claim or test of the natural omission rate.

Run python3 -I experiments/edge_types.py INPUT --out OUT. Check the main
counts and per-row choices with a separately written implementation.
Keep the source table external. Do not publish this local work.
