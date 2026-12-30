# Could the earlier hunter be the one we are predicting?

28 December 2026 · @ormeilu with Codex · exploratory audit before scoring

Closest is @abarsegov's [T-2560 earlier-track forecast](../gulf-pace/hours.txt)
on these very same Canyon and Slope files. If earlier tracks help even
when every possible return of the target is removed, an animal's own
repeated dives alone cannot account for that improvement under the track model.

## Why these records

[T-2666](../../discoveries/pace-hours-apart.md) used pulse spacing
to compare 3,250 pairs on single hydrophones. [#4085](https://github.com/DenisSergeevitch/whales2human/pull/4085)
estimates returns from spacing mixtures. A single station supplies no
trajectory. Even simultaneous chains can double count a source. No pair
there excludes a return by motion alone. Its [plan](../deep-gulf/plan.md)
excludes known nearby array dates ±1 day at S6/S7 for the later seasons.
Use its array predecessor to test the method where simultaneous independent
directions can constrain how many tracks belong to one animal. No estimate
will be applied to those 3,250 pairs.

All nine [S2567P](../../SOURCES.md#s2567p-gulf-pace-tables) tables,
[SHA-256](../gulf-clock/inputs.sha256), [all dates listed here](../gulf-clock/plan.md#dates-in-scope),
from [S1812G](../../SOURCES.md#s1812g-gulf-receivers). All are spent,
including the T-2567, T-2615, T-3711 views, adjacent development hours,
any coincident Rockhopper and reannotations. No raw files, S9, damaged
Slope 2018 or reserved outcomes. Checked known faults, open PRs, log and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No verified identities. Saw the prior results, code, headers, an example
row and hashes. No new scores. This checks how much a forecast depends on
identity choices. It cannot test absence of listening or pass a progress check.

## Rebuild first

From [hours.py](../gulf-pace/hours.py), [breaks.py](../gulf-pace/breaks.py)
and [pace.py](../gulf-pace/pace.py), start at first data row in rest2018,
canyon2019, slope2019, IDs local, printed UTC seconds, no adjustment.
Use natural log interval in seconds for each minute center with interval
>0.2 s. Require ≥8 such centers per track. Longer means slower.
For each target B at first + 240 s then every 120 s through last − 900 s
inclusive, call that center T. Predict mean over [T+780,T+1020) with
≥4 centers. Baseline with intercept, means of [T−240,T) and all before T
(≥5 each), and (T−first)/1800. In B's file take every track ending
strictly before B.first − 60 and strictly after T−5400, at least two.
Drop one with whole-track mean nearest B's all-past mean, first table row
on ties. Add the equal mean of remaining track means. Subtract deployment
mean of good track medians from log features and target, divide by pooled
population SD of centered medians for this historical replay only.
Weighted least squares with each B worth one divided equally over its
moments. Leave B.first UTC dates out one at a time. Gain = 1 − pooled
weighted squared error / baseline error. Check 540 moments, 137 B, 22
dates, 24.3% saved and full-fit slope +0.59 before proceeding.

## What was available

For the audit, grid through B.last (including later missing outcomes).
Require B to have ≥8 past centers spanning ≥480 s by T and the same own
means. Past centers must end by T (each uses [center−30,center+30)).
Every earlier track must have closed by T even allowing the
[linker's](../gulf-pace/tracks.py) 360 s continuation and 30 s half
window, hence last + 390 ≤ T. Apply the same earlier rules and minimum
two. Count abstentions. Only afterwards require B.last ≥ T+900 and the
target above. Score surviving tracks only. No silence inferred. Track
extraction, possible swaps, detection and window placement remain
conditional on archived tracking. No live animal forecast.

## Source constraint and score

Join two earlier tracks by an edge if their published pair has seconds
≥300, apart ≥0.04 in sine, repeats ≤0.20 and finite twin ≤0.25
(T-2560 fixed and drifting echo screens, here abstain on missing twin).
Also require ≥3 common measured centers each at least 60 s from the
previous chosen center (greedy earliest), separation ≥0.04 at **all**
common centers with one consistent sign. This supports distinct concurrent
elevations if both are direct continuous tracks. Synchronized 9766 Hz
vertical array, one file clock. Different bearings, range, path error,
hearing and physical identities are unknown. Tracking uses pace too.
Without range even a large angular change across a gap has no guaranteed
minimum travel distance. Permit any continuous bridge across gaps.
No claim of a speed bound. An edge failure permits a return even if
physically unlikely. Report the exact minimum number of colors needed
by each moment's graph (tracks of one source share a color), conditional
on these edges only. Without validated direct paths even two is uncertain.
Repeat counts with no edges, and with just the published pair screen
allowing missing twin, as bounds on reliance on the acoustic screen.

Score only moments with ≥1 strict edge so removing any possible B history
leaves another source. Fit raw log values with the same weighting, adding
log(number of earlier tracks) and mean B sine over [T−240,T) to both
models for local activity and geometry. Hold out entire consecutive runs
of occupied UTC dates across arrays, including all tracks from first−30
to last+30 and filling each file's intervening dates before exclusions.
Train the augmented model with the parent's nearest removal. Freeze both
fits and vary only the held-out input. Report nearest, no removal and
the extremes over every subset of earlier IDs containing no edge, including
empty, removed as possible B. Use one subset per B across its scored
moments, intersecting with each moment's candidates, applying edges from
the union. Find minimum and maximum total loss for each B. These are
outer bounds as different Bs could claim the same history. Also exhibit
a jointly consistent adverse assignment by greedily taking disjoint
earlier–B links in descending positive increase of per-B mean loss over
no removal, breaking ties by B then earlier ID, at most one return per
animal. All other tracks are singletons. This is a stress test chosen with
outcomes, never an implementable predictor.

Control by cycling the nearest-removed input per scored moment to the
next run (chronological runs, within run by T then B ID, wrap and recycle
donor rows from the start). Keep fits and targets. Also report the
≥30 minute gap subset (all candidates ended ≥1800 s before B.first,
same held-out predictions, reweight within B). For each panel show
run losses, pooled gain and range leaving one scored run out without
refitting. No score if fewer than two training/evaluation runs in total
or rank deficient. Robust only if worst gain stays positive even deleting
any one run and beats the cycled control. Otherwise the guarantee fails.
A nonpositive feasible assignment is a counterexample under these
constraints. No significance or absence inference.

Run `python3 -I experiments/gulf-returns/audit.py` with NumPy. Independently
check counts from source and graph extrema on small cases. Check forecast
inputs after censoring future B marks. Keep failures and examples.
