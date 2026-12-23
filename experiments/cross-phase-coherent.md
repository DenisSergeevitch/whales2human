# Does one common delay help match a fourth click?

Post hoc measurement check on the same [S04](../SOURCES.md#s04-may-recordings) links. [Original opening test](cross-phase-plan.md) · [fourth-click test](cross-phase-tail.md) · [level audit](cross-phase-level.md). @ZabelinK with OpenAI Codex. The original prediction failed. This extension cannot rescue it.

**Timing alone recovers all 22 reference links**, even against all eligible clicks in the same excerpt with no supplied clock offset. The best-looking acoustic comparison recovered all 22 in closed groups, 20 in both directions with other fourth marks and only one in both directions against every eligible click. It is unsafe to call the later sound background. These tests give no evidence of improved event linkage over timing, listener identity or reception.

## What was already known

An independent reanalysis first checked whether three pairwise opening delays could come from just three apparent arrivals. For positions 1, 2 and 3, require the lag for 1 against 3 to equal the sum of those for 1 against 2 and 2 against 3 modulo the 2,048-point circular grid. Enforcing this identity gives six correct orders instead of seven. A single-sample closure tolerance is exceeded on eight of 22 timing-linked orders at their separate maximizing lags. This test constrains the score. It does not measure a clock error or assert that maximizing phases mark actual arrivals.

A new comparison looked at the five post-mark windows in rank four. With a symmetric Hann taper, requiring one delay and constant phase offset across windows recovered 18 of 22 one-to-one links instead of 11. The choice followed inspection of alternatives, including recording offsets, mean subtraction, tapering, peak constraints and assignment scores. Do not treat 18/22 as performance on a new sample. The 22 candidate links were already established using the complete marked timing. Both excerpts came from the same two tags on 20 May 2018.

For each matched pair of candidate series take the five corresponding 4 ms snippets beginning 4, 8, 12, 16 and 20 ms after the fourth mark. Using the original 60 bins in a padded 256-point transform, let Q(w,k) be A's unit complex coefficient times the conjugate of B's at window w and bin k. Missing phase contributes zero. At each circular delay multiply by the corresponding phase ramp and average over bins to form the complex number z(w,d).

* The original score averages the five separate maxima of |z(w,d)|.
* The common-delay version maximizes the mean of |z(w,d)| over d.
* The coherent version maximizes the magnitude of the complex mean of z(w,d) over d. This last rule is the one that yielded 18. It cannot discard a separate phase offset in every cut.

All three scores use the same cuts. Pairwise concordance and total-score assignment test different things. Count when a three-way cycle outperforms the correct links even though each of the three two-way exchanges loses. In the mean-subtracted late result with independent lags this happened for four of 70 such triples in the first excerpt and one of 246 in the second.

The exploratory checks already tried were the five earlier cuts, raw and centered spectra with and without taper, keeping relative amplitudes per cut, all four rotations of B's cut positions, reversing samples inside each B cut, removing possible clips, removing three contested links, dropping one cut, bounding the circular delay and shifting each file's cuts together by at most one sample. The 18 links became nine before the mark. One rotation tied the first excerpt. A coherent match can come from shared sound other than the marked click.

## Further checks fixed after seeing those results

1. An unknown phase response common to all five windows need not be a linear ramp. Average Q over windows first and then take its magnitude separately for each bin. Average the magnitudes. This is invariant to fixed, arbitrary per-bin phase factors. Evaluate the before, after, rotation and reversal controls on the Hann cuts.
2. Fit one delay and one complex phase only on the first, third and fifth post cuts. At that delay project the mean complex score of the other two cuts onto the fitted phase. Repeat on the pre-mark cuts, the rotations and sample reversal. This separates estimating the nuisance terms from scoring the comparison. The fit is interleaved in time. No causal forecast is being tested.
3. Check numerical agreement with an independent assigner, the circular-delay identity and the ordering of the first three scores for every tested pair. Preserve every result. Do not select a replacement rule.

## Results of the two additional checks

The comparison allowing one consistent phase per frequency gave **22/22** assigned links and 114/114 pairwise wins on the late Hann cuts. This is a striking diagnostic in a hand-selected task. It uses no delay search. It compares temporal changes of phase, bin by bin. The alternative odd-to-even prediction of a single common delay and phase gave 14/22 assigned links. Neither result is evidence of a stable channel or a new encounter.

| On the nine and thirteen supplied series | Arbitrary fixed phase per bin | Fit one delay and phase on three cuts, test on two |
| --- | ---: | ---: |
| Before the fourth mark | 4, 3 | 2, 4 |
| After the fourth mark | 9, 13 | 7, 7 |
| Rotate B windows by 1 | 9, 7 | 3, 4 |
| Rotate by 2 | 5, 1 | 4, 5 |
| Rotate by 3 | 6, 3 | 2, 3 |
| Rotate by 4 | 9, 4 | 4, 3 |
| Reverse B samples per cut | 0, 2 | 2, 0 |

## Additional falsification after 22/22

For the fixed per-bin rule alone, keep all settings at five cuts, Hann and the original bins. Independently recompute the agreement by comparing every pair of within-tag phase increments and solve the assignment again. Check minimum assignment and swap margins and nearest neighbors in both directions. Reorder inputs to detect ordering dependence. Compare all 120 permutations of B's five windows, including identifying ties with the ordered result. These are descriptive controls on autocorrelated windows. They are not randomized trials. Repeat the score after per-cut centering, with no taper, and with one-sample offsets by file. For a test with no fit on the scored cuts, estimate the arbitrary bin phases from the three odd windows and project the two even ones onto them. Include before, rotations and reversal.

The supplied roster already presumes one matching partner per call. Challenge that restriction separately using all rank-four marks in the same four excerpts with the same ±24 ms of audio and no other mark within 26 ms. Require no agreement in annotated role, rhythm or order. Score the top partner for each of the 22 reference links among those candidates in each direction and report mutual first choices, ties and coverage. The reference links are the known positives. There are no reliable negatives among the extra candidates, so this cannot establish specificity. Do not select another slot or preparation on failure.

### Additional controls fixed before trying the larger rosters

The 22 post assignments are known. Before scoring the extra candidates, also allow every eligible annotated click of **any rank** in the opposite excerpt, with the same coverage and exclusion rules. Separately pool both opposite-tag excerpts. Where clipping matters, drop every candidate touching either full-scale rail in ±24 ms. Show both query directions. Count a strict success only when the reference score exceeds every alternative by more than 10⁻¹². A mutual result needs both directions. Compare the first- and second-ranked gaps and show a temporal magnitude rival that uses only the five Hann-windowed DFT magnitudes, normalized to unit length across all five cuts and frequencies. Keep every failure.

For a background challenge move the fourth mark in each linked series by an identical signed offset on both tags. Use ±.25, ±.50, ±1.25 and ±2 seconds. Require full ±24 ms coverage and no annotated mark at all within 26 ms on either tag, then repeat with 100 ms clearance. Compare against the original post scores on precisely the same subset of reference links within the excerpt. Show all counts including empty subsets, global assignments and swaps. Fewer than six surviving candidates is limited support, following the original late comparison. No pooled significance estimate. A quiet selection may favor different conditions than a call. Unmarked windows can still contain sounds or rolling reverberation. Matching an offset on both tags also reuses their original relative alignment.

### Separate candidate-set and assignment effects

The independent within-tag phase-increment check recovered both complete permutations. It found 14 mutual first choices within the supplied groups, 13 among all eligible fourth marks and two among all eligible clicks. Before computing a larger assignment, preserve the original one-to-one requirement by optimizing a rectangular matrix with every reference query and all eligible opposing candidates. Do this separately in each direction and report how many reference links remain. Compare with the corresponding mutual first choices, preserving these denominators. Do not select calls by the preferred direction.

### Timing and confusion checks added after seeing the larger assignments

The rectangular assignments recovered the same reference link in both directions on 20 of 22 among fourth marks and only one among all ranks. This corrects the directional shorthand in the earlier protocol. Both counts were intersections. The original closed groups can be matched perfectly by sorting on time. Before further scoring, compare a time-only match on the fourth-mark alternatives in each excerpt. Sort queries and candidates separately by fourth mark. Match all queries in order to distinct candidates, skipping candidates if needed, minimizing the sum of absolute timestamp differences after estimating one unknown additive offset. Try all candidate-minus-query differences as offsets. One of them is a median for any fixed assignment. Use integer samples and report the full range of correct counts over tied optima. Fit from scratch in each direction, without clock calibration from the known pairs. This only tests the information in chronology with an assumed common time scale.

Classify the any-rank errors in each excerpt by whether the wrong click was in the right annotated series. Repeat after scoring a series by its maximum over eligible clicks and assigning distinct series. Longer series have more chances. Test for exact copies of the ten 4 ms snippets per endpoint elsewhere in any of the four audio streams, and overlap on the same recorded tape. Compare the intersection of perfect window permutations across excerpts. Also perturb the paired cuts independently by up to one sample per mark, all 81 combinations on each two-link exchange. Check the worst two-link margins separately from the whole assignment.

## Results on the larger candidate sets

Timing alone gave **22/22 in each direction** even when competing fourth marks were included. The two fitted B minus A offsets were +71,434 and −1,096,471 samples at 60 kHz, with total absolute residuals of 928 and 1,173 samples. These are excerpt offsets with propagation folded in. Ordered dynamic programming and exhaustive enumeration of the candidate subsets agree. The reference links already depend on temporal agreement, so this is a benchmark for recovering those labels.

For the phase-per-bin score, each cell below gives the number of correct links out of 22. The two directions query A against B and B against A. “Both” requires the same link recovered in both searches. The joint assignment requires distinct candidates within each excerpt's query group, even when candidates from both excerpts are available.

| Opposite-tag candidates | First A→B | First B→A | Both | Assigned A→B | Assigned B→A | Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Supplied group | 18 | 15 | 14 | 22 | 22 | 22 |
| All fourth marks in excerpt | 18 | 14 | 13 | 21 | 20 | 20 |
| Fourth marks across both | 14 | 12 | 10 | 19 | 17 | 17 |
| Any marked click in excerpt | 6 | 5 | 2 | 6 | 4 | 1 |
| Any marked click across both | 5 | 5 | 2 | 5 | 4 | 1 |

The two excerpts offer 13 and 17 fourth marks on B, 14 and 22 on A. Allowing all ranks gives 82 and 78 on B, 95 and 116 on A. There were no tied first choices. With any rank in the same excerpt, assignments land in the correct series 15 times each way, 11 in both. Scoring whole series by their best click and assigning distinct series gives 14, 18 and 13 respectively. A shared context within a series can help even when the matched click is wrong. Excluding rail hits leaves 19 supplied pairs, with 19, 17 and two bidirectional assignment successes for the supplied set, fourth marks and all marks within the excerpt. Magnitude cosine gets six of 22 even on the supplied set.

### Which sound matters?

With 26 ms clearance and the same surviving queries in the two conditions, the marked comparison gets every assignment right in each subset. Moving the cuts by 1.25 or 2 seconds in either direction recovers at most two per excerpt out of nine and 12–13. At +250 ms an unmarked comparison recovers **6/6 and 5/13**. Requiring 100 ms clearance leaves zero and 12 examples, with four recovered in the latter. The replay lists all offsets, including unsupported comparisons. No pair among the 440 pre and post snippets overlaps within a file. None recurs sample for sample elsewhere in the four decoded streams. These checks leave shared sound, reverberation, pulse timing and editing effects possible.

The fixed per-bin rule recovered 13/22 without taper, 20/22 after centering alone and 22/22 with Hann whether centered or not. Four of 120 B cut permutations match every reference in the first excerpt and two do in the second. Only the original order does so in both. Fitting each bin's phase on odd cuts and testing on even cuts recovers 20/22, seven before the mark, 14, 8, 13 and 12 on rotations and one on reversal. These comparisons reuse the same recordings.

For the earlier single-delay coherent rule, removing clips gave 17/19, removing the three contested links gave 15/19 and doing both gave 15/17. The raw, centered and centered Hann counts were 9, 14 and 18 of 22. Retaining relative amplitudes gave 14. Bounding delay to ±0.5 ms, ±0.1 ms or zero gave 20, 11 and 12. One dropped window left 17–18, a one-sample shift per file 16–18. Reversal gave one and the four rotations yielded 10, 6, 2 and 10.

### What survives timing perturbations?

The per-bin assignment beat the runner-up by 0.040775 and 0.006332 in summed score. Rerunning after independent input permutations, and evaluating the same phase agreement via within-tag phase increments, verified the scores. For each bin, the squared magnitude of the sum of five unit phasors is five plus twice the sum of cosines of their ten pairwise phase differences.

All 114 two-link comparisons survive one sample of independent mark error in either direction. A further cycle check, also suggested by independent review, proves the complete assignment survives too. Make nine states for each link i by taking every pair of shifts on A and B. For each edge from a state of i to one of j ≠ i charge the correct score at i minus the crossed score using i's A and j's B at the indicated shifts. Every wrong permutation decomposes into directed cycles. Allowing a cycle even to revisit a link at a different shift enlarges this set. Floyd–Warshall with no empty walks gives minimum cycle costs of 0.032799 and 0.002277, both positive. The result is limited to ±1 sample per mark, about 17 μs. A shift moves all five snippets together.

Phase invariance applies to multiplying each **already cut** frequency coefficient by a fixed unit factor across the five cuts. A physical filter acting before windowing can move sound across cut boundaries. The analysis cannot attribute the signal to an individual source, a particular acoustic path or perception by a whale.

## Further timing control

After observing the fourth-mark timing result, use the same unknown-offset ordered timing match against every eligible annotated click within the excerpt. Keep the 22 fourth marks as queries in each direction. This changes only the distractors, giving the timing benchmark the identical task where phase recovered just one reference link in both directions. Use dynamic programming alone for these larger sets. Report bounds over ties.

The time-only match again recovered **22/22 in each direction**. Across all optimal ordered matches it gave the same links, offsets and absolute errors. Both methods have a timing-selected query group and a guaranteed partner among the candidates. The comparison cannot estimate how well either method rejects absent partners.

## Replay

Use the seven S04 sheets and four corresponding audio files for A15, B19, A16 and B21 as listed in [the pinned manifest](sensor-shape.sha256). Set D to the directory containing the files and DECODER to a trusted local FLAC executable. The [standalone script](cross_phase_coherent.py) requires NumPy and Python with assertions enabled.

```sh
python3 -I -B experiments/cross_phase_coherent.py "$D" --decoder "$DECODER"
```
