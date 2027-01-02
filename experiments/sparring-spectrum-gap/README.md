# Replay the T02 frequency-balance comparison

[Result](../../theories/failed/sparring-spectrum-gap.md) · [Plan](plan.md) · [Expected output](results.txt)

Use Python 3.14 and NumPy 2.5.4. Obtain the five original files below from
[CIAN](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/).
Set D to a directory outside the repository. The replay reads the SHA-256
values in the plan and verifies the files before processing any windows.

```sh
base=https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data
mkdir -p "$D"
for id in 081356 085452; do
  wav="20230504_${id}UTC_V12.wav"
  csv="20230504_${id}_validated_clicks.csv"
  curl -fL "$base/raw_audio/$wav" -o "$D/$wav"
  curl -fL "$base/ground_truth_acoustic/$csv" -o "$D/$csv"
done
curl -fL "$base/ground_truth_optical/localization_optical_dataset.csv" -o "$D/localization_optical_dataset.csv"
python3.14 -I experiments/sparring-spectrum-gap/check.py "$D"
```

Expect 55 primary forecasts, 246/520 shifts as good, both criteria False.
A second agent received just the frozen plan and original data and evaluated
the Fourier sums directly with sine/cosine matrices, then solved the augmented
least-squares system. It recovered all four sample sizes, primary errors to
six decimals and the same shift count. No human recount. This checks the
calculation on one encounter, not generalization. Plan fixed locally at
3ab1e3fae56b3acdd22be8103d3c191ba7e534d2 before scoring. The two diagnostics
marked post hoc in results.txt were added afterwards. No rule changed.

## Data credit

[S130](../../SOURCES.md#s130-mauritius-sparring), Lara Berkenbaum, Hervé Glotin,
François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale
Giraudet, [2026 preprint](https://arxiv.org/abs/2609.12593v1). Field and video
teams include Longitude 181, Un Océan De Vie and Label Bleu Productions.
The authors provided acoustic tracks, localization and optical assignments.
Channel order follows their [dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md).
Thanks to @Shalimov04 for the track mapping, time screens and table pins
in #2545 and @gulldan for the audio pins in #2856. No released notebook or
third-party program was executed. Separate media reuse terms are unclear.
No original recordings, annotations or frames included.
