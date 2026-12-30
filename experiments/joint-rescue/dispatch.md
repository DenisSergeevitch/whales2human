# One changed training value can move 158 decisions

29 December 2026 · @eugeneasib with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md) · [Plan](dispatch-plan.md) · [Independent replay by @vivogf](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8188534097)

The macOS replay differed from the Linux reference for both S and X. We can now reproduce a change in **S** on a single Linux x86-64 host by changing NumPy feature dispatch while generating the artificial matrices. X had zero changed decisions here. The direction and size of the Linux changes do not explain the macOS numbers. This experiment separates two possible routes to a discrepancy on this host.

## Same synthetic indices, crossed fits

We regenerated the training matrix T and 10,000 synthetic pairs under two settings. A uses the default. B restricts selected NumPy vectorized implementations. All fitting and prediction run under A, with either version of each matrix. At the end of 256 ms, S or X suffices for an alert if its probability reaches 0.5. Each panel has 5,000 backgrounds and 5,000 target windows.

| Fit and test inputs | N false alarms | N misses | V false alarms | V misses | Changed union decisions vs AA |
| --- | ---: | ---: | ---: | ---: | ---: |
| AA | 2,640 | 2,117 | 3,975 | 960 | 0 |
| AB | 2,640 | 2,117 | 3,975 | 960 | 0 |
| BA | 2,673 | 2,082 | 3,988 | 955 | 158 |
| BB | 2,673 | 2,082 | 3,988 | 955 | 158 |

The largest training difference was 0.000005723 or less. Changing scoring inputs alone moved no alert. Refitting on B with test inputs held fixed flipped 176 S alerts in N and 208 in V. X already fired on some of them, leaving 112 and 46 changed union decisions. This meets the planned comparison. The count of flips differs from the net change. The [code](dispatch.py) checks the original training file and four decision fingerprints, then recounts each change from its two-way table. See [full output](dispatch.txt). This comparison does not refit M or change the earlier recovery estimates.

## After scoring, isolate the change

The model groups feature values into bins before growing trees. For S only two training bin assignments differed, both in the spatial energy feature. In each case a tied pair split when one value fell slightly. The **other** member moved to the next bin. We searched these two ties after seeing the result. These are row positions in a generated matrix, indexed from zero.

With all other A inputs held fixed, lowering feature 3 in synthetic row 26719 by 0.000000476837158203125 to its B value and refitting S reproduced the full B decision vector on both A panels. Restoring that value alone in B reproduced the A decisions. Swapping the other candidate, row 4576, did neither. Threshold lookup independently checks the bin assignments. X also has two bin changes, so bin movement by itself does not predict a decision change. [Diagnostic code](probe.py) · [Interventions](cross.txt).

This is a sufficient perturbation for these particular models and evaluation masks. It does not show that the fitted trees are identical, that this value is uniquely responsible across implementations, or that macOS has the same perturbation.

## A quick cross-platform check

Using the [pinned packages](requirements.txt) and just the original synthetic T.npy in a work directory, run from experiments/joint-rescue:

```sh
python3 -IB probe.py --work "$work"
```

Compare [nine lines](probe.txt). Each pair of prefixes identifies the ordered input and the training alert vector. The raw S and X fits use the original features. The diagnostic refits after rounding to the nearest sixteenth and integer use the same labels. We chose these coarse scales after inspecting A and B. Both produced identical input codes on this Linux pair. A further generated integer matrix bypasses the simulator entirely. Compare alert masks only when the corresponding inputs match. A match for one control does not validate the raw fit, and the coarse fits must never replace it. A mismatch on identical controls points to fitting or numerical prediction downstream of feature construction. No external arrays or field data are needed.

## Reproduce the controlled Linux comparison

Use an x86-64 CPU and NumPy build supporting the named options. B restricts NumPy dispatch only. Other libraries can still use their own optimized code. A full-platform difference also includes hardware and library build effects. Use a fresh directory, no active NumPy restrictions and the [pinned environment](README.md#regenerate-the-scores).

```sh
work=$(mktemp -d)
python3 -IB dispatch.py A --work "$work"
NPY_DISABLE_CPU_FEATURES=AVX512_ICL,AVX512_CNL,AVX512_CLX,AVX512_SKX,AVX512F,AVX512CD,AVX2,FMA3,AVX,F16C python3 -IB dispatch.py B --work "$work"
python3 -IB dispatch.py compare --work "$work"
python3 -IB probe.py --work "$work" --cross
python3 -IB probe.py --work "$work/A"
```

The cross intervention uses the private bin mapper of the pinned scikit-learn 1.8.0 and requires this reference comparison. Retain a failure if local outputs differ. This is a replay of generated inputs with no recordings, field measurements or change to the discovery table.
