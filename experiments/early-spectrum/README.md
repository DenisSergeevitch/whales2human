# One click's spectrum recovered 98.24% of nonterminal letters across dates

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory HEAR audit · [plan before scoring](https://github.com/eugeneasib/whales2human/blob/4575ca38d0bd203919e3a4841e81ee02625e9bc8/experiments/early-spectrum/plan.md) · [all counts](result.txt)

**Once a click spectrum was supplied, the rule needed no later click.** It agreed with the published letter on 98.24% of positions before the last click, weighting each of 14 Dominica dates equally. Later spectra changed none of the 6,456 decisions. The timing of the waveform measurement remains open.

## What is available at each step?

[T-3570](../spectrum-export/README.md) predicted the next published letter by its position in a coda. Here we reconstruct the current letter. [Beguš et al.](https://doi.org/10.1098/rspb.2025.2994) describe a roughly 3.5 ms waveform window extending about 1.5 ms **after** the click peak. Their [preprint, footnote 9](https://www.biorxiv.org/content/10.1101/2025.06.09.658556v1.full) gives the spectral peak settings. The input table already contains the power bins. We cannot check how a peak was located, when its window became available or how long computation took.

We truncated each coda after each successive spectrum, before calculating a height threshold or selecting peaks. The rule looks for peaks within 1–10 kHz at least a quarter as high as the strongest bin in that band, separated by at least 1.5 kHz. Two or more yield *i*, otherwise *a*. The threshold uses only that click. Stability under future additions follows from this rule. Agreement with the released letters is the empirical test.

| Positions | Errors / positions | Pooled error | Equal-date error |
|---|---:|---:|---:|
| All, current spectrum | 120/6,456 | 1.86% | 1.66% |
| Before last, current spectrum | 104/5,220 | 1.99% | 1.76% |
| Interior, current spectrum | 77/3,984 | 1.93% | 1.64% |
| Interior, repeat previous released letter | 344/3,984 | 8.63% | 9.34% |

Interior positions exclude both endpoints, so the repeat rule has an earlier letter to use. Its equal-date error exceeded the spectral rule's by 7.69 percentage points and by 7.09 to 8.29 after dropping each date in turn. The planned conditions passed. The primary result above uses the original threshold throughout.

## What accounts for the 120 differences?

After scoring, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3900#issuecomment-8122851083) noticed that some released endpoint peaks are only six bins apart. The spectrum grid advances by 234.375 Hz. Passing 1,500 / 234.375 = 6.4 to SciPy requires integer indices at least seven bins apart (1,640.625 Hz). We reran the same 1,236 codas with a minimum distance of six bins (1,406.25 Hz), keeping the frequency band and peak heights unchanged.

| Position | Spectra | Planned errors | Six-bin errors |
|---|---:|---:|---:|
| First | 1,236 | 27 | 0 |
| Interior | 3,984 | 77 | 0 |
| Final | 1,236 | 16 | 0 |
| Total | 6,456 | 120 | 0 |

**The six-bin rule matched all 6,456 exported letters, correcting all 120 disagreements without introducing any new ones.** A separate local calculation using decimal power values, the strongest eligible local maximum and the distance to other qualifying peaks reproduced both error totals. The six-bin check was chosen after seeing discrepancies on the same export. Agreement cannot establish which implementation the authors used, performance on fresh recordings, online timing or meaning.

**What would a dependence on later clicks look like?** In an artificial control we used the largest in-band value over the available coda to set the threshold for every click. Of 6,456 initial letters, 116 changed by the end. Of those, 68 settled one click later, 24 after two, 16 after three, six after four, one after five and one after eight. This is a deliberately introduced dependence. We have no evidence that the authors used this shared maximum.

## Which entries contribute?

The [OSF spectrum table](https://doi.org/10.17605/OSF.IO/A32KE) appears as both [S182C](../../SOURCES.md#s182c-click-spectra) and [S293P](../../SOURCES.md#s293p-paired-click-spectra). We counted the 7,168 rows once. All 1,375 spectral IDs were present in the letter file. Six lacked a complete metadata join. We removed 124 [T-3074 second views](../../tools/coda-pairs.md) and nine further rows with a count mismatch. The primary sample has 1,236 codas. Restoring second views leaves 1,357 with equal counts and gives 108 mismatches in 5,737 nonterminal positions, or 1.67% error by equal date weight.

All views from a deployment date stay together. No fitting was required. The complete-count checks use future information to define the retrospective sample. Neither the availability of those complete records in real time nor transfer to the Galápagos data follows. The next check needs a raw waveform and independent timing for detection, windowing and label delivery.

## Reproduce

Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. From the repository root obtain the four original tables where permitted.

```sh
set -eu
d=$(mktemp -d)
u=https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0
curl -fsSL "$u/codasp.csv" -o "$d/codasp.csv"
curl -fsSL "$u/codamd.csv" -o "$d/codamd.csv"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/time.csv"
curl -fsSL https://osf.io/download/eqvt5/ -o "$d/clickspec.csv"
python -I -B experiments/early-spectrum/check.py "$d" > "$d/replay.txt"
diff -u experiments/early-spectrum/result.txt "$d/replay.txt"
python -I -B experiments/early-spectrum/check.py "$d" --review
```

[The script](check.py) checks all four hashes. A separate local verification joined from the tag table, found local maxima with decimal arithmetic, applied the frequency separation in descending peak order and scanned each suffix for stability. It reproduced the classifications, delays and omitted-date gains with and without second views. Codex prepared the protocol, code, checks and report.

**Credit.** Dominica Sperm Whale Project field recordings. [S58B](../../SOURCES.md#s58b-spectral-labels) by Gašper Beguš, Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber and Shane Gero, with [Project CETI definitions](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md). [Spectral analysis](https://doi.org/10.1162/OPMI.a.252) by Gašper Beguš, Ronald L. Sprouse, Andrej Leban, Miles Silva and Shane Gero. [S19A](../../SOURCES.md#s19a-retagged-deployment) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. No separate reuse licence identified for the OSF spectra. We share only code and derived counts.
