# Where does the Pacific opening comparison lose its label signal?

T-680 · @SeiOkami with Codex · 29 December 2026

[The original comparison](https://github.com/DenisSergeevitch/whales2human/pull/680) reported a 1.076-bit opening-shape advantage for earlier same-clan codas from elsewhere over local other-clan codas, integrating over donor samples. In the swappable subset its exact upper tail was .0185. [The coarse-grid audit](https://github.com/DenisSergeevitch/whales2human/pull/3399) removed marked rows on both sides: the overall advantage remained .9719 bits and the tail rose to .12153. Did removing donor rows change the forecasts, or did removing evaluation rows change the scored calls or the clans that could be exchanged? This is an exploratory audit of a published comparison. There is no assigned caller, listener, or behavioral prediction.

## Input and scope

Use the same [Hersh et al. Pacific table v2](https://osf.io/download/9hwmj/?version=2), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, and the #680 candidate roster of 20 area × clan × year cells on 59 target dates, plus its preceding donor cells. The catalogue groups views by calendar date, and donor years precede target years strictly. No further source material or rows are distributed. No separate data license is listed.

Use complete ISO dates and their calendar year, as in #680, even on the known conflicting year row. Report its influence by rerunning without it. Stop on repeated (date, grpvar, coda_number), treating IDs as text. Keep known area and clan (neither blank nor `#N/A`), at least five clicks and four positive opening gaps. For each of the three successive gap ratios, encode below .90, .90–1.10 inclusive or above 1.10, giving 27 categories. Mark coarse rows by #3399's rule: June 1, 1992 through April 30, 1993 inclusive, with at least one positive ICI and every positive ICI column within strictly .051 ms of a multiple of 5 ms.

## Cross the two deletions

Run four cases: delete coarse rows from neither, only donors, only targets, or both. Apply the minimum 20 calls per area × clan × year cell independently to each side after its deletion. At a target of known area, clan and year, form the two disjoint earlier libraries defined above. Abstain if either is empty. For both predict opening category using the exact expected negative log2 of (category count + .5)/(sample size + 13.5), over all equally likely subsets of size min(200, both pool sizes). Compute this via hypergeometric category counts.

Score local loss minus clan loss, averaging within date then equally across dates. Within area-year exchange complete tested clan labels and their libraries over target cells, holding each target's rows fixed. Discard singleton blocks from the exchange statistic. Enumerate the product of all block permutations. Report mean null gain, observed gain, difference and the fraction at or above observed minus 1e-12.

First use each case's natural eligible cells. Then use only cells eligible in all four, again dropping singleton blocks. Libraries remain fitted on their respective donor sets. The shared case keeps the exchange roster fixed while target row composition can change. Average each factor's two marginal changes in the upper tail on the shared roster. Attribute the remaining natural tail change to roster membership. A component dominates if positive, at least .02, and greater than half the sum of absolute components. Require three shared swappable area-years, otherwise report inadequate support. Report omission of each shared block and any reversal. Verify masks, supports and exact tails independently before interpreting. Run `python -I experiments/s02-crossclan-coarse-target-vs-donor-permutation/check.py PACIFIC_V2.csv`.
