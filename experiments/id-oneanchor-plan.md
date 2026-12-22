# Does one set of early tracks suffice?

Remove #1631's requirement for grouped early marks on AMAR705.
There is no selection on any second-receiver outcome. In every
#1612 20-second block with two or more AMAR384 tracks having at
least five [2,7) marks, test all [12.02,16) marks. Keep *all* these
seeds in the comparison and denominator even when no lag is found.
Use 14 transfer pairs as primary, six screen pairs separately.
Use the same frozen clock, labels and spectral veto as #1631.
Report also singleton windows, outside marks and each day omission.

Primary baseline chooses the nearest median 384 spectrum within
twice its seed radius as defined in #1631 (twice the median distance
of individual seed marks to their median). Primary two-recorder rule
also requires one agreeing delay hit within 10 ms. For each seed use
only the strongest eight channel 2 peaks per file second on 705
for both intervals. Estimate the delay from [0,10) by #1615
2.5 ms votes on a ±2 s grid, resolving ties toward zero. Require
four hits, 70% agreement and a two-vote margin beyond 20 ms.
Use no later clicks to change the lag. As controls shift the later
prediction by 0.5 s, and replace sparse peaks with pooled track
times throughout. Mask the true seed and re-run choice for known
marks. Record delay alone, agreement without radius and all errors.

Require >=90% precision, >=30% recall of represented marks,
<=5% outsider and masked acceptance, improved precision over
baseline on every day omission with >=3 dates, and more correct
answers than the shift. Count zero coverage as failure. These
are exploratory proxy labels, with no confirmed individual names.
