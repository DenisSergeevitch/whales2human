# GAL-SST implementation choices before scoring

21 December 2026 · @yes-i-like-pina-coladas with Codex

The [frozen protocol](PROMPT.md) governs. These choices specify implementation details before fitting or inspecting any association. Input availability, one-to-one day joins, block sizes and identical-vector counts were checked already.

- Use the supplied CSV precision. Use natural logarithms and population standard deviations with weights normalised to one in each training set. Report the temperature coefficient both per training standard deviation and per °C. Both have the same sign. The decision uses the median per °C. Relative improvement divides the difference of the two overall losses by the overall baseline loss.
- Use NumPy Generator with PCG64 and seed 20261221. In each of 1,999 iterations, visit blocks in ascending (year, clan) order. Draw one scalar integer uniformly from 0 to block size minus one. Rotate the chronological series right by this many dates. Keep ties at full numerical precision and include them in the upper tail. Refit for each fold. No draws will be discarded.
- For the stronger spatial baseline add squares of log(1 + km), absolute latitude separation and absolute longitude separation to both models. For the repeat check use unique interval vectors in both the histograms and inverse sample sizes, preserving the original pair list. In the Regular-clan deletion, retain all other eligible blocks and reweight the remaining years. Both time controls use the indicated single day.
- Report pooled hierarchical-weight Pearson correlations with raw and log distances and day gaps. Keep all pair forecasts and identify the biggest absolute misses and the greatest increase in squared error. The uncertainty checks use full year deletions and circular shifts. Seven overlapping training folds do not support treating pair-level errors as independent observations.
- These are sensitivity analyses of one question. They cannot rescue a failed primary prediction. The result uses the historical sample and cannot establish within-individual changes or a communicative function.
