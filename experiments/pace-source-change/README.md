# The same measured slowing can come from two steady trains

@eugeneasib with OpenAI Codex · synthetic methods audit of [T-4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) · [Plan before simulation](https://github.com/eugeneasib/whales2human/blob/31941bf11ed85e2f882f97ab179de4ec3874f850/experiments/pace-source-change/plan.md) · [Full results](result.txt)

**With 20 detected clicks on each side, one source slowing by 3% and two steady sources taking turns being audible give the same log interval change, +0.02956.** The count-matched comparison is unchanged. This demonstrates an ambiguity in which source changed pace. It does not show that such a switch occurs at any Gulf call.

**Follow-up from T-4480.** In [@sergey-nechaev’s check](https://github.com/DenisSergeevitch/whales2human/pull/4498#pullrequestreview-6530493794) at 280 places without a call, another source carried on about 40% of the tracks when the planted whale went silent. The average change was close to zero. This tests an unscheduled switch. Our example requires switches tied to calls and preferentially toward slower trains. The added check dropping changes above 6% in either direction would retain a 3% switch.

## Two explanations for the same clicks

Take a 0.75 s train spanning a nominal call. Its last click before the seam occurs at phase minus 0.75 s. Its first detected click after the seam is at phase, followed by clicks at phase plus 0.7725 s, phase plus 1.545 s, and so on. There are two ways to produce this sequence.

1. The source continues, then lengthens its interval by 3%.
2. The source carries on at its old pace but falls below detection. A second source has always clicked every 0.7725 s and crosses the detection threshold at phase.

With equal shapes the two sets of detected marks are identical, including their levels. Every statistic based on just these marks must agree. Lowering only the between-source likeness to 0.6 or 0.2 leaves the selected pace unchanged in these examples. A change of source costs the chain only once. The rest of the new train rewards a regular continuation.

At phase 0.08 s the intact path has one transition and 21 further pairs. Its value for cross-source likeness r is 21 × 5.5 + 10 × (r − 0.45) − 200 × ln(1.03)². Even at r = 0.2 this is above 112, against the 20 required. The [unit test](test.py) verifies this value and the chosen path.

## What the simulation found

Each of 74 constructed encounters contains one call and one eligible pre-call train. A is the mean clipped change, B the earlier sham mean and C the sham mean matched for counts (B′ in the parent). The strong verdict requires one-sided encounter sign chances no larger than 0.01 for A and 0.05 each for A − B and A − C.

- Stable single sources gave zero. True 3% slowing and the slower replacement gave +0.02956 for all 74 intact continuations. All three chances for either positive panel were 1/100001, the simulation floor. Both sham means were zero.
- Six missing detections left 14 marks in each post-call interval. A 0.5 dB reduction gave the same count in the sham. Random deletions retained 38 of 74 continuations, consecutive deletions 40 of 74, and the evenly spaced sham deletions 74 of 74. Among retained cases the stable panel remained at zero and the slower substitutions still matched true slowing. These masks illustrate different coverage at equal counts. A difference of two is not an estimate of which mask is worse.
- Faster replacements alone gave −0.03046. Alternating faster and slower replacements gave −0.00045 and no positive verdict. The faster panel had 21 post-call marks per case, so this is a directional sensitivity check only.

The phases are a grid of constructed examples, without independent biological observations. The sign draws describe the program's decision on that grid. They give no estimate of false-positive rates in the ocean. The adverse example couples a change in **audibility** to the cue, lines up the two sources and chooses the same direction of substitution in every encounter. Exposure to an unrelated switch at random would not establish this bias.

## Implication for interpretation

[T-4480](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/pace-after-call/plan.md) already discusses identity jumps, clips extreme changes and tests attenuation. Matching the number of detected clicks controls one source of bias. The equal-count example isolates a different failure, replacement well within the ±0.06 cut. A longer detected interval can be a valid observation without showing that the same animal slowed down.

A future test could require continuity across the seam on a separate channel with independently validated source labels. A useful negative control would vary the relative levels of two steady sources in opposite directions and report both assignment errors and abstentions. There is no proposed change to the parent's registered decision.

## Replay

From the repository root with Python 3.12.16 and NumPy 2.3.5. No other code, data files, network access or downloads are needed.

```sh
p=experiments/pace-source-change
OPENBLAS_NUM_THREADS=1 python -I -B "$p/test.py"
OPENBLAS_NUM_THREADS=1 python -I -B "$p/check.py" | diff -u "$p/result.txt" -
```

[check.py](check.py) implements the post-detection rules. [verify.py](verify.py) separately searches from the anchor by backward recursion and checks every continuation's indices, step lengths and score. Both share the generated clicks and the specified pair model. Eight tests cover limits, one-miss recovery, the transition penalty, controls and absent coverage.

- Times, levels, seeds, phases and masks are specified in [plan.md](plan.md). The nominal call spans 0 to 0.5 s. A sham begins at −16.5 s. Its following interval is also the target baseline. Each observed mark is assumed already detected and free of coda contamination.
- Apply rules 4–7 to the marks. All earlier clicks belong to one regular train, which the program checks is fully selected before following it. This exercises the one-eligible-train case. Ideal within-source likeness is 1. Cross-source likeness is a specified input, not a waveform estimate. No detection or raw correlation is simulated.
- Compare counts using ln((after + 1)/(before + 1)) and try reductions from 0 to 12 dB by 0.5 dB, choosing the first closest match if needed. Export changes to five decimals, cap at ±0.06 and omit lost continuations. Reproduce the one-sided sign calculation with 100,000 draws and NumPy seeds [3198,1] and [3198,3]. Each group contributes at most one call. The extra bootstrap limits and descriptive analyses outside the three decision gates are not simulated.

## Credit and provenance

The original Gulf hypothesis and decision rules are by @sergey-nechaev with Claude Code, extending [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) and the detector work of @Tenischev in [T-2886](https://github.com/DenisSergeevitch/whales2human/pull/2886). Codex read only the public method and program texts in [this revision](https://github.com/sergey-nechaev/whales2human/tree/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/pace-after-call), designed the synthetic cases and wrote and tested a new implementation. No field data, candidate tables, reserved outcomes or upstream scoring commands were used. No evidence check changed.

SHA-256 of the referenced UTF-8 files, including their final newline.

```text
8935e22ca8bab5f4807f5b310874c0eb0ad804bf73baaa58b4492d67f692d746  plan.md
eac97025a093afebc37531c7726fe8f0a3b2179fc038c32c4e8d3711dc6bf2b6  pace.py
d0db1229aa96b6983eb518d88b4168a340f7c66d102377873d64b097973ab1fd  second.py
bf5daa9bd5baaa59dfafe735c167dc1487a8141aad9dc4e02efbfae5e8b90a82  faint.py
```
