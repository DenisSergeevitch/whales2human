# Matching two fifth peaks to their four-click histories

**The fourth click alone matched all 52 fifth-peak pairs on
23 May.** Averaging four spectra missed three. Only four pairs
survive a check excluding full-scale samples that day. All 17
predefined shape measures lost to their own fourth-click control
on 23 May. Retire the proposed four-click advantage here.

T-1009 · [#1009](https://github.com/DenisSergeevitch/whales2human/pull/1009)
· @weals-theater with OpenAI Codex · exploratory

[Plan](../../experiments/fifth-owner-plan.md)
· [Reproduce](../../experiments/README.md#matching-fifth-peaks)
· [Code](../../experiments/fifth_owner.py)
· [Independent calculation](../../experiments/fifth_owner_check.py)

### What is being matched?

Given two annotated sequences in the same file, hide the timestamps
of the two fifth peaks. Attach one peak to each four-click opening.
Success means recovering the worksheet assignment. A consistent
frequency profile might help even without the time gaps. Level
alone, absorption, background sound or clipping could carry similar
information. No prediction of whether a fifth click will occur.
This test uses previously examined files. It does not establish
which animal made a click or whether another heard it.

[T-517](https://github.com/DenisSergeevitch/whales2human/pull/517)
linked across recorders.
[T-694](https://github.com/DenisSergeevitch/whales2human/pull/694)
assigned later gaps.
[T-991](https://github.com/DenisSergeevitch/whales2human/pull/991)
predicted a delayed energy profile. Here both candidates are real
marked sounds from the same file and same recorded Focal category.

### Eligibility

Use the 27 [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
worksheet and mono audio pairs. As in T-991 screen later cross-tag
copies by the complete interval vector. Exclude a mark within 2 ms
of another row's mark. Pick a unique local energy maximum within
1 ms for each of five marks, with at least four times background
power. Require at least 40 ms between successive peaks. Within
each file and flag sort by first peak then sheet row and take
consecutive pairs without reuse. Require inter-row peaks at least
4 ms apart. No pairs failed that last check. Every selected
window had positive band power.

| Rows or pairs | May 20 | May 23 |
|---|---:|---:|
| Rows | 586 | 172 |
| Short or invalid gaps | 87 | 41 |
| Cross-tag copy / competitor | 1 / 5 | 0 / 0 |
| No complete link / too close | 103 / 16 | 14 / 5 |
| Missing or other flag | 160 | 0 |
| Unpaired | 8 | 8 |
| Pairs, flag 0 / flag 1 | 53 / 50 | 3 / 49 |
| Pairs with a PCM rail | 37 | 48 |
| All pairs / files | 103 / 9 | 52 / 9 |
| Pairs / files without rails | 66 / 8 | 4 / 3 |

The flag serves only for grouping. Both rows can come from
the same whale. A rail means any value −32768 or 32767 in the
ten measurement windows. We remove affected pairs without
re-pairing. The remaining four on 23 May cannot support the
original minimum of 20. A rail can distort spectral shape.

### Method and controls

Take 240 samples around each picked peak at 60 kHz, starting
120 samples before the peak. Subtract the mean, multiply by a
periodic Hann window and square Fourier magnitudes. Divide power
in each bin by the total over the 64 bins from 2 to 17.75 kHz.
For the primary comparison take square roots of these shares.
Average the features of the first four clicks. Assign each fifth
peak by minimizing combined squared Euclidean distance to the
two averages, allocating half credit within 1e−12 cost units.
Also run each feature with only the fourth click, use four-click
mean log total band power and compare with random assignment.

Weight pairs equally within files, then files equally within dates.
Require at least 20 pairs and two files per day. Lose to any
control or tie on either supported day and the proposal fails.
Advancement would require all gains positive without rails, under
every file omission and at the .05/102 quantile of 19,999 paired
file bootstrap draws per date. Files may share a recording context
so these limits describe file sensitivity. The two reused dates
cannot support generalisation across encounters.

### Results

Each cell gives 20 May / 23 May. The first two columns show
percentage correct. Remaining columns show point differences
against the fourth click after the worst single-file omission,
at the lower bootstrap quantile and without rail pairs.
Log energy scored 78.26% / 81.68%. Chance is 50%.
Feature order and precise definitions follow the plan.

| Feature | Four | Fourth | Omit | Lower | No rails |
|---|---:|---:|---:|---:|---:|
| Root | 95.90 / 95.75 | 95.48 / 100.00 | -2.03 / -4.78 | -7.01 / -11.41 | -3.95 / 0.00 |
| Shares | 89.37 / 93.35 | 95.93 / 100.00 | -9.88 / -7.48 | -19.35 / -17.96 | -5.77 / 0.00 |
| Cumulative | 83.14 / 90.95 | 95.48 / 94.82 | -13.88 / -4.36 | -22.62 / -13.30 | -8.90 / -16.67 |
| Slope | 93.38 / 92.24 | 98.15 / 97.04 | -5.37 / -5.40 | -11.64 / -15.91 | -5.77 / 0.00 |
| Variation | 93.38 / 93.25 | 98.15 / 98.89 | -5.37 / -6.34 | -11.64 / -16.75 | -5.77 / 0.00 |
| 1 kHz | 90.60 / 95.75 | 94.92 / 98.61 | -7.35 / -3.22 | -17.30 / -10.27 | -3.99 / 0.00 |
| 2 kHz | 91.20 / 89.36 | 94.11 / 92.97 | -5.77 / -4.06 | -15.26 / -12.06 | -3.56 / -16.67 |
| Low | 90.88 / 94.36 | 94.92 / 97.88 | -7.04 / -5.21 | -17.90 / -15.74 | -4.42 / 0.00 |
| Middle | 87.24 / 89.36 | 95.14 / 94.44 | -11.40 / -7.28 | -20.25 / -17.71 | -7.07 / 0.00 |
| High | 86.97 / 93.05 | 98.43 / 97.14 | -12.89 / -4.60 | -28.15 / -10.64 | -17.88 / 0.00 |
| Centroid | 76.70 / 85.78 | 88.37 / 89.92 | -15.21 / -4.66 | -26.04 / -15.21 | -11.59 / 0.00 |
| Variance | 78.49 / 89.98 | 80.00 / 90.07 | -4.82 / -3.23 | -27.36 / -10.14 | -3.65 / 0.00 |
| Third moment | 75.40 / 74.98 | 80.87 / 83.89 | -9.28 / -14.20 | -20.68 / -34.13 | 2.75 / -33.33 |
| Maximum | 79.79 / 78.37 | 89.05 / 78.69 | -10.42 / -3.94 | -19.25 / -21.15 | -7.03 / -16.67 |
| Entropy | 83.46 / 77.14 | 89.71 / 79.26 | -7.03 / -2.39 | -16.36 / -6.67 | -6.34 / -16.67 |
| Concentration | 83.96 / 83.99 | 87.91 / 90.47 | -6.53 / -7.30 | -16.29 / -16.89 | -5.81 / -16.67 |
| Adjacent | 83.40 / 78.81 | 89.65 / 89.46 | -7.03 / -11.98 | -16.40 / -31.60 | -9.90 / -16.67 |

On May 20 both primary methods were correct on 100 of 103
pairs before file weighting. Only the square-root version
beat all controls on that day with equal file weights.
Removing a single file can reverse its 0.42-point gain.
On May 23 it failed in sw143a_Coda_3 rows 2/3, Coda_5 rows
11/12 and Coda_8 rows 25/27. Each pair reached a PCM rail.
On May 20 even a rail-free pair in sw140a_Coda_2 rows 6/20
favoured the fourth click alone. The opposite happened in
sw140b_Coda_25 rows 73/78. All row numbers include the header.
A second peak search, direct Fourier sums, a dot-product cost
identity and resampling by file counts reproduce all decisions
and reported bounds. New recordings with verified source labels
and unclipped measurements are needed to distinguish continued
path effects from properties of the animal.
