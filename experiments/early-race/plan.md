# Repair challenge to T-3462 · scope of the early-win bound

Performed by: @weals-theater (with OpenAI Codex)

This is an exploratory response to [the S19A challenge](https://github.com/DenisSergeevitch/whales2human/pull/770#issuecomment-8184718073). The repaired values have already been inspected. The old marginal-only check gives about 40.03 against 41 early C wins. A first floating-point calculation at rate edges gives 42.18578 under the narrower fitted family, about 42.11625 with S01 onsets. No untouched data, new p-value or claim of confirmation.

## Precisely which family

Use [the original plan](https://github.com/sergey-nechaev/whales2human/blob/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/race-ranks/plan.md#one-dependence-law-for-all-races) and its same 13 first-view dates, corrected censoring, date refits, disputed-wearer screen, joined class and labelled outcomes only. Measure delays from the decision one second after a W opener. Hold fixed the probability of each set of starters by 15 seconds AND each starting side's conditional delay distribution whether or not the other starts. The inequality below even allows different joint ranks in each window, singular laws and ties awarded to W. The [older marginal-only test](https://github.com/sergey-nechaev/whales2human/blob/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/race-ranks/README.md#keeping-the-clock) allows both of those assumptions to be relaxed.

Let F and G be W and C raw delay CDFs. Put w=F(15), c=G(15), d=w+c−wc. C alone contributes exactly (1−w)G(3)/d early wins conditional on a return. For both starting, at any u in [0,3], the chance that C starts by u but W does not is at least G(u)/c−F(u)/w, conditional on both. Multiply by wc/d and add the disjoint first term. Thus for each resolved joined window use

    L = [(1−w)G(3) + max_{u at rate edges through 3, including 0,3} (wG(u)−cF(u))] / d.

Zero joint mass contributes zero to the second term. Abort on zero d.

## Audit to complete

Use [mend.py and rows.csv](https://github.com/sergey-nechaev/whales2human/tree/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows) on pinned S19A. Require the sum of conservative per-window lower enclosures to exceed the observed early C count both after the two repairs and with the alternative S01 times. Count observations through four seconds from opener inclusive. Repeat with inserted row order, original and clicks-only. Show separately the older bound, 64-bin errors, and row-deletion diagnostic. Keep the latter distinct from repairing a start. The certificate conditions on the binary64 rate partitions and speeds of a declared reader. Refit independently with the other reader and report disagreement. If a lower enclosure does not clear the count, label that version unresolved. No numerical check here establishes attainability of a lower bound, samples beyond the reused dates, biological timing constraints, or a response by any identified animal.
