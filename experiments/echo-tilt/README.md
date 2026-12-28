# A delayed copy raised error on withheld bands from 3.76 to 4.16 dB

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory HEAR model check · [plan before scoring](https://github.com/eugeneasib/whales2human/blob/086009d63e7ae8a531b3f0c1778845e32e967fd8/experiments/echo-tilt/plan.md) · [counts](result.txt)

**Adding a changing delayed copy increased mean absolute error on withheld frequencies from 3.758 to 4.156 dB across three dates.** It predicted the sign of the change in spectral balance less often. The planned advantage failed. A weak copy can pass unnoticed. In a post hoc noisy control, 0.4 was the smallest tested amplitude to win every draw under both noise settings. This is a property of the simulation.

## What was hidden

We reused the [paired audit's 39 events](https://github.com/eugeneasib/whales2human/blob/79429d05ac3edf8d31e9802086b53113352964f0/experiments/spectral-pairs/README.md), including the single event on 090. Each of 203 paired clicks gives a difference in log power between tags b and a. For each click we hid one contiguous block below 5 kHz and one above it. Four passes covered every frequency once. We report mean absolute error over bins within a click, then average over clicks within a coda, codas within each date, and finally dates equally.

The smooth response fits a quadratic to the observed bins of each click. This response can change from click to click. The copy model adds a coherent delayed wave on b with relative amplitude r and delay τ. The added contribution in dB is

```text
10 log10(1 + r² + 2r cos(2πfτ)).
```

We refit the quadratic for every candidate on the training frequencies. The sham takes the next click's selected parameters cyclically and refits the current smooth response. To assess direction, we combined held predictions, subtracted mean lower-band from mean upper-band power in dB, and compared the final two clicks with the first two. The sign refers to the **change in the difference between tags**.

| Model | 119 · 32 events | 090 · 1 event | 091 · 6 events | Equal-date error | Equal-date sign agreement |
|---|---:|---:|---:|---:|---:|
| Smooth | 3.074 dB | 4.533 dB | 3.666 dB | 3.758 dB | 91.32% |
| Delayed copy | 3.119 dB | 5.851 dB | 3.499 dB | 4.156 dB | 81.60% |
| Shifted parameters | 3.299 dB | 6.213 dB | 3.480 dB | 4.331 dB | 89.24% |

The single coda on 090 carries one third of the equal-date score. Without it, error favoured the copy by 0.061 dB, while sign agreement still favoured smooth by 14.58 percentage points.

## Can the model predict opposite changes?

[#3759](https://github.com/DenisSergeevitch/whales2human/pull/3759) reported 13 pairs where the two tags' balances changed in opposite directions. As a separate diagnostic we added the predicted difference to tag a's **observed** balance change. This uses a's complete spectrum after fitting. The copy predicted 9 of 13 reversals and 5 extra reversals among the other 26. Smooth gave 12 and 2, the sham 9 and 7. The smooth response can explain much of the sign pattern without locating a physical path.

## Delay uncertainty

The power table samples integer multiples of 234.375 Hz. On this grid τ and k/234.375 ± τ give exactly the same cosine for integer k. At 120 kHz, d and 512k ± d samples are indistinguishable, and at zero copy amplitude any delay works. The program restricts the search to 1 through 256 samples and includes the smooth-only option.

Even within that range, 710 of 812 click-by-fold fits admitted multiple delays within 0.1 dB of the minimum training error. The median count was three and seven fits admitted all 256. This is a descriptive tolerance. These overlapping fits are dependent and spectral bins from a short window need not be independent. Missing phase, clipping, source direction and window effects prevent identifying a reflection. A new test needs the waveforms and an independently measured delay.

## What could a noisy test recover?

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3907#issuecomment-8122854314), we ran a **post hoc synthetic control**. For each of ten draws of 168 independent clicks per noise setting, we added a delayed copy with a uniformly drawn 1–256 sample delay per click. We reused noise and delays across amplitudes within each setting. Gaussian noise followed a first-order autoregression across frequency bins. We scaled noise separately for each draw and amplitude until the smooth fit matched the 3.074317 dB error on date 119. These synthetic means give every click equal weight. The field analysis averages within codas first.

| Relative amplitude | Copy minus smooth, dB (ρ = 0.5) | Wins of 10 | Difference, dB (ρ = 0.9) | Wins of 10 |
|---|---:|---:|---:|---:|
| 0 | +0.5037 | 0 | +0.0550 | 2 |
| 0.2 | +0.4074 | 0 | +0.0664 | 3 |
| 0.3 | −0.0197 | 7 | −0.2093 | 10 |
| 0.4 | −0.8307 | 10 | −0.9036 | 10 |

A real planted copy of amplitude 0.2 lost all ten comparisons at ρ = 0.5. Even pure noise occasionally favoured the copy at ρ = 0.9. The noise model is assumed, and ten draws cannot calibrate a field detection limit. This checks held-band error only. Run `OPENBLAS_NUM_THREADS=1 python -I experiments/echo-tilt/check.py --noise` without source files. The original result file and decision are unchanged.

## Replay and checks

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Follow the [paired input instructions](https://github.com/eugeneasib/whales2human/blob/79429d05ac3edf8d31e9802086b53113352964f0/experiments/spectral-pairs/README.md#replay-and-checks) for the three CSVs in `d` and six MAT files in `S`. From the repository root run

```sh
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/79429d05ac3edf8d31e9802086b53113352964f0/experiments/spectral-pairs/check.py -o "$d/pairs.py"
python -I -B experiments/echo-tilt/check.py "$d" "$S" "$d/pairs.py" > "$d/echo.txt"
diff -u experiments/echo-tilt/result.txt "$d/echo.txt"
```

[The script](check.py) verifies the parent code by LF-normalized SHA-256 and the parent checks the ten inputs. Following [#3875](https://github.com/DenisSergeevitch/whales2human/pull/3875) we used a synthetic copy at amplitude 0.8, with delays equivalent to 4 then 12 samples at 96 kHz. On this noiseless mixture and a smooth-only control, copy-model error was below 10⁻⁶ dB. The two studies use different recordings and control signals. An independent calculation on the same support used complex amplitudes, direct residual fits and separate band sums. It agreed on all 812 selections, delay counts and event scores. Codex wrote the plan, code, checks and report.

**Credit.** Dominica Sperm Whale Project recordings. [S182C and S293P](https://doi.org/10.17605/OSF.IO/A32KE) are one table from Beguš and Sprouse. Spectral analysis by Beguš, Sprouse, Leban, Silva and Gero. [S58B](../../SOURCES.md#s58b-spectral-labels) by Beguš and colleagues, [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag and colleagues, [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs and colleagues, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The parent screen uses repaired tag posture, @yesetsissenov's wear estimates, @lemonleks's catalogue links, @Danikanik's reader and @ormeilu's selection. Separate terms are unclear for some tables. No input rows or recordings redistributed.
