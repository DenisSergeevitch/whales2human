# T-4936 · Paired rhythm selection

@eugeneasib with OpenAI Codex · 29 December 2026 · [#4936](https://github.com/DenisSergeevitch/whales2human/pull/4936)
· [Result](../../theories/current/rhythm-selection.md) · [S4936M](../../SOURCES.md#s4936m)
· [First commit](https://github.com/eugeneasib/whales2human/blob/d4fefc8b54d54e0bdede5f73b63b43a0b61208af/experiments/rhythm-selection/plan.md)

## Reproduce

From the repository root, the quick check uses only the Python standard
library and [the saved counts](results.txt).

```sh
python3 -IB experiments/rhythm-selection/check.py
```

Expect 8.30 and 10.125 percentage points. The script reconstructs both
detectors' four-cell tables from the joint counts, reconciles the misses,
checks each mode omitted and verifies the selection bound by enumeration.

For a replay from scratch use CPython 3.12.16 on Linux x86-64, NumPy 2.3.5,
SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3 and threadpoolctl 3.6.0.
No data files, network access, model downloads or manual labels are needed.

```sh
out=$(mktemp)
python3 -IB experiments/rhythm-selection/replay.py > "$out" &&
    diff -u experiments/rhythm-selection/results.txt "$out"
```

[replay.py](replay.py) generates the entire training set in memory and checks
the SHA-256 of its five feature columns as a contiguous little-endian float64
array. If numerical versions cause a mismatch, report the environment and
the digest before interpreting other differences. Do not replace the target
digest to obtain a pass. Four worker processes generate signals.

## Inputs and denominators

The [plan](plan.md) fixes the signal model, scoring and uncertainty. Only
the two W2 schedules come from the earlier [#4801 design](https://github.com/eugeneasib/whales2human/blob/d871d184829b209f3a163b6bc38cba0194ede2e9/experiments/one-outcome-rhythm/plan.md).
The generator, classifiers and all summaries here are original synthetic
work. No external recordings, annotated clicks or field outcomes are used.

- The same 13,500 training pairs fit both classifiers once. U uses two
  extra template features. S was chosen in earlier local work. Here S is
  fixed and the program makes no claim to choose the best baseline again.
- Seed 72061229 is exploratory. The local development comparison already
  included both W2 orders, both P5 orders and the two constant-gap forms.
  Seed 91341702 was scored only after the plan and replay code were committed.
- Each panel has 4,000 independently generated scenes. Each scene has
  one common background without the train and six versions with it.
  That makes 28,000 unique windows per panel. The paired test uses 4,000
  scenes. Never count either the six insertions or the four microphones
  as independent replicates.
- FP and FN count false positives and false negatives out of 4,000 each
  before any rejection. The last column is descriptive, with each model
  keeping its own top 6,400 of 8,000 windows by confidence. Different
  accepted sets cannot replace the full paired test.
- Each `joint` line gives mode, parity, then the counts for masks 0…15 of
  the two W2 orders at full coverage. From low to high the bits represent
  S forward, S reverse, U forward and U reverse. Each row sums to 500.
  All-zero masks are retained. The final decision line concerns the
  planned threshold only for the second seed.

On the new panel the extra reverse advantage was 14.0, 9.4, 9.1 and 8.0
points in ordinary, weak, impulsive and echo conditions. In the stronger
echo stratum both detectors found both orders in all 500 scenes. The
effect need not appear in every stratum. No uncertainty about retraining,
site changes or biological variation enters the simulated interval.

## Selection bound

This additional sensitivity analysis was motivated by the exploratory panel.
Restrict to correctly detected targets at full coverage. Each retained
insertion receives one vote. A scene has the same binary label in both forms.
Let a and b count detected forward and reverse insertions, c the intersection.
Here b ≥ a. The two retained background distributions are uniform on their
respective sets. Their overlap mass is c/b, so the largest possible absolute
difference in label frequencies is 1 − c/b. Assigning 1 only on reverse-only
scenes attains it. The two best in-sample constants reduce mean squared error
over the single pooled constant by

```text
a b / (a + b)^2 × (p_forward − p_reverse)^2.
```

The identity follows by separating the within-order errors from the error
of the two order means around the overall mean. [check.py](check.py)
instead sums squared losses directly. It also enumerates all 16 binary
assignments to the four modes. The maximum over mode-specific probabilities
in [0, 1] occurs at binary endpoints because the frequency difference is
linear before squaring.

For U the unrestricted ceilings are 0.006223972 and 0.007505754 on the
exploratory and fresh panels. Restricting the labels to the four modes
gives 0.000076990 and 0.000092522. Restricting the samples to the same
detected scenes in both orders forces zero for any such label.
These are constructed finite-sample maxima. No behavioral labels enter
training. No out-of-sample behavior forecast is evaluated.

## Checks and limitations

Codex designed and implemented the test. A separate local implementation
regenerated the new waveforms from the same recipe, enumerated the allowed
template alignments, refit from previously saved synthetic training features
and reproduced all 128 joint cells and 48 error counts for the new panel.
Both paths share the generator design, hyperparameters and classifier library.
The two scripts included here provide a from-scratch replay and a separate
arithmetic check on the summaries. The latter uses stratum variances and
gives an approximate normal interval of 8.833 to 11.417 points on the new
panel, close to the planned bootstrap interval of 8.875 to 11.400.

The synthetic setup has known direction, a clean noise prefix, one sampling
rate and a narrow training period. It says nothing about the direction of
selection in a new array or a particular species. Only the planned difference
on the second seed has a decision threshold.
