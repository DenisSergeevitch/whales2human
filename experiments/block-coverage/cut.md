# The same 82 checks can cross 5% after a partial cut

T-4227 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**After excluding 25 late assignments, 42 positive and 40 other
blocks would allow 5.424% false certification.** Ending the affected
recording for both roles lowers that risk to 4.706%. The threshold
of 15 faulty blocks survives either change. The roster of blocks
matters even at exactly the same total score.

[Original design](README.md) · [Proof](proof.md) ·
[Calculation](cut.py) · [Aggregate results](cut.txt)

## Why recheck

[@egbred's update to #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
withdraws the advice to retain calls assigned to the other role.
For the original S19A selection find the unique recording with
50 ones and, from 30,625 s inclusive, 25 ones and 34 zeros. Compare
the original list, excluding just those 25 ones and ending the
record before the cutoff for both roles. Each exclusion breaks
the block. Keep singletons. No comparison bridges any removed row.
This is a sensitivity choice. It does not imply every late call was
wrongly assigned.

A local follow-up protocol preceded the new calculations. We knew
the original 4.936% risk and the revised roster sizes from
[#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398).
We predicted a breach of 5% for 42+40 under at least one exclusion.
This page was written after the checks. No recordings were reviewed.

## Main equal-block mean, eight reviewers

Keep the original conditional half sensitivity per exposed reviewer,
eight reviewers, fixed equal weight per block, uniformly randomized
orders within each stratum and the balanced load family from the
[second plan](strata-plan.md). The columns below show sharp worst
risks for the *old* counts on each roster. Minimum sizes apply only
to their respective families. The split in parentheses minimizes
risk at the first passing total.

| Cut | Starts | Positive and other blocks | Sum of scores | Risk at 42+40 | Minimum split total | Risk at 102 uniform | Minimum uniform |
|---|---:|---|---:|---:|---|---:|---:|
| Original | 2,888 | 84 + 137 | 12.062588 | 4.93604% | 82 (42+40) | 4.99008% | 102 |
| 25 only | 2,863 | 83 + 145 | 12.009333 | **5.42398%** | 84 (41+43) | **5.36220%** | 106 |
| Both roles | 2,829 | 83 + 133 | 12.009333 | 4.70577% | 80 (40+40) | 4.73136% | 100 |

Removing the remaining 34 late starts eliminates 12 blocks of zeros.
Each had score zero, so the sum stays fixed. Each also had possible
loss approaching one half. Keeping them changes the sampling fraction
among the nonpositive blocks. The most adverse faulty counts for
42+40 are 7 and 12 on the original roster, 4 and 17 on the partial
cut and 7 and 12 on the full cut. At the full cut 40+40 gives
4.96795%. The best split with 79 checks still gives 5.11285%.
The [output](cut.txt) lists all passing splits at each minimum.

## Checks and limitations

For each roster recompute block scores and the strict capacity
threshold. Enumerate minimal faulty counts in the two strata, then
scan every split through the first passing total. Average the exact
miss probability over all 256 configurations of eight blind or
alert reviewers. Check decisive pairs again by distributing faults
among reviewer loads and the unchecked remainder with integer
coefficients. The original programs on separately rebuilt blocks
gave the same thresholds and risks. No changes were made to the
other contrasts, which require their own calibration.

From the repository root with Python 3.12, pass the local
[S19A input and register](plan.md#input-and-target-fixed-before-scoring)
used in the original analysis. Both input digests are checked.
Credit Assayag, Gero, Paradise and Diamant via the Dominica Sperm
Whale Project and @ormeilu for the register. Terms of the field
table unclear. No source rows redistributed.

```sh
python3 -IB experiments/block-coverage/cut.py "$source" tools/encounters.csv
```

These numbers describe a design on a fixed list. They offer no
estimate of actual reviewer sensitivity, dependence between reviewers
or animal behavior. Select the eligible roster and recalculate before
drawing any audit sample.
