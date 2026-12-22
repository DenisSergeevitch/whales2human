# When two trains fit the gaps, which peaks were marked?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#972](https://github.com/DenisSergeevitch/whales2human/pull/972)
found complete peak trains after shifting all click times by the
same few milliseconds. On May 20 its median energy already picked
the marked train over +17 ms in 126/126 pairs. We have seen those
counts, not the all-rival comparisons below. Test 17 ways to pick
the marked train against the strongest rival for each rule. These
are acoustic checks on previously studied files. The target is a
mark on the sheet. A different peak could be another pulse, another
source or an echo. No statement about a direct path or a listener.

Use the exact S04 files, row eligibility and extended energy picks
of #972. Up to eight marks. Require the complete zero-shift train
and at least one different complete rival at integer shifts from
−25 to −3 and 3 to 25 ms inclusive. Collapse identical peak tuples.
Compare without using the offsets. Score one only for a strict
win over all rivals, zero for any tie. Random choice is 1 divided
by the number of distinct trains. Other rivals are earliest first
peak and largest median of the 13-sample detector energies.

In integer 60 kHz PCM first differences let x be the 61 samples
centred on the chosen peak, E their sum of squares, c the middle
13 samples. Larger should identify the annotated train. Use the
median over marks for features 1–13:

1. Fraction of E in c (primary).
2. Maximum absolute sample of x.
3. E.
4. Maximum squared sample divided by E.
5. Sum of fourth powers divided by E squared.
6. Negative second temporal moment of squared x about its centre,
   divided by E.
7. Sum of absolute samples of x.
8. Ratio of energy in c to energy in the preceding 48 samples plus 1.
9. Ratio of energy in c to energy in the following 48 samples plus 1.
10. Energy after c minus energy before c within x, divided by E.
11. Squared first difference norm of x divided by E.
12. Negative absolute sum of x divided by the sum of absolute samples.
13. Fraction of adjacent samples with strictly opposite signs in x.
14. Smallest E among marks.
15. Negative range of log E.
16. Mean adjacent cosine similarity of absolute x.
17. Negative mean absolute change in log E across adjacent marks.

Use equal file weights within each day. At least 30 rows and two
files per day. Require strictly better than random and both alternative rules
on each date. Retire if at or below any control on either supported
date. To advance also require these gains on every file omission
and at the 95% lower limit of a paired file bootstrap
(9,999 draws, seed 46972). Otherwise leave comparative superiority
unestablished. Report head-to-head wins, misses, a sensitivity
excluding any train set with a 16-bit rail in any used window
and the subset with a rival starting earlier. Verify calculations
independently. Files may share encounters. Two dates and a screen
without a multiplicity correction cannot establish transfer.
