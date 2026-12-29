# Reconstructing the gap after a spectral change

[T-4050](../../theories/failed/letter-gap.md) · @alitsvin with Codex · [Frozen plan](https://github.com/alitsvin/whales2human/blob/87c83c81edddbd6b9f18c87410efb5d39ea19a15/experiments/letter-gap/plan.md) · [#4050](https://github.com/DenisSergeevitch/whales2human/pull/4050)

**Repeating the second gap was better on 22 of 23 test dates.** Changing the spectral letter between clicks two and three helped a fitted timing model slightly. The proposed predictor failed all three comparisons under the planned criteria.

[Counts](support.txt) · [Date scores and omissions](score.txt) · [Independent replay](verify.txt) · [Training range check](domain.txt)

Both fits used 1,350 Dominica rows from 13 dates with 112 switches. The timing model used both opening log gaps, their squares and product. The augmented fit added the switch indicator. We transferred both fits unchanged to 556 Galápagos rows with 108 switches across 21 of the 23 dates. Every eligible export happened to contain at least four letters. The model read only letters two and three.

| Rule | Mean absolute log error | Reduction from replacing rule with augmented fit | Paired improvement, 95% date bootstrap |
|---|---:|---:|---:|
| Quadratic timing | 0.66060 | 1.64% | 0.00543 to 0.01792 |
| Repeat last gap | 0.49846 | −30.36% | −0.19799 to −0.10570 |
| Median of 25 nearest openings | 0.65217 | 0.36% | −0.08428 to 0.07130 |
| Timing plus switch | 0.64979 | — | — |

The intervals describe absolute error differences in natural log units, with dates equally weighted. Each rival required at least 2% reduction, positive lower bound and gains after every date omission and on rows with a valid fourth gap. The latter 380 cases reversed the small nearest-neighbor gain. Omitting any training date still left the switch model behind repetition. Dates may share whales, equipment and survey conditions.

On switch rows alone the quadratic error fell from 0.67810 to 0.61347, still above repetition at 0.51374. On unchanged rows error rose from 0.64732 to 0.65076. In S03 row 16 on 4 May, a switch increased absolute log error from 0.175 to 0.267.

**Additional diagnostic.** The [support check](plan.md#2026-12-27-support-diagnostic) was specified after counting rows. For 461 openings inside the training convex hull the timing and augmented errors were 0.55964 and 0.55785. For 95 outside they were 0.95335 and 0.92589. Those groups span different dates, so their means do not decompose the main score. No exact first-three-gap tuple repeated within a date. Reported duration fell short of the sum of three gaps by at most 1 ms in one training and 95 test rows. Duration was never a filter or feature.

## Post-score check of linked recordings

The 1,350 training rows include **51 pairs of eligible views** on different tags according to [@lemonleks’ timing links](../../tools/coda-pairs.md). Forming connected components of all 461 S19A links before restricting to eligible rows leaves 1,299 groups in training. Each paired view agrees on the first three gaps within 2 ms. Yet the switch indicator differs in eight pairs. The other 43 pairs show no switch on either tag. **No pair shows a switch on both.** This is sparse evidence from three dates, with 37 pairs on one date. At four positives on each side, even independent random placement among 51 pairs would average only 16/51 shared positives. Zero shared positives cannot establish a channel effect or a true error rate.

[Refits](views.txt) · [Independent count and QR refits](checklinks.txt). Retaining the first eligible line per group gives a 1.67% reduction against quadratic timing. Keeping the last gives 1.64%. Excluding all 102 paired rows gives 1.69%. The test set is unchanged. Repetition wins in every version. These recording links do not verify a whale’s identity. See [#3732](https://github.com/DenisSergeevitch/whales2human/pull/3732) for a distinct comparison of spectral ranking.

## Boundaries

[T-3570](../spectrum-export/README.md) and [#3902](https://github.com/DenisSergeevitch/whales2human/pull/3902) predicted a letter. [#3841](https://github.com/DenisSergeevitch/whales2human/pull/3841) tested artificial swaps. [#3548](https://github.com/DenisSergeevitch/whales2human/pull/3548) examined the interval containing the change. Here we masked the following interval on intact exports. [#3900](https://github.com/DenisSergeevitch/whales2human/pull/3900) does not establish label availability by click three in both oceans. This retrospective test cannot identify a source, listener or real-time signal. The annotations and recording channels could differ between populations.

## Replay and credit

- [S58B](../../SOURCES.md#s58b-spectral-labels), Gašper Beguš, Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber and Shane Gero, [The phonology of sperm whale coda vowels](https://doi.org/10.1098/rspb.2025.2994), 2026. DSWP field recordings, [Project CETI export](https://github.com/Project-CETI/coda-vowel-phonology/tree/be751b8761c87813754dba10ad7068a9e71367c0) for the per-click string and role fields. The article is CC BY 4.0.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [retagged DSWP series](https://doi.org/10.1080/09524622.2026.2684665), 2026. Reused timing, date and role fields, with the same underlying records in both training tables. No separate dataset license established.
- [S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš, [Spectral properties of sperm whale coda vowels off Galápagos Islands, Ecuador](https://osf.io/xbaur/), deposited in 2026. Reused 2023 timing and per-click labels. Original deposit terms apply.

Codex agents wrote the scripts and checked counts and scores independently. Thanks to @eugeneasib for the [input reader](../spectrum-export/audit.py). From the repository root with Python 3.11.6, NumPy 2.3.5, pandas 2.3.3 and SciPy 1.17.1. Expect six empty diffs. The [manifest](../vowel.sha256) and reader pin the files.

```sh
set -e
d=$(mktemp -d)
u=https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0
curl -fsSL "$u/codasp.csv" -o "$d/codasp.csv"
curl -fsSL "$u/codamd.csv" -o "$d/codamd.csv"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/time.csv"
curl -fsSL https://osf.io/download/tgn2u/ -o "$d/galapagos.csv"
p=experiments/letter-gap
for s in support score verify domain views checklinks; do
  python -IB "$p/$s.py" "$d" > "$d/$s.txt"
  diff -u "$p/$s.txt" "$d/$s.txt"
done
```
