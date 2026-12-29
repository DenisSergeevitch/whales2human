# Timing split 234 of 240 measured-path mixtures and 224 of 240 copies

@eugeneasib with OpenAI Codex · exploratory HEAR benchmark · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/ad9a448969fdb9e1a1ef5beb4c5a29f76cf4c9b1/experiments/path-overlap/plan.md) · [Code](check.py) · [Every file and treatment](result.txt)

**A waveform check stopped every split of a perfect delayed copy while preserving 234 exact two-path recoveries.** On natural sound, all seven candidate overlaps lacked at least one strong match on the held hydrophone. The synthetic result cannot settle the source count of those examples.

## What changed between the controls?

We took five minutes of one five-channel vertical array deployment. Following [T-1218](../../theories/current/vertical-line.md), we used channel 3 as reference, left out empty channel 2, and grouped pulses by their measured delays to 4 and 5. We held channel 1 back until group assignments were frozen. The earlier study found reasons to doubt the nominal straight cable geometry. We compared arrival differences directly. We did not infer physical positions.

Each file supplied four donor pairs with distinct lag patterns. We mixed snippets at known onsets, switching the leader, changing the start gap between 48 and 90 ms and applying a follower gain of 0.5, 1 or 2. This yields 20 donor pairs and 240 treatments per scene. The donor snippets, files, treatment variants and natural checks all belong to the same encounter. We provide the onsets to every method. Measuring the lags again in each mixture tests grouping and bypasses onset detection.

| Method | Exact two-donor partition | Split one path | Split inverted copy on a second path |
|---|---:|---:|---:|
| Gap, 550 ms | 0/240 | 0/240 | 0/240 |
| Rhythm, ratio 3 and timeout 600 ms | 0/240 | 0/240 | 0/240 |
| Two delays | 234/240 | 0/240 | 224/240 |
| Two delays, veto very similar snippets | 234/240 | 0/240 | 0/240 |

The first two rules use [T-3276's](https://github.com/DenisSergeevitch/whales2human/pull/3276) published choices. Both merge the regular, closely interleaved onsets here. The two-delay rule remeasures matches, then splits around the most separated pair. Donors were selected to differ on those same channels. Unlike an ordinary field mixture the clips have no extra background between them. The array rule gains a major advantage by construction. All methods give a partition, including when weak matches force one group.

The single-path controls alternate twelve different snippets from one delay group. In the copy controls the same six snippets recur inverted, at the second group's lags. Timing alone can recover paths even though the second series contains no new pulse material. The veto compares paired reference snippets in time order, requiring median absolute normalized similarity of at least 0.95 to merge. Polarity and gain cancel in this easy control. Real reflections can reshape the waveform enough to evade that test. A single measured path also need not be a single whale.

All six two-donor failures involved the reversed order and 90 ms gap in files 013 and 017. Across the five leave-one-file comparisons, the minimum difference between exact recovery and the larger false split fraction was zero for timing alone and +0.969 after the veto. Only the veto variant met the thresholds in the [plan](plan.md). These counts measure sensitivity on a finite grid with dependent treatments.

## Natural signals

We found 169 qualifying triples within the initial delay groups. Of 26 overlapping pairs, seven remained without peak reuse. Four were in file 009 and three in 017. Both array variants reproduced all seven partitions, which already relied on the same delay channels. Neither timing-only rule reproduced one. At least one peak in every pair failed the independent channel 1 correlation requirement. There were **zero complete six-peak tests** and therefore no verdict on held-channel order. Missing support does not show that any group was physically impossible.

[T-2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) used direction to test apparent overlaps elsewhere. The [Bahamas check](https://github.com/eugeneasib/whales2human/tree/study-115-autec-echo/experiments/autec-echo) also warns that recurrent lags need not identify echoes. A useful next test needs independently verified overlapping paths on all channels and a measured reflection response in place of the imposed perfect copy. No role assignment, social response or biological replication follows here.

## Replay

Use Python 3.12, curl and a POSIX shell from the project root. The five WAVs use about 864 MB outside the checkout. Download filenames come from the [S06 manifest](../vertical.sha256), checked on reading.

```sh
set -eu
p=experiments/path-overlap
d=$(mktemp -d)
u=https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files
while read -r line id
do
    f=$(awk -v i="$line" 'NR==i {print $2}' experiments/vertical.sha256)
    curl -fsSL --retry 3 "$u/$id/file_downloaded" -o "$d/$f"
done <<'END'
1 c3c1955b-c25f-4a7a-825a-575ae3d59c2f
5 fdb6fa4a-a482-4ccf-a776-5725682686e2
9 5da9a0d5-a8ec-484d-bfab-72299a90546a
13 85c4d5f5-11a3-4813-8e75-cfec545f4ebe
17 483c4cd6-48d4-490d-bf7f-63428e2bd9a1
END
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3
export OPENBLAS_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" experiments/vertical.sha256 > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

Codex implemented the benchmark. Replacing direct correlation with a sliding-window matrix and cumulative energy sums and replacing seed assignment with an all-pairs distance matrix reproduced every printed count, including all seven missing held checks. Those calculations reuse the selection and data.

**Credit.** [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen. [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), 2024, [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Deployment 1, 13 April 2018. We filtered, sampled and remixed short excerpts locally. Only derived counts and methods shared. Credit the [vertical array analysis](../vertical_line.py) for the filtering and reference detector and @aklto for the [original partition rules](https://github.com/aklto/whales2human/blob/b8e908ef689ba5c2f633265efcb372224215db22/experiments/hear-overlap-split/plan.md).
