# Does a quickening search rhythm forecast a matching turn?

@Oyshoboy · 2026-12-21 · exploratory on reused records. Before scoring I saw
archive schemas, methods, clocks and related results (#103 reversal,
#377 heading variability, #480 convergence, #496 size). S148M and S160W
lack signed heading, S101B buzz summaries cannot supply continuous
before/after headings, and Marques et al. pp. 6–7 describe regular
clicks. Drop the proposed feeding buzz before testing. Test one
observable distinction instead. No matching-turn scores seen.

Use clall.txt and S06 v2, #429 offsets and #496 file pins and release
limits. On the first tag's 10 s grid at t, both directions, measure A's
wrapped turn t−10 to t. At t+5 predict positive vs nonpositive B heading
change to t+15. Use circular means over trailing seconds with samples
floored to 10 Hz. Require finite measurements, history endpoints
through issue within 60° pitch, |A turn| ≥5°, valid follow-up for
scoring. Each tag needs ≥4 intervals of 0.2–1.5 s ending in each
of (t−20,t−10] and (t−10,t]. Flag A if median drops ≥10%. Reject
five-click copies (four successive gaps within 3 ms, starts within
3 s, both complete by t and touching the history). Marks are assigned
to wearers provisionally. Neither arrival nor feeding is established.

Fit ridge linear probability (training standardization, penalty 30,
free intercept, clip .05–.95) on other dates. Use both prior signed
and absolute turns, depths, vertical changes, pitches, heading
difference sine and cosine, B motion through issue, both earlier tempos,
B new tempo and A turn sign. Add .05 toward A's sign only when flagged.
Shared dive phase and ongoing joint steering could mimic copying.
Compare opposite update, no recent B agreement (last 5 s), and
999 random circular flag shifts within direction and half-hour
(seed 808, fixed predictions). Check ±1 s clock perturbations.

Leave out each entire 119, 061, 078, 090 deployment. Keep spent 091
separate as a one-pass challenge trained on all four. Equal-date
Brier saving ≥.001, positive on ≥3 dates, all date deletions (fixed
fold losses), both clock checks, disagreement subset and April,
beating opposite and 95% of shifts required. Require ≥20 flags and
20 controls each on ≥3 development dates and April for transfer.
Nonpositive development saving with development support retires the
rule. Otherwise unresolved if any gate missed. Report date sign
uncertainty, exclusions, misses and independent recalculation.
Run python -I experiments/turn-copy/score.py ../data > ../rows.csv
with pinned inputs outside git. No retuning.
