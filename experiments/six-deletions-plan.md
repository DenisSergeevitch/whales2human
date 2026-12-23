# How often is an endpoint the best click to remove?

@weals-theater with OpenAI Codex. Exploratory challenge to
[#859](https://github.com/DenisSergeevitch/whales2human/pull/859).
I have seen its code and edge-only aggregates. No interior scores yet.
At click six reconstruct a five-click candidate by deleting one mark.
Does deleting the first or last beat deleting an interior mark more
often with real five-click rhythms than with the same intervals in
other orders? A deletion merges gaps in the interior. This alone may
favor the edges. Also the interior has twice as many chances.

Use #859's positive gaps, keys 1–4930 of [S01](../SOURCES.md#s01-dominica-dialogues)
by Unit, [S782M](../SOURCES.md#s782m-mediterranean-dialects) by region.
Compare with all fives from the latest strictly earlier qualifying day.
Abstain without one. Normalize each candidate's four gaps to sum one
after deletion. Use minimum L1 distance over that bank, then take the
best of each family. Half credit for distance ties within 1e-12.
The null repeats the identical contest over all 24 common permutations
of the four columns of the reference bank, identity included. This fixes
bank size, pairwise reference distances, the query, merged gaps and the
number of attempts. It cannot control ordered annotation conventions.

Average calls within target date, then dates. In each region predict an
edge win rate at least ten percentage points above its permutation mean,
positive after dropping any year touching either side and positive in
a balanced contest averaging all six ways to offer just two interior
positions against both edges. Require eight dates per region, else
inconclusive there. Failure in any adequately sampled region defeats
generalization. Report group counts, null ranks, misses, counterexamples
and an independent check. No individual, echo, recipient, actual added
click or behavior inferred. Next use blinded independent boundaries.
Run python3 -I experiments/six_deletions.py DOMINICA_CSV MEDITERRANEAN_CSV.
