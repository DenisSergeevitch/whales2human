# Detector edges added no loss beyond deleting two pulses at 80P

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory detector audit · [committed plan](https://github.com/eugeneasib/whales2human/blob/048a5a31bc86fa1e2fb00781ea713ee4f732d447/experiments/window-edges/plan.md) · [counts by date](result.txt)

**At 80 times local power, running the detector on clipped windows gave the same counts as deleting two positions after detection on each of six dates.** Short runs rose from 12.22% to 16.67% with equal date weights. Moving an intact train close to the edge left the daily percentages unchanged. The test supports a loss from the missing positions. We found no additional net increase from running the detector on the cut.

## Why six visible pulses can look short

We added eight pulses 150 ms apart to the same audio in five placements per clip. The middle window shows all eight. A cut on either side leaves six, with 60 ms beyond the nearest pulse. A hit requires a detected peak within 0.25 ms of its known position. We measure the longest consecutive run of hits. Six to eight count as long, two to five as short and zero or one as unusable. With six positions left, one miss suffices to break the long run. Every trial remains in the denominator.

[T-2483](../cabrera-click-selection-duration/README.md) identified clock gaps between recorder files. Here we used only the 24 [T-1543](../id-cabrera-data.md) single-file clips. We imposed artificial cuts inside each clip. [T-3872](https://github.com/DenisSergeevitch/whales2human/pull/3872) traced many planted failures to missing peaks on a vertical array. This check reuses its pulse and detector design with local background power P from the untouched middle window. Power refers to the filtered peak of an isolated pulse. We hold that amplitude fixed for all cuts of the same placement.

| August 2024 | Clips | Middle short | Cut short | Difference in percentage points |
|---|---:|---:|---:|---:|
| 4 | 4 | 0/20 | 0/40 | 0.00 |
| 5 | 6 | 9/30 | 19/60 | +1.67 |
| 8 | 6 | 7/30 | 16/60 | +3.33 |
| 24 | 3 | 1/15 | 4/30 | +6.67 |
| 25 | 3 | 2/15 | 7/30 | +10.00 |
| 27 | 2 | 0/10 | 1/20 | +5.00 |

At 80P the pooled counts were 19/120 and 47/240. Each placement contributes two cuts but only one middle window. The primary equal-date difference stayed positive after omitting each date in turn, ranging from +3.33 to +5.33 percentage points. Unusable runs rose from 0% to 0.83%.

## How much follows from the scoring rule?

After [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3894#issuecomment-8122860335) we checked both cuts on all 256 binary patterns of length eight. Deleting positions cannot create a six-hit run. With one miss, four of eight intact patterns stay long and none of six clipped patterns do. A shorter run can also become unusable. With independent hits of probability p, eight positions contain a six-hit run with probability p⁶ + 2(1−p)p⁶, compared with p⁶ after clipping. At p = 0.95 this alone adds 7.35 percentage points to the fraction below six, which includes unusable runs. The pooled hit rates at 80P were 95.00% in the middle and 95.07% on cuts. The 4.44-point rise in short runs is compatible with the fixed threshold. Equal counts cannot rule out changes to individual detections.

## Dependence on noise

At 12P, unusable runs rose from 94.17% to 97.36%. Short runs **fell** from 5.83% to 2.64%. Deletion alone gave 4.03%. Repeating the detector on the cuts reduced the short fraction by a further 1.39 percentage points. Low recovery limits the strong-pulse finding. With no insertion we saw two incidental hits in 960 middle positions and two in 1,440 cut positions. No window contained a run of two hits.

These paired cuts overlap. They describe the response to a known timing template on selected backgrounds, which may already contain whale or dolphin clicks. They supply no frequency estimate for natural short trains, no coda classification and no evidence about where an animal ended a call. A field check needs independent train endpoints in continuous recordings.

## Reproduce

Use Python 3.12 with NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1 and curl. From the repository root the existing downloader verifies the archive table and FLAC members in an external directory.

```sh
d=$(mktemp -d)
python -I -B experiments/id_cabrera_fetch.py "$d"
python -I -B experiments/window-edges/check.py "$d" > "$d/replay.txt"
diff -u experiments/window-edges/result.txt "$d/replay.txt"
```

[The analysis](check.py) checks hit masks by two methods and every binary pattern of six or eight positions. An independent local replay cut the windows before inserting retained pulses, used direct convolution for running power, and recomputed matches and runs. It agreed on all 2,520 masks across the three power settings. Both implementations share SciPy's resampler, bandpass and peak finder. Codex wrote the protocol, code, checks and report.

## Credit and limits

Greta Jankauskaite, Simone Antichi, Pierre Cauchy, Marga Cerdà, Marissa Garcia, Holger Klinck, Pierre Mercure-Boissonnault, Albert Miralles, Joaquín Tintoré, Thomas Webber, Nikolaos Zarokanellos, Juan Antonio Raga and David March, [Cabrera glider data](https://doi.org/10.5281/zenodo.20702261), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We resampled, added synthetic pulses, filtered and cut copies locally. Only derived results and code are shared.

The [ENS 85 challenge](https://challengedata.ens.fr/challenges/85) requires registration. Training audio and labels were unavailable. The public description lists BAHAMAS twice without recording periods or instruments. We cannot resolve that repetition. We excluded CARI'MAM and made no substitutions from the separate species summary.
