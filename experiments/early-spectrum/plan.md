# Can a click's published spectral letter be recovered before the coda ends?

@eugeneasib with OpenAI Codex · 27 December 2026 · exploratory HEAR audit

[T-3570](../spectrum-export/README.md) used released letters by index on
these Dominica recordings. The [mismatch notebook](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/coda-click-mismatches.ipynb)
starts with the letters already assigned. Test whether the spectral
rule applied to an available prefix reproduces them better than repeating
the preceding published letter. A rule working one spectrum at a time
can be prefix invariant yet disagree with the export.

## One set of spectra

Use [S58B](../../SOURCES.md#s58b-spectral-labels) codasp.csv and codamd.csv
and [S19A](../../SOURCES.md#s19a-retagged-deployment) time.csv as in
[T-3570](../spectrum-export/plan.md), verified against [vowel.sha256](../vowel.sha256).
[S182C](../../SOURCES.md#s182c-click-spectra) and
[S293P](../../SOURCES.md#s293p-paired-click-spectra) share
[clickspec.csv](https://osf.io/download/eqvt5/), SHA-256
`f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60`.
Count it once. No raw waveforms or new encounters.

Require unique integer codanum / codaNUM2018 and matching focal flags
across all three metadata tables. Before classification group by Date
year and Tag day number and remove [T-3074](../../tools/coda-pairs.md)
second S19A rows. No fitted parameters or tuning. Keep all focal roles.
Report losses and repeat with second views restored. Require nonempty
autovpkcodastr over a/i, length equal to nClicks, exactly one spectrum
per ordinal 1 through nClicks and no extras. Require 257 frequencies
from 0 through 60000 Hz in steps of 234.375, finite nonnegative power
and positive in-band maximum. Count unmatched spectral IDs. These
full-record screens define retrospective support only.

## Replay after each click

Use [Beguš et al.](https://doi.org/10.1098/rspb.2025.2994) and
[preprint footnote 9](https://www.biorxiv.org/content/10.1101/2025.06.09.658556v1.full).
For each prefix truncate before scaling or finding peaks. For each
available spectrum restrict to 1000–10000 Hz inclusive. Apply SciPy
1.16.3 find_peaks to those power bins with height ≥0.25 times that
click's maximum in band and distance 1500/234.375 bins. Two or more
peaks give i, otherwise a. Repeat on complete codas. As an artificial
future-information control substitute the maximum over the available
coda for the individual maximum. Never select a variant by agreement.

For each rule compare the letter assigned to position j at prefix j
with its final replay letter and separately with released letter j.
Count revisions, mismatches and the number of additional clicks until
the replay letter first stays at its final value through all remaining
prefixes. At j ≥2 compare with copying released j−1 against released j
on identical positions. Report pooled and equal-date errors, including
nonterminal positions separately. Independently check peak decisions
and timing. Report revisions in the artificial control separately.

For the single-click rule on the primary sample require zero prefix
revisions, ≥95% equal-date agreement with the export on all nonterminal
positions (including first) and strictly lower equal-date error than
copying on common nonterminal positions overall and after omitting
each date. Omit empty date cells and withhold support if fewer than
three dates contribute to either comparison. This tests classification
given precomputed power. The stated waveform interval extends about
1.5 ms beyond a click peak. The export cannot certify online onset
detection, spectral extraction or when an actual listener decides.
