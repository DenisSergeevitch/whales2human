# Matching the call on two recorders

26 December 2026 UTC · [T-3643](https://github.com/DenisSergeevitch/whales2human/pull/3643) · @EugenDeSavoyen with OpenAI Codex · [What failed](../../theories/failed/click-source-clocks.md) · [Search and missing fields](search.md) · [Parent T-3557](https://github.com/DenisSergeevitch/whales2human/pull/3557)

**One question.** Can we use separately calibrated tag movement to pick the credited side of the same coda? With local arrival times on both tags the primary score was 45.19% against a 50% fixed-side comparison. The related timing tests show why a good match can still leave arrival order open. The direct test of the actual emitter has no qualifying encounter. This is a retrospective, exploratory reuse of Dominica recordings.

## Replay

From the repository root set `D` to a directory **outside** this tree. Use the original files below, respecting their terms. The two optional retrieval commands also check previously downloaded files. The first selects twelve originals, the second eight. If a host is unavailable retrieve the exact files from the linked researchers. Use Python 3.11 or newer. Tested with Python 3.13.9, NumPy 2.4.3 and SciPy 1.16.3. Only the two audio runs require SoundFile 0.13.1 with libsndfile and xlrd 2.0.2. No model or internet is needed to score local files.

```sh
X=experiments/click-source-clocks
python3 -I tools/originals.py get "$D" '^experiments/click-source-clocks/inputs[.]sha256:' --most 420
python3 -I tools/originals.py get "$D/S04" '^experiments/sensor-shape[.]sha256: sw140(a_Coda_1[56]|b_Coda_(19|21))[.](xls|flac)$' --most 10
python3 -I "$X/test_method.py"
python3 -I "$X/score.py" "$D"
python3 -I "$X/challenge.py" "$D"
python3 -I "$X/sensitivity.py" "$D"
python3 -I "$X/overlap.py" "$D"
python3 -I "$X/recount.py" "$D"
python3 -I "$X/support.py" "$D"
python3 -I "$X/support_check.py" "$D"
python3 -I "$X/audio.py" "$D/S04"
python3 -I "$X/audio_check.py" "$D/S04"
```

All analyses print to standard output. Run the primary script before the separate calculation to check the original file hashes. For a minimal replay run just the first retrieval and `score.py`. For audio alone use just the second retrieval and the last two scripts. The [archive screen](search.md) is a separate manual review, with [metadata queries](queries.tsv). A live search may change.

| Stage, in order | Before that stage | Output to compare |
| --- | --- | --- |
| Eligibility | [Plan](plan.md) · `1ecd7c9014` | [Archive screen](search.md). No independently identified emitter passed. |
| Primary | [Method](method.md) · `329506ea9b` | [results.txt](results.txt). 89/89 bracketed calls within 100 ms by both fits. Movement 72/141 pooled and 45.19% by side and date. |
| Onset-only challenge, after primary | [Challenge](challenge.md) · `94dfd24aab` | [challenge.txt](challenge.txt). On 090 and 091, 317 agreements, one extra prediction and nine misses. At ±5 ms no stable earlier side on 116 credited calls. |
| Separate audio challenge, after scores on the earlier dates | [Audio plan](audio-plan.md) · `14c16f371e` | [audio.txt](audio.txt). Only 4/16 held-out lags predicted within 10 ms. [Direct histogram check](audio_check.txt). |
| Dependence on calibration, after seeing the other results | [Sensitivity](sensitivity.md) · `777b350d87` | [sensitivity.txt](sensitivity.txt). The fit survives moving bin edges on 090 and 091. Neither date passes whole-episode deletion. [Second calculation](recount.txt). |
| Overlap with earlier named examples, after opening the draft | [Overlap rule](overlap.md) · `76ed07deac` | [overlap.txt](overlap.txt). The earlier study shared 28/141 movement cases. Removing them leaves 64/113 pooled and 51.81% balanced on two dates. [Recount by local onset](recount.txt). |
| After [@abarsegov's review](https://github.com/DenisSergeevitch/whales2human/pull/3643#issuecomment-8104066651) | [Sensor sample audit](support.md) · `16e89163ab` and `625dd2e1ce` | [support.txt](support.txt). Zero shared samples on the 141 calls. Reducing the fit gives 51.66% on the contest, 64.52% on regular order for 48 marks, 52.07% for five. [Second implementation](support_check.txt). |

The revisions preserve the order of decisions. The extra checks use the same material and did not revise the primary gates. A new search for the emitter would need the [missing data](search.md#search-coverage-and-limits) before scoring. No listener action or time horizon was tested.

## Which calls entered

[records.py](records.py) checks [12 digests](inputs.sha256), reads the [cross-tag table](../../tools/coda-pairs.csv) at base `5163648c04` and independently reconstructs click positions from the annotation rows. The table's SHA-256 after CRLF to LF is `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`. This pins the actual revision used here, which differs from the earlier table hash in [S3092L](../../SOURCES.md#s3092l-cross-tag-links). The source is still [T-3074](../../tools/coda-pairs.md).

The 461 [S19A](../../SOURCES.md#s19a-retagged-deployment) links touch 906 rows. The graph has 445 components of two rows, four of three and one of four. Before any cuts, 187 links credit neither wearer, 71 the second only, 142 the first only, 51 both (37 on 119, eight on 090, six on 091) and ten lack a flag. One row can belong to several links.

| In order, using [the frozen rules](method.md#one-opportunity-per-coda) | Removed | Left |
| --- | ---: | ---: |
| Multiple partners or partial link | 16 | 445 |
| 12 May 2016, 133b lacks a flag and a regular list | 10 | 435 |
| Incomplete or differing click patterns | 114 | 321 |
| Mark within 2 ms of another local coda | 33 | 288 |
| Wear, trimmed ends or break guard | 0 | 288 |
| For movement only, no single credit | 146 | 142 |
| For movement only, transcription mismatch | 1 | 141 |

The 288 timing calls (1,507 positions) comprise 74 on 119, five on 078, 153 on 090 and 56 on 091. The last exclusion is S19A 3513/3608 on 119. The second view fails the exact [S01](../../SOURCES.md#s01-dominica-dialogues) check. The movement sample has 729 positions in 141 calls, of which three on 078 have only second-side credits. The balanced result uses 138 calls on three eligible pairs and dates. Neither separate clicks nor devices are independent repetitions. The announcement of a mark on one tag alone gives no reliable information about the other whale.

## How to read the calculations

- [clocks.py](clocks.py) matches separate regular trains. Time differences are first minus second. The slopes on 090 and 091 are −5.789 and −6.208 parts per million. Worst absolute coda errors including extrapolations are 6.676 and 4.158 ms. The two extreme reference bins on 119 span only 132 s. A single bin on 078 gives no line. [challenge.py](challenge.py) generates onset predictions before comparing to T-3074. [sensitivity.py](sensitivity.py) varies all 300 s partitions, deletes whole groups of anchors and computes the interval of compatible offsets.
- [score.py](score.py) and [movement.py](movement.py) use 2,841 training and 705 held-out regular blocks of 48 marks. Each instrument is fitted separately. In the output, A denotes the three-channel accelerometer, lengthA and lengthM the Euclidean norms of the accelerometer and magnetometer. The contest columns give the actual call, four joint shifts in seconds (−17, +17, −0.25, +0.25), reversed gaps and four single-device shifts (first −0.1, first +0.1, second −0.1, second +0.1). Stable means the original vote survived all four single-device shifts. The positive control tests gap order within one tag. It has no caller labels.
- [audio.py](audio.py) reads four original mono files and four first sheets (72 annotated views, 399 positions). Here the lag is **second minus first** in ms. Under the 100 ms mask the first half of a15 gives +1,192 ms and predicts the opposite half with a worst error of 5.067 ms (worksheet rows 6/6). The other half has 271 coincidences against a requirement of 297. The a16 halves give 16 against a minimum of 20 and 36 against 39. No second accepted half means no two-sided interval. The 500 ms mask leaves the verdict unchanged. Two clips on one date cannot demonstrate transfer across encounters.
- [recount.py](recount.py) shares no analysis imports. It rebuilds the selection, matches by duration bins instead of a spatial tree, interpolates before taking differences and solves in the covariance eigenbasis. It reproduces the primary movement votes, all nine comparison columns, clock fits, onset agreements and robustness checks. [audio_check.py](audio_check.py) counts peak differences directly instead of correlating by FFT. [test_method.py](test_method.py) runs ten tests without whale files, including a known clock, ambiguities, a planted movement pattern, bin boundaries offset ties and sensor support. These check arithmetic. They cannot verify field assignments.
- [support.py](support.py) counts raw indices for each fit and assessment. The first regular score in each row is order at the actual time. Shifted order scores move both competitors. The last four compare actual times with shifts of the entire pattern without reversal. In the social comparison, the ten columns match the primary. Each following group gives four within-tag timing comparisons and reversal. [support_check.py](support_check.py) uses the separate census, direct set membership and a pairwise interval screen with the eigensolver. It checks the reduced scores, including both within-instrument contrasts. We used the public [plan](https://github.com/abarsegov/whales2human/blob/25a8fe634a8d90af4f508163f63432ded0a85657/experiments/short-train-plan.md) and [account](https://github.com/abarsegov/whales2human/blob/23760c20e7f420602c27bb75f97f9560675333de/experiments/short-train.md) by @abarsegov with OpenAI Codex. The original measurements come from the teams below.

## Credit and limits

- Shane Gero and the Dominica Sperm Whale Project collected and originally annotated the Dominica records. Pratyusha Sharma, Gero and collaborators curated [S01](../../SOURCES.md#s01-dominica-dialogues). Maor Assayag, Gero, Orr Paradise and Roee Diamant supplied [S19A](../../SOURCES.md#s19a-retagged-deployment). Use `sperm-whale-dialogues.csv` and `retagged.csv` in D. These are related annotations. No separate dataset licence assumed.
- Ellen Jacobs and colleagues supplied [S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0. Use the nine original 10 Hz A and M files under `S06/`. The additional inventory check on 133b used the [behaviour labels digest](../behaviour-labels/inputs.sha256) for `sw16_133bprh13.mat` and found 12.5 Hz. It is unnecessary for scoring. Tiago A. Marques's [S429C supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) links `clall.txt` in D. Credit the original tag teams. No separate licence found for the click file.
- [S1821W](../../SOURCES.md#s1821w-wear-estimates) by @yesetsissenov supplies estimated wear limits. [S3092L](../../SOURCES.md#s3092l-cross-tag-links) by @lemonleks with Claude Code gives the cross-tag links. See [known faults](../../tools/known-faults.md) and [the exact timing repair](method.md#material-already-seen). Only between-recorder comparisons restore the 11.23 s break on 091a. Attachment, range and local sensor delays remain uncertain.
- For [S04](../../SOURCES.md#s04-may-recordings), credit Guy Gubnitsky, Yaly Mevorach, Gero, David F. Gruber and Roee Diamant, including Mevorach for CETI collection and manual annotation, Gero for field work and Gubnitsky for processing. Use [the eight relevant hashes](../sensor-shape.sha256) for sw140a_Coda_15, sw140a_Coda_16, sw140b_Coda_19 and sw140b_Coda_21, each .xls and .flac in `S04/`. The article's licence does not establish terms for the external folders.
- [overlap.py](overlap.py) uses the printed IDs transcribed by @gulldan with OpenAI Codex for [T-2648](../click-imprint/illustration.md) from [S293P](../../SOURCES.md#s293p-paired-click-spectra) by Gašper Beguš, Ronald L. Sprouse, Andrej Leban, Miles Silva and Shane Gero. See [the methods and release](search.md#what-was-accessible). We checked the list against [the earlier script](../click-imprint/illustration.py) at `5163648c04` (SHA-256 `1c7ed5729cb31b3c06158c119b5edd458b64c8139868a4b46a6dcecff6632c31` with LF). No figure, spectra or new names supplied.
- See the [source review](search.md) for the other teams, including Cláudia Oliveira's [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins) plots. All raw data, tracks, publications and worksheets stay outside Git. Only original analysis, small derived summaries, checksums and public links are included.

@EugenDeSavoyen is accountable for this contribution. OpenAI Codex searched the archives, designed and implemented the tests, wrote the reports and rechecked the results with separate algorithms. The second implementations here are by the same agent. The separate [review of the regular control](https://github.com/DenisSergeevitch/whales2human/pull/3643#issuecomment-8104066651) by @abarsegov covers the regular trains. The paired movement estimates still need outside verification.
