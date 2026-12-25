# Can we count the second seven clicks as another call?

[T02](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory measurement audit

**Leave this event unresolved.** The delay between two seven-click sequences is about 52 ms. Even if every selected peak were accurate to 0.10 ms, two moving emitters and one stationary emitter with changing scattering paths could both reproduce the times. Under explicit motion limits a single flat mirror could not. The recordings do not establish that level of accuracy. Our planned attempt to distinguish the sequences by waveform failed.

## The question behind the pair

On 20 May 2018 [#485](../current/echo-assignments.md) flagged rows 7 and 8 of sw140a_Coda_15. Both rows are labelled nonwearer. On recorder B, **sw140b_Coda_19 row 7 has Focal = 1**. The worksheet credits that early train to the whale wearing B. No separate B label is available for the late train. Adding delays measured after row 7 of sw140b_Coda_19 to the earlier A clicks predicted all seven marks of the later A row within 2 ms. [#1087](../current/paired-snr.md) found possible sound for that row on B without confirming a role. These are the same recordings. An animal repeating another's timing and a single sound arriving twice lead to very different counts of possible replies.

We asked whether changes from one click to the next are shared between the early and late sequences. A stable path could preserve such changes. A different emitter could also follow the same rhythm, and continuing sound could join nearby windows. We had seen these examples, the delay result, [earlier waveform ambiguities](late-replica.md) and [the phase comparison](https://github.com/DenisSergeevitch/whales2human/pull/1403). The [initial plan](../../experiments/seven-repetition-plan.md) preceded the new assignment scores. The geometry and spectral tests below are follow-ups.

D and L mean early and late. A and B label recorders. For AD, AL and BD find the largest absolute deviation from the local mean within 2 ms of the mark. BL has **no separate mark**. Search 40–65 ms after BD. Every search will find something. In each L train one search window contains an alternative over 90% as large, more than half a millisecond away. One AL peak is 92 samples (1.53 ms) from its worksheet time. Measured delays range from 51.37 to 53.37 ms. A change of locator need not be a timing error of that size. The two rules may even choose different pulses.

## Does the sound identify the order?

Take five successive 4 ms cuts beginning 1 ms before each peak. For each frequency measure how consistent the phase difference is over the five cuts. Average over frequencies and then over the four combinations of early and late recorders. Apply every one of the 5,040 assignments of the seven later positions to the seven earlier ones. Rank the original order, counting ties against it. Also count original links preferred by both ends without forcing an assignment. The units are seven positions in **one selected event**. The four combinations and alternative assignments give no independent replications or significance level.

| Comparison | Original order rank | Correct in best assignment | Mutually preferred |
|---|---:|---:|---:|
| AD with BD, early control | 547 | 2 | 1 |
| AL with BL | 2,081 | 1 | 1 |
| Early with late, same recorder only | 758 | 0 | 0 |
| Early with late, opposite recorder only | 278 | 3 | 1 |
| Early with late, all four comparisons | 87 | 4 | 1 |

The early control needed rank ≤252. The all-four score needed rank ≤50 and five mutual links. All six adjacent trades lost to the measured order but swaps 2↔5, 3↔5 and 5↔7 won. Each pairing had positive gain over random assignment and the combined gain stayed positive after any single deletion. Shifting each group by up to one sample gave ranks 56–147. Other 20 ms windows beginning at −21, +3 and +24 ms gave ranks 1,805, 105 and 588. All 5,040 assignments tied on level. Spectral shape ranked 1,124.

All seven planted orders ranked first with seven mutual links when copying each recorder's own D into L background at equal RMS. In the [channel check](../../experiments/seven-control-plan.md) the two same-recorder terms passed all seven, and the two opposite-recorder terms passed none. Swapping the origin of the planted sound swapped which terms worked. Literal copies are an easy calibration. The earlier background also contains one A worksheet mark, and the +24 D and −21 L controls share samples. A second phase rule comparing all 21 **changes between clicks** gave rank 3,541. Neither rule can separate one source from two here.

## A striking match depends on where we cut

In a comparison chosen after scoring, the **log power spectrum 3–7 ms after each peak** ranked the original order second. Only swapping the last two won. All single deletions ranked first or second of 720. A full-scale BD sample in the original phase window lies outside this cut. Removing a linear trend over positions gave rank 4. Using no taper gave 1,180. The upper and lower halves of the band gave 8 and 138. Only one original pair was mutually preferred.

The [selection check](../../experiments/seven-shape-plan.md) let every possible order choose its best cut. Among 49 common starts from −24 to +24 ms, 93 orders could reach the top two. Let the early and late starts differ and exclude the one pair sharing samples. **2,486 of 5,040 orders** could reach the top two somewhere in the 2,400 remaining window pairs. All reached the top 50. Across the four combinations of ±1 sample shifts, 2,468–2,480 reached the top two. Overlapping cuts, repeated signals and selection prevent interpreting these counts as probabilities.

A separate [timing check](../../experiments/seven-delay.md) moved each pair of measured delays together and cut the sound again. The original timing produced the strongest gain over other orders. Among 513 substitute sets of earlier peaks, 46 matched or beat the original order rank, but none ranked first for timing. Moving the late cut by one millisecond each way sent timing rank to 3,818 and 4,936. Selecting the peaks from the very signal being matched can reward this precise centering. An independent event with the cut and locator fixed in advance would be informative.

## What timing can rule out

The [geometry and proofs](../../experiments/seven-geometry.md) check all 28 centers. These are conditional calculations with constructed point sources. Distances, speeds, acceleration limits and clock errors are assumptions. We do not know the paths, whether both tags saw the same emitted feature, or whether the selected peaks are the arrivals of interest.

| Model | Result for these peak times |
|---|---|
| Constant offset per train, equal clock rates | Smallest worst error is 30⅓ samples per mark, about .506 ms. At this tolerance a stationary mirror, two simultaneous sources and two staggered sources all fit. |
| Constant offsets, allowing rate differences | Minimum 30 local samples, attained with a rate difference of 50 parts per million. The spread in B's delays alone forces this minimum. |
| One fixed specular plane, moving endpoints | At .10 ms error the implied acceleration reaches at least 11.42 m/s² for some endpoint, above the 5 m/s² cap tested here. By .30 ms this bound vanishes for the recentered peaks. The A worksheet times still impose 5.017 m/s². |
| Two moving direct emitters | At .10 ms under the cap, at least one of positions 3 and 5 needs an emission lag of at least 35.49 ms. Smooth example paths fit all marks with lags 44.35–52.43 ms. |
| Stationary source and tags, fixed scattering sites | At .10 ms exactly six sites suffice and are necessary if one shared site dominates each position. The model assumes which site dominates. |

The last three checks use constant sound speed ≥1,450 m/s and constant clock rates within 100 parts per million. Moving points have speed ≤15 m/s. The calculations do not predict other arrivals, radiation direction, amplitudes or which paths a recorder would resolve. They also allow coordinated sequences prepared in advance. Even a positive emission lag would leave the direction of influence unknown.

[Tiemann, Thode, Straley, Folkert and O’Connell (2006)](https://doi.org/10.1121/1.2335577) compared observed arrival patterns with acoustic propagation models to localize whales. Our small constructions ask which explanations are still possible for selected peaks with no independent track. They cannot assign likelihoods to those explanations.

**Next test.** Keep #485’s ambiguity flag on both annotations. Seek an independent date with known source positions, depth and receiver motion, and enough channels to predict extra arrivals before opening the waveforms. Require a successful cross-recorder calibration and check for the other paths the model predicts. Counting this pair as an independent reply now would presume the answer.

### What changes if the early click is from B's wearer?

The first moving example ignores that label. Both tags and L reach about **14.7 m/s**. L passes about **1.26 m** from A. D's distance to B changes from 11.6 to 4.24 m, incompatible with a rigid attachment.

After review we fixed D to B and lowered every speed cap to **5 m/s**, keeping accelerations below 5 m/s². Both models can still reproduce all 28 centers within 0.10 ms. With D always 3 m from B, one stationary source and six scattering sites suffice. A two-emitter fit with that same fixed distance brings L within **19–20 cm** of A. With a 5 m offset, the closest pass is **22–23 cm**. These are fitted point paths. They cannot establish a plausible passage for two animals with bodies.

Under the direct model and these motion limits, L must be within **2.025 m** of A at its fourth emission. Whether another fit could avoid the much closer passes above remains open. See the [distances and exact checks](../../experiments/seven-geometry.md#what-if-d-must-stay-with-tag-b).

## Reproduce

See the [six commands](../../experiments/README.md#seven-early-and-seven-late-clicks) for the two pinned worksheets and two local mono FLAC files from Gubnitsky, Mevorach, Gero, Gruber and Diamant, Project CETI and DSWP [S04](../../SOURCES.md#s04-may-recordings). Codex wrote the study. Separate calculations checked the peaks, assignment ranks, timing and trajectories, including a direct integration and exact rational inequalities. No source material is redistributed.
