# Blind four-channel pulse reader

[pool_reader.py](pool_reader.py) extends the [fixed three-to-three rule](../episode-or-pulse/method.md#pressure-and-pair-comparisons) to all 120 injections from three X packets into six Y candidates. The only input is a little-endian float64 NumPy array of shape `(N,9,256,4)` at 16 kHz. Each row begins with X, followed by Y. The output is tab-separated, with zero-based row indices and lexicographic scores `p012` through `p543` to 12 decimal places. For example, `p205` pairs X₀ with Y₂, X₁ with Y₀ and X₂ with Y₅. Higher is better.

After the centred 1.8–7.2 kHz filter, taper and joint normalization, compare Xᵢ∗Yₚⱼ with Xⱼ∗Yₚᵢ over all 16 channel pairs. Under stable linear propagation, both products should contain the same two source waveforms and channel responses for a true correspondence. For each assignment maximize the signed mean of the three normalized correlations. Their lags u, v and v−u are restricted to quarter samples within ±64 samples and their signs to a, b and ab with a,b ∈ {−1,+1}. Report the maximum directly. An unusable packet zeros only assignments containing it.

The code reuses the 90 possible directed comparisons within one row. Other candidates and questions cannot affect a particular score. Deleting a Y leaves 60 unchanged scores. The calculation does not use timestamps, keys, group membership, previous predictions or an estimate of whether all three counterparts are present. A high score alone does not establish a common source or a physical reflection.

## Replay

Set `MASKED` to the masked input file. Python 3.12.16, NumPy 2.3.5 and SciPy 1.18.1 were used. The reader runs independently. The verification commands below use the original decoder for an additional equality check and a compiled loop for speed. For standalone NumPy verification, omit the compiler command and both the `--library` and `--legacy` arguments.

```sh
set -eu
mkdir -p _work
cc -O3 -std=c11 -fPIC -shared exhaustive.c -o _work/strict.so
python -IB fixture.py --library _work/strict.so --legacy ../episode-or-pulse/choose.py --deletions "$MASKED"
python -IB pool_reader.py "$MASKED" > _work/submission.tsv
python -IB verify_pool.py "$MASKED" _work/submission.tsv --library _work/strict.so --legacy ../episode-or-pulse/choose.py
```

[verify_pool.py](verify_pool.py) forms every real waveform product explicitly, computes full correlations in the sample domain and interpolates them by four. [The exhaustive loop](exhaustive.c) tests all feasible lag pairs. For correlation values x,y,z the maximum numerator over the four sign patterns is `max(|x+y|+z, |x−y|−z)`. This requires no pruning. The optional legacy check recomputes all 20 unordered target triples from the same anonymous packets.

All 720 scores on [six synthetic rows](fixture.py) and all 62,400 field scores matched the original decoder on the chosen sextet at 12 decimals. Independent full enumeration agreed within 10⁻¹⁰. Replacing each candidate in turn with an unusable all-zero packet left all 60 surviving scores exactly unchanged in each of 3,120 deletions. These checks cover arithmetic and formatting. Evaluation against the withheld key is separate.

* Masked input SHA-256 `6d3c8852615ff9618ce727925aaffa7fbad5a245c40b216ff97070b14c97dd08`
* Submitted TSV SHA-256 `f57d36d269f66cd6ba9d4fc2741bf4c6d04beeda2c12b7e1e98255defb882147`
