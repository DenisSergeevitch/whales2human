# A perfect echo ranking can still miss 197 of 200 replicas

[Plan](plan.md) · [Code](align.py) · [Counts](align.csv) · [Original test](../../theories/current/shared-echo-path.md)

**Filtering before alignment rescued the ranking under the original
synthetic drift. The detection target failed.** In each trial the rule
learns the stereo response from two known direct and delayed arrivals.
For clicks three and four it filters the direct waveform, then allows a
separate time shift and sign in each channel. Both candidate windows
are given. A paired win means the echo scored higher than a substitute.
A call means a candidate cleared a threshold on its own.

| Drift, 200 pairs | Paired wins | Echo calls | Substitute calls |
|---|---:|---:|---:|
| Signed filter from #3118 | 50 | 0 | 0 |
| Unfiltered alignment | 197 | 159 | 84 |
| Filter then align | 200 | 159 | 0 |
| Filter then align with the wrong direct click | 193 | 160 | 24 |

Each cutoff used the 155th highest of 193 fixed-path echo scores after
excluding both donor components in either role. No drift score entered
calibration. The combined rule also ranked 200/200 on fixed paths,
calling 158 echoes and zero substitutes. Both panels fell below the
required 160 calls. Removing any one of 100 components left a drift
advantage of two or three wins over unfiltered alignment in 196 pairs.
The [independent replay](ind.md) used augmented least squares and explicit
shifts. It agreed on all counts.

## Where the apparent advantage breaks

* [Delay alone](factor.md) cut signed wins from 200 to 41 with noise
  held fixed. Polarity alone left 192. Either change eliminated all
  signed echo calls.
* [Swapping the fitted weights between channels](cross.md) raised
  substitute calls from zero to 100 in each panel under separate
  calibration. [Swapping later clicks within a donor](neg.md) produced
  five false calls per panel even with the correct channel weights.
* [Changing the simulated filter](taps-plan.md) by one frame per tap
  interval eliminated all calls at the original threshold. The follow-up
  [dense fit](dense-plan.md) allowed every delay from 0 to 32 frames.
  It recovered coverage for one change but failed on a new unequal
  spacing even though the filter could represent it.

| Generating taps in frames, drift | Five-tap wins | Five-tap calls | Dense wins | Dense calls |
|---|---:|---:|---:|---:|
| 0, 6, 12, 18, 24 | 200 | 159 | 200 | 159 |
| 0, 5, 10, 15, 20 | 197 | 0 | 200 | 110 |
| 0, 7, 14, 21, 28 | 198 | 0 | 200 | 180 |
| 0, 4, 13, 19, 32 | 195 | 0 | 200 | 3 |

All entries are out of 200, with zero substitute calls for both
methods here. [Spacing results](taps.csv) and [dense results](dense.csv)
keep separate thresholds learned on the original fixed shape. The
exploratory dense target of 150 hits and at most ten false calls failed.
An alternate least-squares replay matched the dense scores within
1e-10 on the original and unequal shapes.

The simulations share the fitted filter family in the primary test.
The 219 excerpts, including overlaps, are one spent recording group
(sw061b, 2 March 2015), shared with S19A derivatives. Neither a donor
component nor a replacement denotes a verified individual. To use the
score for source attribution we still need independently labeled paths,
continuous windows and calibration on separate recording days.

## Replay

[WhAM S07](../../SOURCES.md#s07-wham-clips), Paradise et al., collected by
the Dominica Sperm Whale Project, CC BY 4.0. Use the [#3118 release and
construction rules](../recheck-shared-echo-path/plan.md) by @SeiOkami.
Set INPUT to the external directory of WAVs 1204–1422 and MANIFEST to
the saved [checksums](https://github.com/DenisSergeevitch/whales2human/blob/8f90e2d502a94403471a2b97830e937c86f29dc1/experiments/stereo-caller-label.sha256).
From repository root with Python 3.11 and NumPy 2.3.5 run

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for check in align ind cross factor neg taps dense
do
  python3 -IB "experiments/echo-align/${check}.py" "$INPUT" "$MANIFEST" || exit 1
done
git diff --exit-code -- experiments/echo-align
```

## Can earlier clicks calibrate a new path?

[Early cross-prediction](adapt.md) raised recovery from 0 to 151 on
one new synthetic path but reduced it from 187 to 165 on another.
A wrong second reference admitted over 160 of 200 swapped candidates
on each. Lowering the later signal-to-noise ratio alone stopped all calls.
