# How much can the labels tell us about nearly simultaneous starts?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · methods check · @ZabelinK with OpenAI Codex · 21 December 2026

**Erase the names on the retained [S01](../SOURCES.md#s01-dominica-dialogues) calls in [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002). The annotated start and end times and a limit on the number of labels suffice to guarantee more cross-label starts within half a second than the shift model predicts on average.** This holds separately for the pooled early and pooled late halves. It holds even when we recompute the shift mean under each new assignment. The direction of change from early to late can reverse.

The key assumption is that two overlapping codas cannot carry the same label within a half. All original halves meet it. This is a rule for a sensitivity analysis. We do not know the true callers or whether the labels were assigned using timing.

The 39 sections include repeated views. [All 16 ways to keep one view per known duplicate group](#one-view-of-each-repeated-exchange) retain the guarantee on 35 sections. The largest guaranteed extra allowance rises from four to five labels per half.

## What stays fixed

[#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002) by @sergey-nechaev, revision `13ccd13f`, tested a build-up of synchrony. It found 232 early pairs against about 120.5 after shifting, then 180 against 108.2. Build-up failed. We reuse that question's measurement, split and seven development dates. See the [sequence of exploratory checks](co-onset-plan.md).

* Group by REC, order by start then source order, split by count, extra middle call early. From 3,030 codas in 153 sections exclude 60 sections with a single label, then reject at the first failing half, early before late, testing active labels before duration. This removes 49 sections for fewer than two active labels and five for spans shorter than 20 s.
* In the 39 remaining sections retain a local Whale label if it occurs at least three times in that half. This leaves 1,096 early and 1,055 late codas out of 2,191. Both the roster and its boundaries use the supplied labels. After selection, forget the labels except for their count k in each half, from two to five.
* Use the measured interval from start through the sum of the interclick intervals. A later start strictly before the last click overlaps. Simultaneous starts overlap. Let any label cover any set of nonoverlapping codas, with at most k labels per half. Keep every selected start. No identity need carry across halves. Label counts may change and we do not rescreen. Some examples below impose stronger rules.
* Count each unordered pair with different labels and start difference ≤ w once. For the reference, independently shift each resulting label's entire train by a signed uniform 2 to 10 seconds, each sign equally likely. Wrap on the half's first to last retained onset. Compare **linear** distances after wrapping. Keep the assigned labels through shifts, with no second overlap filter. E is the expectation, C the observed count. Pool by summing both over sections before dividing.

## What the assignments cannot change

At w = .5 s all 412 near pairs on these halves crossed the supplied labels. Of them **405 overlap**, so they must cross labels under any allowed assignment. Their timing also shapes the shift reference. The upper bound below allows even the least favorable assignment at each point of the integration separately.

| Window | Half | C supplied | E supplied | C at least | E at most¹ | C/E at least¹ |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| .25 s | early | 126 | 60.008 | 125 | 72.416 | 1.726 |
| .25 s | late | 108 | 54.323 | 108 | 69.143 | 1.562 |
| .5 s | early | 232 | 119.787 | 228 | 144.733 | **1.575** |
| .5 s | late | 180 | 108.450 | 177 | 138.187 | **1.280** |
| 1 s | early | 346 | 238.601 | 321 | 289.564 | 1.108 |
| 1 s | late | 290 | 216.118 | 270 | 276.425 | .976 |

¹ Bounds rounded outward, using the pointwise calculation alone. The 1 s late failure is real. A [reconstructed assignment](co_onset_bound.py) gives **270 against 270.375259**, keeping k and ≥3 starts per label in every late half. It changes the group sizes. The exact E is 17304016548308247 / 64000000000000.

At .5 s the ratio bounds stay above 1.46 and 1.22 after dropping any one date, and above 1.52 and 1.27 on 31 sections using only tags 106a, 114b, 119b, 061b, 078a, 085a and 090b. Returning to all 39 sections and retaining rare labels as well, the bounds exceed 1.54 and 1.22. Ending each call at its penultimate click still forces 225 and 175 pairs, above the same pointwise upper bounds. Even allowing 83 early and 38 late same-label overlapping **pairs** across the respective rosters would leave the two half-second inequalities strict.

This is a pooled result. For deployment day codes 061, 078, 085, 090, 106, 114, 119 in order, early bounds rounded to nearest are 1.31, 1.98, 1.82, 2.41, 2.10, .60, 1.27. Late they are 1.18, 1.13, 1.70, 1.37, 2.22, .67, 0. Some dates are inconclusive. Tags can cover the same exchange. These are deterministic bounds on these annotations, with no sampling interval or guarantee about a tail probability.

### How many more labels could we allow?

The pooled early count exceeds even the mean from shifting every mark independently, 200.250. Late this unrestricted mean reaches 182.210 against 180 when each mark gets its own label. Adding the same allowance to k in **each** half gives a sharper answer.

| Extra labels allowed | Late upper bound on E | Late C and E in one assignment |
| ---: | ---: | ---: |
| 0 | 138.036 | 177 vs 135.901 |
| 1 | 157.386 | 177 vs 154.419 |
| 2 | 167.304 | 177 vs 164.083 |
| 3 | 173.139 | 177 vs 170.145 |
| 4 | 176.852 | 177 vs 173.980 |
| 5 | 179.161 | **177 vs 177.118** |
| 6 | 180.600 | 177 vs 178.208 |

Four extra labels still force excess. Five suffice to lose it. The upper bounds here round up after exact partitioning on halves with ≤11 starts. This refinement followed a loose bound of 177.380 at four extra labels. The ordinary greedy search first found a counterexample at six. We then added five and tried 128 orders per late half. Its exact E is 22671106272661851 / 128000000000000. The selected example uses a singleton label in 15 halves and has a smallest group of two in 12 more. The cutoff at four applies only to the fixed roster with no new frequency floor. It does not estimate the number of animals.

## What can change

For the trend use the parent's different statistic D, the equal-section mean of late minus early log[(C+.5)/(E+.5)]. Exact integration gives −.20642 on the supplied assignments, compared with about −.195 in the original simulation. The active label set changes in 13 sections. Using whole eligible half spans gives −.18045. Retaining only common active labels on those spans gives −.16346 over 35 sections. Removing the first early and last late retained starts on fixed original spans gives −.12651. Neither proposed control halves the magnitude. Counting all near pairs on the retained marks, ignoring labels and giving individual starts independent uniform phases on the full retained span L, gives −.19513. Here each pair has probability w(2L−w)/L². This last comparison changes the reference too.

Now choose different legal assignments for each half to raise late and lower early log ratios. We can reach **+.01666** at .5 s while keeping all k labels and at least three starts each. Conversely, with every label's count and every near pair fixed, two-label swaps move D to −.10078 or −.34513, changing 923 or 937 of 2,151 labels. We found no reversal in that stricter search. Holding counts fixed would leave a uniform full-circle shift mean unchanged. With restricted shifts, which starts share a label also matters. These are deliberately selected examples. They do not measure error rates.

## One view of each repeated exchange

[@siriusfreak's review of #1002](https://github.com/DenisSergeevitch/whales2human/pull/1002#pullrequestreview-6446454990) identified four repeated views. [@abarsegov's follow-up](https://github.com/DenisSergeevitch/whales2human/pull/1002#issuecomment-7922920932) already integrated signed shifts, compared opening cuts and evaluated all 16 selections with one recorder per repeated exchange. Their corrected offset matters for one March 31 match. We reproduce their counts and extend the comparison to all permitted assignments. Analytic shift means and the sensitivity to repeated views are prior work.

On the 39 sections, compare opposite tags on the two flagged dates, using approximate B minus A offsets −1449.7 s for 090 and −1870.16 s for 119. Center on the median difference within .25 s of that offset. Pair sorted starts greedily within .1 s, recenter on the median paired difference and repeat. Keep matches covering at least 95% of the larger section. This recovers four disjoint pairs. It is a reconstruction of those groups, not a survey of all duplication.

Choose one section in each pair. The 16 possible 35-section rosters overlap heavily. They are alternative ways to count the same material.

* On the original labels the .5 s counts are 216 early and 173–174 late. On **every** roster, 212 early and 170–171 late are forced. The smallest lower bounds on C/E are **1.536 and 1.274**, rounded down. Even after dropping any one additional date, the minima exceed 1.46 and 1.21.
* D ranges from −.1805 to −.1652. Carrying the three-or-more-per-label construction over to these rosters gives positive D from +.0560 to +.0726. The 1 s late counterexample also persists on every roster, with C falling 3.287 to 3.910 below E.
* The four-extra-label guarantee survives every selection. **The five-extra-label example fails on every selection**, leaving C above E by .759 to 1.410. The initial bound cannot decide that case. A further calculation below establishes that the late count beats the mean by at least .05508 even at five extra labels across all 16 selections. Early is already safe without a cap. The same 128 attempts with six extra labels give late C below E by .051 to .698 on every selection. Thus **five** is the largest common extra allowance on the 35, compared with four on the 39.

The separate 31-section check keeps one device per date and loses even unpaired sections. Neither check supplies independent behavioral replication.

## Proof and computation

On each retained span L ≥ 20 s, each shifted onset covers two disjoint arcs with unit density divided by 16 s. Split at every arc endpoint. For two elementary intervals let x and y count the covering onset indices by label and X and Y their totals. The ordered cross-label density is

    (XY − x·y) / 16².

Distinct labels shift independently. Terms within the same label are removed, so we never assume independence within a train. Multiply by the area of each interval rectangle within |t−s| ≤ w, sum and divide by two for pair order. The [implementation](co_onset_bound.py) uses integers in microseconds, summing twice the area. For intervals [a,b] and [c,d], take H(w)−H(−w), where

    H(z) = (z+d−a)₊² − (z+d−b)₊² − (z+c−a)₊² + (z+c−b)₊².

For an upper bound minimize the dot product. If m indices cover both cells and l and r cover just one each, write x = h + u, y = h + v with totals m, l and r for h, u and v. For fixed h start at a minimum and put all l entries on a cheapest label given v. Then put all r on a cheapest label given u. Each step is linear and cannot increase the cost. The two chosen labels can coincide or differ. For each case minimize

    ∑ᵢ [hᵢ² + (uᵢ+vᵢ)hᵢ] + u·v.

Take the m smallest successive increments 1+uᵢ+vᵢ, 3+uᵢ+vᵢ, … across labels. They increase within each label, so this allocation is feasible for the cell pair. Allowing unrelated allocations elsewhere can only raise the integral bound.

For small halves subtract from the independent-every-mark E the least total same-label pair probability. Partition recursively by trying every nonoverlapping subset containing the first remaining mark, then the complement with one fewer label. Singletons cost zero. For examples, assign each call to a legal group and improve one at a time using within-group sums of the near indicator minus pair probability. Use both signs and retain the original as a candidate. The three-start version also improves the original and the low C−E solution without letting a group fall below three. The count-preserving search instead takes the best legal pair swap for up to 500 improvements. No claimed optimum uses these searches.

### Refining the five-label check on the 35 sections

Our first upper bound was inconclusive there. We added a [post hoc lower bound on removed weight](co_onset_price.py). Work in integer twice-area units. Write pᵢⱼ for the weight if two marks shift independently. A legal single-label group S removes cost(S) = ∑ pᵢⱼ over pairs in S. Choose **any** integer prices aᵢ for the marks and compute

    P = max over legal S of (∑ᵢ∈S aᵢ − cost(S)).

The empty group makes P nonnegative. Every partition into at most K groups then removes at least ∑ aᵢ − KP. Subtract this lower bound from the independent-every-mark mean in the same units. The code tries multiple price vectors, keeping the strongest valid bound. Neither convergence nor optimal prices are required.

For each price vector we need the true maximum P. On late halves of 12–40 starts, enumerate compatible additions to S. Increments only decrease as more starts are added, so prune if even the sum of all positive increments cannot improve the best value. On the 365-start half, split indices in zero-based order into [12,227) and its complement in cyclic order for speed. Dropping cross-block costs and allowing K labels in each block weakens the guarantee. Within a block keep the best value for each set of earlier selected marks that could still affect the remaining choices. Skip any nonpositive addition. The future cannot make it more attractive. On all other sizes retain the previous bounds. Both solvers are checked against small exhaustive searches. This extra calculation only concerns the late, five-extra-label comparison on the duplicate-resolved selections.

## Prior evidence and limits

[#129](https://github.com/DenisSergeevitch/whales2human/pull/129) by @vezmenov already showed that timing can explain label separation, including a construction assigning tracks from timing. [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) tested shared activity. [#218](https://github.com/DenisSergeevitch/whales2human/pull/218) by @TeaOwl held starts fixed and exchanged labels. [#765](https://github.com/DenisSergeevitch/whales2human/pull/765), [#895](https://github.com/DenisSergeevitch/whales2human/pull/895) and [#248](https://github.com/DenisSergeevitch/whales2human/pull/248) by @weals-theater cover track counts, boundaries and pooling. [#902](https://github.com/DenisSergeevitch/whales2human/pull/902) studied co-onsets and arrival direction, [#395](https://github.com/DenisSergeevitch/whales2human/pull/395) and [#714](https://github.com/DenisSergeevitch/whales2human/pull/714) checked competing recorder evidence and [#980](https://github.com/DenisSergeevitch/whales2human/pull/980) varied whole-track roles. Here the new result is a bound over **all** permitted assignments with the signed-shift mean recomputed each time. [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027) studies broader dependence on whole exchanges with a different wrap and shift law. No bound here applies to that law. This is an independent analysis of [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002)'s sample.

It remains possible that whales actively coordinate. Common activity, missed marks, duplicated recordings or annotation boundaries could also cluster starts. The split uses future information. This calculation identifies no listener, direction or meaning. A stronger test would fix caller identity independently of timing, use continuous coverage and ask whether one caller's entry predicts another's next mark beyond shared activity and its own clock.

## Inputs and replay

Use [S01 Dominica dialogues](../SOURCES.md#s01-dominica-dialogues) by Pratyusha Sharma and colleagues, Dominica Sperm Whale Project and Project CETI (2024). Put revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e` file `sperm-whale-dialogues.csv` in `$D/S01`. The code repository provided no standalone license at this revision. The S01 ledger records the checksum-identical Zenodo dialogue file under CC BY 4.0. No data are bundled. The [reader](co_onset.py) checks SHA-256, preserves exact onset ties and rounds only the summed end upward to a microsecond to compare strictly with integral microsecond starts.

```sh
python3 -I -B experiments/co_onset_bound.py --test
python3 -I -B experiments/co_onset_price.py
python3 -I -B experiments/co_onset.py "$D"
```

CPython 3.13, standard library, assertions enabled. Expect two test messages and 13 JSON lines. The first includes the main result and earlier checks. The next two change width, followed by all labels, penultimate clicks and eight larger caps. For .5 s and 1 s on the original roster, `single_views` gives the range over the 16 selections. Check `late_refined` at five extra labels and `late_example` at six. Both fields give the observed count less the shift mean, using a lower bound and an explicit assignment respectively. The 1 s and five- and six-extra-label lines fingerprint the late examples by hashing sorted REC, space, comma-joined decimal labels and LF for each section. No manual outcome choices. Codex wrote the scripts and analysis. Checks include exhaustive small assignments, a second integration by trapezoids and an independent reconstruction of the roster and the two late counterexamples.
