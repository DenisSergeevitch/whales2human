# Independent exact confidence-limit certificate

The shared nondecreasing confidence rule can meet the three empirical acceptance goals on the fixed W, E AC panel. Its exact optimum correct-acceptance rate under the two error budgets is **125023/212058 = 0.5895698346678739**. This follows from an independently checked upper certificate and a feasible mixture attaining that bound. The result uses outcome labels from this finite, reused panel, so it is an optimistic in-panel feasibility/optimality calculation, not a held-out classifier or a result about recognizing natural absences.

## Replay

Python 3.9+ standard library only. Use `references.tsv` from the independent pool audit, plus the sealed 12-decimal W score table and the two primary certificate files. No primary optimization code or primary answer key is used.

```sh
python -B verify_limit.py INDEPENDENT_REFERENCES W_SCORES WITNESS_TSV CORNERS_TSV OUTPUT_JSON
```

Optional exact comparisons against the published scalar and rectangle reports:

```sh
python -B verify_limit.py INDEPENDENT_REFERENCES W_SCORES WITNESS_TSV CORNERS_TSV OUTPUT_JSON --bounds BOUNDS_TSV --joint JOINT_TXT
```

The verifier reconstructs each of the 660 five-member trials directly by deleting a single Y position from the original 120 injection scores. It computes the largest and second-largest scores using integer ticks of 10⁻¹², the winning assignment and its correctness from the independently reconstructed truth. The rule always rejects margins ≤10,000 ticks (10⁻⁸). In this panel all 660 are nonambiguous. The complete and incomplete branches each have exactly 330 trials and exact hierarchical weight one. Reference weights are independently rebuilt by day, file, case and reference cardinalities and divided by three for each omission in its branch.

## Upper certificate

A correct trial of weight w with confidence point (score, margin) may send nonnegative mass m to an error trial whose two coordinates are **both** at least as large. For any common monotone acceptance function g, its matched accepted mass is at most m times the destination's acceptance probability. Summing this inequality over edges, using the verified outgoing capacity of each correct vertex, and allowing all unmatched correct mass to be accepted, bounds the weighted correct rate by

`unmatched + missing_price × missing_acceptance + wrong_price × wrong_acceptance`.

The witness uses the rational prices 143/102 for missing and 0 for wrong complete acceptance, and the integer scale 59,376,240. Every one of the 191 edges has positive mass, originates in a correct nonambiguous trial and ends in a nonambiguous error dominating it in both confidence coordinates. The 120 correct and 101 error vertices satisfy their outgoing and price-scaled incoming capacities exactly. The total weighted correct mass available is 147013/194040. The matched mass is 9151927/29688120, leaving unmatched mass 952933/2120580. Applying the allowed missing rate 1/10 and wrong rate 1/20 gives the exact upper bound 125023/212058. No estimated or visually rounded coordinate is used.

## Achieving the upper bound

For each rule, accept a nonambiguous trial iff at least one of its listed corners has both coordinates less than or equal to that trial's confidence coordinates. This is a union of upper rectangles and is monotone. Each rule's mixture weight is counted **once**, not once per corner. The rational verifier recomputes all 660 trials under both rules.

| Rule | Corners | Weight in mixture | Correct | Missing | Wrong complete |
|---|---:|---|---|---|---|
| High | 16 | 4843/7140 | 38849/64680 | 31403/291060 | 115/2156 |
| Low | 17 | 2297/7140 | 329621/582120 | 24263/291060 | 25/588 |
| Mixture | | 1 | **125023/212058** | **1/10** | **4699/94248** |

The mixture's wrong rate is about 0.049857822, below 0.05. Its missing rate equals 0.10. This lower construction equals the upper certificate exactly. The lower rule alone also meets all three goals (correct ≈0.56624, missing ≈0.08336, wrong ≈0.04252); thus feasibility does not require randomization, although the certificate proves the optimal value among all possibly randomized monotone rules. A randomized rule applies its common acceptance function to a confidence point, not knowledge of a trial's date or outcome.

## Scalar and single-rectangle restrictions

Exact enumeration of the empty prefix and every prefix ending after a distinct margin or score reproduces all 48 published scalar rows, including every date omission, largest feasible prefixes and the secondary ≥0.50 target checks. The best common scalar margin threshold gives correct 164863/582120 (0.283211), missing 7/72, wrong 1/63. The best score threshold gives correct 29971/116424 (0.257430), missing 107/1078, wrong 1037/29106. Neither reaches 0.50 correct even after relaxing the missing-error budget while retaining the wrong budget. The held-day 95th-percentile calculations also reproduce the earlier margin result (50 correct, 12 missing, 0 wrong) and the score result (39 correct, 20 missing, 10 wrong), using exact branch weights.

Exhaustively searching 154,276 threshold combinations (including the empty action) for one upper rectangle gives optimum correct 128239/291060 (0.440593), below 0.50. The independent representative has threshold ticks (901882672276, 5004977282), missing 2671/29106 and wrong 4/99. The published threshold pair (901882672276, 4645504082) has exactly the same optimal correct and missing rates with wrong 67/1386, also within budget. The difference is only which equally optimal rectangle is retained. The smallest missing rate for a rectangle reaching at least 0.50 correct under the wrong budget is 43787/291060 (0.150440). Thus the shape of the more general monotone acceptance region matters on this finite panel; a single rectangle or scalar threshold is too restrictive for the specified goals.

Exact results and input hashes are retained in [limit.json](limit.json). The certificate applies only to these 660 fixed top assignments, exact weights, the nonambiguous gate and monotone functions of these two confidence statistics. The optimization has access to the labels of its own panel. It supplies neither a prospective decision rule's accuracy nor a limit on models using other context, acoustic information, emission evidence or source identities.
