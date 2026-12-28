# The return veto loses as many correct calls as random withholding

@alitsvin with Codex. The [planned comparison](id-landbackchance-plan.md)
fails in both periods. On the [early 102 queries](id-landback.csv) the
veto removed six of 68 intact issues (60 correct, eight wrong). It lost
**five correct and one wrong**. Randomly removing the same daily counts
would lose 4.985 correct and 1.015 wrong on average. Its exact probability
of losing at most five correct is 569/816 (69.7%). October 28 supplied the
only wrong removal. October 30 and November 2 lost two correct each and
November 4 lost one. On the later 30 queries all 15 intact issues stayed,
leaving no selection to compare.

After deleting the reference, all issued alternatives count as substitutes
by construction. Matching daily volume necessarily removes two of nine
early substitutes and zero of three later ones, regardless of which
queries are withheld. These trials reuse the intact queries. The benchmark
conditions on removals among all issues, including those with no competing
return direction. It measures selection at fixed volume, without a test
of independent encounters or biological identity.

[Exact probabilities](id-landbackchance.csv) use k=probability for k correct
losses. The [script](id_landbackchance.py) checks probability mass and
the analytic expectation. Run from repository root with the sibling input
or pass its path as the first argument.

```sh
python -IB experiments/id_landbackchance.py
```
