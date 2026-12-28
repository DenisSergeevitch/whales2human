# Evidence for fine spectral detail comes mainly from one date

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory HEAR audit · [committed plan](https://github.com/eugeneasib/whales2human/blob/fb2b50f27e83fa5b71bb400b8ddc0ca7345f2d6b/experiments/spectral-pairs/plan.md) · [full results](result.txt)

**With a 10% rate of accepting a substitute when the linked recording was removed, fine spectral detail recovered 12 of 34 linked views on one date and 1 of 6 on another.** Broad high-versus-low balance recovered zero at this operating point. The planned comparison passed, but only the first date clearly exceeded the expected score for random continuous distances. Tighter posture and level matching left just that date.

## Why keep both views?

[#3759](https://github.com/DenisSergeevitch/whales2human/pull/3759) found opposite changes of broad spectral balance in 13 of 39 paired codas. We ask whether finer features still help retrieve the linked view. [#3608](https://github.com/DenisSergeevitch/whales2human/pull/3608) examined detail on one tag. The two questions differ because the sound can reach different tags through different paths.

All 39 events are among the 461 links used by [T-3852](https://github.com/DenisSergeevitch/whales2human/pull/3852). None carry its ambiguity flags. Removing duplicates from that catalogue would discard exactly one side of each event. We kept both sides as one event, obtaining 406 click spectra. The catalogue links are references for this comparison. Both views give focal credit, so the links cannot establish a caller or a listener.

## How the comparison works

Within each date take pairs of events with equal click counts, corresponding gaps within 20 ms, levels within 6 dB, initial depths within 10 m and initial orientations within 30° on both tags. Each event in a pair supplies a query on tag a with two options on b. The linked option is correct by definition. A query may recur with several different alternatives. The catalogue helps construct these choices.

Each click contributes 38 log-power bins between 1 and 10 kHz. We remove its mean and subtract a profile for each tag estimated on all other events that day. Both competing events are excluded. Broad balance is the mean above 5 kHz minus the mean below. For detail, remove an intercept, a linear slope and the high-band offset from each corrected spectrum. Rank the two options by root mean square difference over corresponding clicks and coordinates.

Remove the linked option and rank the remaining distances. For each date and method retain the smallest 10%, using fractional credit at the boundary. Use this same cutoff on the original choices. The linked view must be both closer and accepted. Distance ties get half credit. Equal click counts therefore give the count-only rule 5% credit. Thresholds use the realized alternatives and measure a retrospective tradeoff. They cannot be applied as tested field cutoffs.

| Deployment date | Linked events | Events with a rival | Event pairs | Directed choices | Detail at 10% | Balance at 10% |
|---|---:|---:|---:|---:|---:|---:|
| 29 Apr 2014 · 119 | 32 | 23 | 17 | 34 | 35.29% | 0% |
| 31 Mar 2015 · 090 | 1 | 0 | 0 | 0 | undefined | undefined |
| 1 Apr 2015 · 091 | 6 | 4 | 3 | 6 | 16.67% | 0% |

Both supported dates had at least two disjoint event pairs. Equal-date retrieval was **25.98%** for detail, 0% for balance and 5% for count. Omitting any one date left detail ahead. At 50% substitution the corresponding scores were 43.14%, 32.84% and 25%. Without a distance cutoff they were 67.65%, 46.08% and 50%. On 091 alone the two spectral rules tied at 50% substitution. On this date the primary boundary accepts 0.6 of one rival in six, so a single choice matters.

## What does random distance recover?

The count rule earns 5% because every choice ties. After scoring, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3905#issuecomment-8122853208) simulated continuous random distances and found about 10.9% on 119 and 14.4% on 091. We checked the expectation analytically. Assume n independent rival distances and a linked distance independently drawn from the same continuous distribution. Put k = ceil(0.1n). A linked distance must rank j ≤ k among n + 1 distances to fall below the boundary rival. Given rank j, its own rival is higher with probability (n + 1 − j)/n. Averaging over the ranks gives k/n − k(k + 1)/(2n(n + 1)). This mean also applies when an event reuses a linked distance across choices, provided it stays independent of all rivals.

| Date | Rivals | Boundary rank | Random mean | Observed detail |
|---|---:|---:|---:|---:|
| 119 | 34 | 4 | 10.92% | 35.29% |
| 091 | 6 | 1 | 14.29% | 16.67% |

The equal-date random mean is 12.61%. On 091, with one independent linked distance for each of four distinct events and six independent rivals, any success requires a linked value to be the minimum of ten. That occurs with probability 4/10. The second date contributes little evidence. The reviewer's simulation for 119 used artificial pair layouts. Shared spectra, estimated profiles and the observed pairing structure limit inference from either random model.

At 3 dB, 5 m and 15° only 119 contributed, with five event pairs and ten directed choices. Detail recovered 20% at the primary substitution rate. The two-date support requirement failed under this restriction. The dates share animals. Pose measures body orientation, and unknown beam direction, echoes, recording differences or mistaken links could affect the scores. A follow-up needs independent source positions and a threshold fixed on other recordings.

## Replay and checks

From the repository root use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set `S` to the directory containing six original [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) MAT files named `sw14_119aprh10.mat`, `sw14_119bprh10.mat`, `sw15_090aprh10.mat`, `sw15_090bprh10.mat`, `sw15_091aprh10.mat` and `sw15_091bprh10.mat`. Obtain the following tables outside the checkout where permitted.

```sh
set -eu
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codasp.csv -o "$d/codasp.csv"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/time.csv"
curl -fsSL https://osf.io/download/eqvt5/ -o "$d/clickspec.csv"
python -I -B experiments/spectral-pairs/check.py "$d" "$S" > "$d/replay.txt"
diff -u experiments/spectral-pairs/result.txt "$d/replay.txt"
```

[The script](check.py) checks ten hashes and the parent counts. A separate support check recovered the 39 links. A second calculation on those views used rotation objects, removed the band means before fitting slope to paired differences and calculated credit from counts below and equal to each distance. All eligibility decisions and scores agreed, with distances within 10⁻¹¹. Codex wrote the plan, code, checks and report.

## Credit and reuse

Dominica Sperm Whale Project field recordings. [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant. [S58B](../../SOURCES.md#s58b-spectral-labels) by Beguš, Dąbkowski, Sprouse, Gruber and Gero. [S182C and S293P](https://doi.org/10.17605/OSF.IO/A32KE) refer to one spectrum file from Beguš and Sprouse, with analysis by Beguš, Sprouse, Leban, Silva and Gero. [S06](../../SOURCES.md#s06-depth-and-posture) by Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used repaired depth and orientation summaries. @yesetsissenov supplied [wear estimates](../../SOURCES.md#s1821w-wear-estimates), @lemonleks the [catalogue links](../../tools/coda-pairs.md), @Danikanik the [reader](../../tools/s06.md), and @ormeilu the [parent screen](https://github.com/ormeilu/whales2human/blob/c9ec791306/experiments/tilt-transfer/plan.md). Separate terms remain unclear for some tables. No original inputs redistributed.
