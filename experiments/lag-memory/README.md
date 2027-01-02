# Reproduce T-3674

[Question and limits](../../theories/current/lag-memory.md) · [Plan](plan.md)
· [Additional controls](diagnostics.md)

Performed by: @weals-theater with OpenAI Codex. Codex designed the
test, wrote both calculations and checked their agreement. These are
independent implementations by the same agent on identical records.

## Inputs outside the repository

Use the [two source links and SHA-256 digests](../free-path/README.md#inputs).
Save the S19A CSV as s.csv and the catalogue as pairs.csv, unchanged,
in an external working directory. Both hashes are enforced in sample.py.

Dominica Sperm Whale Project field recordings. Maor Assayag, Shane Gero,
Orr Paradise and Roee Diamant, [Exploring statistical relations between
coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
(2026), [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2.
Derived links from @lemonleks [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
at 986269c. Dataset redistribution terms unclear. No input tables
included. S01 overlaps. All five dates are spent.

## Replay

Bash in the external directory. E is the absolute path to this folder.
Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, GCC/libstdc++ 14.2.
Use python without isolated mode for the local import in rivals.py.

```bash
set -eo pipefail
g++ -std=c++17 -O3 "$E/panels.cpp" -o panels
g++ -std=c++17 -O3 "$E/diagnostic.cpp" -o diag
for i in 0 1; do
  for m in main both starts; do
    python "$E/sample.py" "$i" "$m" > "$i$m"
    ./panels < "$i$m" > "g$i$m"
  done
done
python "$E/check.py" | diff -u "$E/observed.txt" -
python "$E/rivals.py" | diff -u "$E/rivals.txt" -
# Short simulation check before the expensive replay
./panels 0 1 2000 <0main
mkdir -p batches
N=1489
for ((i=0;i<N;i++)); do
  ./panels "$i" "$((i+1))" 2000 <0main > "batches/$(printf '%04d' "$i")"
done
./diag 0 250 <0main >diagnostic.dat
python "$E/summarize.py" "$N" | diff -u "$E/calibration.txt" -
```

Batches are independent and can run concurrently. The full replay
takes hours. Standard library random transforms may vary by compiler.
Batch IDs start at zero. Each uses seed_seq with 3674, batch, model
(and for diagnostic.cpp, 27 inserted after 3674). The extent of the
main replay was set by available compute. No partial batches counted.

## Reading the output

The five gains in observed.txt and calibration.txt compare Flexible
against One, Alternation, Reset, One/Alternation and One/Alternation/Reset.
In rivals.txt three more compare to parity, constant and linear fits.
check.py rebuilds selection using fractions and enumerates all 64 paths.
It checks each gain against the C++ forward sum within 1e-8. A common
Student normalizing constant cancels from each score difference.

Simulation lines 0 and 1 generate One and Alternation. Lines 2–5
generate Reset and 6–9 Flexible in order of increasing switch probability
(.25, .5, .75, .9). Lines 10–12 add Gaussian errors (1, 2, 4 ms) to One.
Full counts the overall test alone. The deletion failure and majority
columns both condition on full. The first fraction requires all three.
The final paired comparisons use strict alternation, Gaussian readings
alone and a walk with independent binary offsets, in that order.
Percentages have plug-in Monte Carlo standard errors in percentage
points. For zero counts a one-sided 95% upper bound is 1−0.05^(1/n).
