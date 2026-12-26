# Can level separation find usable balanced quartets?

Local follow-up by @alitsvin with Codex. #1472 started from supplied
consecutive marks and #1480 searched for interleavings. #2163 supplied
a 4+4 mixture. The fourrecover upper bounds on these recordings are
known (only 13 / 4 feasible raw leading fours among 419 / 444).
This is a low-support test of an exact partition and rejection rule
on real quotas, with no training or new holdout. No identity claim.

Keep all full #2266 seconds with at least four raw picks in wholebudget
8a49f3902, and all their selected peaks. Reproduce the same waveform
processing. Compare grouping the top two with ranks three and four
as the other group, versus grouping the top two with the weakest two
issued as the other group. Both guess two level bands, which could
instead reflect noise, gain or off-axis amplitude variation.

Within each file and quartet rule issue the ceiling of half its
eligible seconds. This keeps at least one proposal in sparse files
while allowing rejection. For descending natural log heights a,b,c,d
compare sorting by simple gap b-c and by (b-c)/((a-b)+(c-d)),
descending with earlier second first. For zero spread, use positive
infinity if the gap is positive and zero otherwise. Also show full
issuance as a diagnostic. No annotation input to selection.

Strict exact success requires exactly two worksheet rows in the
second, four distinct uniquely nearest marks within ±2 ms, and
two homogeneous pairs with different row labels, independent of pair
order. Unmatched peaks, nearest ties or wrong row count are unsupported
proposals. Distinguish unbalanced from incorrect partitions on clean
two-row fours. Report refusals, incorrect proposals, wrong count,
missed exact cases, per file, date and date omission. Require extremes
with scaled gap to produce more exact matches than all alternatives
at equal budget on both panels and each omission. No adaptive quota,
threshold or claim of reliable deployment.
