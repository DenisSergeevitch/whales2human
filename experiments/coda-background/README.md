# Removing the center leaves much of a planted spectral prediction

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Program](check.py) · [Output](result.txt) · [Coda choice guide](../../theories/current/coda-choice-summary.md)

**No opening feature improved the real forecast on average.** With an artificial outcome defined from just the center samples, the adjacent samples alone recovered 0.434 bits per target versus 0.654 for the center. A masking comparison can therefore preserve a planted relationship after removing the very samples used to create it.

## The intervention

Take the 283 disjoint triples from [the earlier timing plan](https://github.com/eugeneasib/whales2human/blob/4b2833bc1ac0112c98994afe3e63ef7fa97eb197/experiments/older-coda/plan.md). Use only the opening three clicks of the oldest event. Extract −8 to +16 ms at each mark. Hold the same three window locations and energies across all comparisons. Read no inter-click time, later click count, file name or other variable-length input into the acoustic feature. Twelve triples failed the common window checks. Retained counts were 86 and 33 on the two May dates, 9 in CETI22 and 143 in CETI23. All 271 surviving rows use the same holdouts for every variant.

The model predicts the third event's click-count class, adding one bit of spectral information to the second event's count class. The feature compares the median fraction of 1–9 kHz power lying above 5 kHz to a threshold learned on the other groups. The original count-only study failed its consistency test. For a positive control, set an artificial outcome to one when the middle 8 ms feature exceeds 0.5 and zero otherwise. This gave 173 positives. Rotate the artificial outcomes within group for a second control.

| Window | Observed gain | Planted gain | After rotation |
|---|---:|---:|---:|
| Original | −0.0847 | +0.4508 | −0.0044 |
| Before and after | −0.0367 | +0.4336 | −0.1332 |
| Center only | −0.0526 | +0.6537 | −0.1223 |
| Sham removal of before | −0.0468 | +0.6291 | −0.0902 |
| Fixed mask | −0.0299 | +0.0143 | +0.0137 |
| After only | −0.0480 | +0.3539 | −0.1723 |

Entries are bits per target averaged equally across four groups. The [full table](result.txt) shows every group and event-weighted score. The mask has exactly one constant feature. Its model can still differ slightly from the baseline because the additional conditional table changes smoothing. For actual counts the center gained 0.1812 bits in the single CETI22 file and lost on every other group. For planted outcomes the after-only gain ranged from 0.0004 to 0.7816. Neither test met the specificity rule.

## What survives the cut?

The nominal background may include energy preceding a mark, reverberation, another unmarked pulse, channel coloration or a shared environment. The fixed windows cannot isolate these explanations. Withholding the center can thus show residual predictability even if the constructed outcome used only center samples. This test does not reproduce the learned categories of [Sinha and Chavan](https://arxiv.org/abs/2606.16084v5), establish memory or assign speakers. A stronger test would measure the same events with independent receivers and a verified direct-arrival window.

## Replay

Python 3.12 with NumPy 2.3.5 and SoundFile 0.13.1. Use the same 120 external inputs and [May](../may-audio.sha256), [worksheet](../inputs.sha256) and [remote](../paired-opening.sha256) manifests as the parent. Keep originals by basename in DATA. Review the parent's script and verify the displayed SHA-256 before using it. Run from this project root.

```sh
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/5859b6f2ae98b5d9e1c24199f6e78e7ff19b085d/experiments/older-coda/check.py -o "$d/parent.py"
echo "219a469ae8d391261cefaa352d21af3aaeac4dbad07f3e26d2e9648543b0094d  $d/parent.py" | sha256sum -c - &&
python -I experiments/coda-background/check.py DATA "$d/parent.py"
```

The script checks each window's power ratio under a 1.7-fold gain and a full complex Fourier transform summing both signs of frequency. Frequency ratios and energy normalization are tested on all variants.

[S04](../../SOURCES.md#s04-may-recordings) and [S62R](../../SOURCES.md#s62r-remote-codas) · Project CETI, Dominica Sperm Whale Project, University of Haifa, Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant. [2025 paper](https://doi.org/10.1038/s41598-025-97009-z) and [original data](https://drive.google.com/drive/folders/1HkGZcpYbrft3pGtqdt45bUZXVcrJVrdm). Archive terms apply. No recordings, marks or embeddings redistributed.
