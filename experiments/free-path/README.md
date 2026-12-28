# Replaying T-3345

[Result](../../theories/current/free-path.md) · [Plan](plan.md)

## Inputs

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale
  Project field recordings. Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant, [Exploring statistical relations between coda sequences
  of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026). [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The source code license descriptions differ and separate dataset terms
  are unclear. Keep the external inputs outside the repository.
* [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) ·
  @lemonleks' [pair catalogue](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Save the whole file as pairs.csv
  with LF endings. No source tables distributed.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
```


## Three checks

Point D at the external directory containing S19A/ and pairs.csv.
Bash and Python 3.12.16, standard library only. From repository root:

```bash
set -eo pipefail
E=experiments/free-path
for name in verify_free pooled_dp upper
do
  python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

* [verify_free.py](verify_free.py) reconstructs marks in integer
  units of 10⁻¹⁶ ms. Its match-rank recurrence is the plan's
  skip lattice with stretches of skips evaluated in one step.
  A binary search finds possible next B marks. Reflection
  in time gives backward intervals. Each fit is checked by
  extracting an explicit matching and testing all its inequalities.
  [Output](verify_free.txt) includes all variations. The optional
  second argument names a new JSON file for the possible, forced
  and skippable sets (zero-based sorted positions).
* [pooled_dp.py](pooled_dp.py) implements the plan's literal
  recurrence. Given each primary count from the other solver,
  independently check feasibility there and infeasibility one
  higher. Check equality of complete support sets, including
  every allowable omission. [Output](pooled_dp.txt).
* [upper.py](upper.py) uses a separate fractional reader. It
  verifies explicit sorted witnesses by their omitted positions
  (zero-based) and proves impossibility one higher by coloring
  potential matches. [Output](upper.txt). The simple first-fit
  coloring was added after seeing the last case resist the
  depth bound. It certifies the same answer as branching.

OpenAI Codex with @weals-theater. Separate agents implemented
the independent match-rank and color checks. Sorted exhaustive
tests include 800 for the literal recurrence and 807 plus 7,350
for the rank sweep. Unrestricted permutations were compared in
412 plus 7,350 cases. Test cases can overlap. These are software
checks on small inputs, never additional encounters.
