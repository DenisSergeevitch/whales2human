# Where does the conclusion change if the alternating sequence can restart?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

A follow-up after the main comparison. For 2,888 retained binary
labels the literal order at ten seconds needs 1,389 hidden marks,
or 1,101 at the 5% correction allowance. At a two-second reset the
no-edit cost of 267 already meets 75%. We saw 1,106 singletons there.
The planned conclusion stands for its specified unit only.

1. Keep the same ordered input, exclusions and dates. Break at the
   same mandatory boundaries (ties, unknowns and REC changes). Otherwise
   join each adjacent edge whose gap is at most h seconds. Sweep h
   across exact observed positive gaps. Find the smallest h at which
   the **minimum** 3M + D exceeds N at zero and 5% correction budgets.
   Report both sides, not a rounded threshold. Prove monotonicity and
   use binary search. Repeat 5% for the alternative view, all date
   omissions and all linked-group omissions. Include h=2 and 10.
2. A different denominator charges only *interior* transitions:
   E is the sum of max(0, remaining length minus one) over blocks
   **after** discards. Test E/(E+M) ≥ 75% jointly across blocks,
   requiring E>0. Thus maximize E−3M, equivalently add one per
   retained successor and subtract three if its label repeats.
   This removes the free first label per block. Check h=2,10,30
   and the same two budgets on the main and alternate panels. Report
   inadequate if the initial edge count does not exceed twice the
   correction budget (would no longer guarantee E>0). Monotonicity
   is not claimed here. Report the actual score, not an optimized
   retention ratio. Give a separate check on small synthetic cases.
3. For both views tabulate counts of equal labels over listed adjacent
   edges for gaps in (0,2], (2,10], (10,30] on the fixed input, and
   across dates. Descriptive explanation only. No switching-rate
   estimate. Sequence breaks and time spans were chosen by analysis,
   not measured biologically. No new primary decision or p-value.
