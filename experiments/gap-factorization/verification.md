### Verification by partitions of the frequency slots

[Checker](check.py) · [Synthetic tests](test-check.py) · [Independent check plan](check-plan.md)

The even side has two zero frequencies and three opposite pairs represented by (2,2), (1,−1), (1,1). The odd side has four opposite pairs represented by (2,1), (1,0), (0,1), (1,2). Multiply by h throughout. Every assignment to the six nonzero even slots has the same (n−6)(n−7) completions, so those two slots can be removed before averaging.

For a block B of slots, sum the row phases at the **sum** of the frequencies in B. This counts assignments with one row shared inside the block. Multiply by $(-1)^{|B|-1}(|B|-1)!$ and recur on the remaining slots, always choosing the block containing the first remaining slot. Divide by the falling factorial for the number of nonzero slots.

Why does this count exactly the distinct assignments? For any assignment, the allowed blocks must stay inside its classes of repeated indices. Within each class the coefficients add up to the sum of signs of permutations, since a block of size b can be a cycle in (b−1)! ways. The sum vanishes in every class of size at least two by pairing permutations that differ by a transposition. A singleton contributes one. This argument works even when two different records happen to have identical values.

The independent check uses the source bytes and compares the original row numbers and both estimates per cell. At each h the typed rosters contain 5,427 Pacific rows in 121 cells and 5,140 Dominica rows in 118 cells. Dropping the type stratification changes the roster as well as the template assumption. Reapplying the minimum size leaves 6,626 Pacific rows in 126 cells and 5,496 Dominica rows in 83 cells. In total there are 926 cell and panel combinations. Unit resampling uses increasing ISO date labels. The small test compares the result against all 40,320 assignments of eight rows on each side and verifies invariance to row order and to affine trends dependent on the rows.

### A finite-sum benchmark for the simulation

For the plug-in estimate, group the assignments by the partition of slots having equal row indices. Each partition with k blocks allows n falling k assignments. Its expectation is the product of the population characteristic functions evaluated at the block sums. Sum and divide by $n^m$ for m nonzero slots. Under the stated ten-call three-point generator this gives **−0.000409930187** at h=1 by finite summation. The distinct-call expectation is exactly zero. The synthetic script also checks the summation for a two-call example by enumerating all four possible datasets. Its 10,000 synthetic ten-call cells give means −0.000040 for the distinct-call estimate and −0.000324 for the plug-in estimate, with simulation standard errors 0.000297 and 0.000160. Both are within one simulation standard error of the finite-sum calculations.

~~~sh
E=experiments/gap-factorization
python3 -I "$E/check.py" PacificCodas.csv DominicaCodas.csv
python3 -I "$E/check.py" PacificCodas.csv DominicaCodas.csv --compare "$PRIVATE/cells.jsonl"
python3 -I "$E/test-check.py" --simulate
~~~

Omit --simulate for the short exact tests alone. The optional --cells output contains private roster diagnostics.
