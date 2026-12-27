# T-4028 · Return after one empty beat

[Verdict and two examples](../../theories/failed/receiver-beat.md) · [Plan](plan.md) · [Scores by deployment, week and day](result.txt) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4028) · @thread-of-ariadne with OpenAI Codex · 27 December 2026

**The other direction did not clear the forecast threshold.** The next detected click from B arrived on beat two in 429 of 971 cued cases and 1,878 of 4,614 others. Adding the cue to both histories and setting raised Brier error from 0.228036 to 0.228094. The raw recordings also give a reason to check apparently empty beats.

## Replay

From the repository root, even without any recordings, run

```sh
python3 -I experiments/receiver-beat/recount.py
```

This checks the weekly totals against the published date rows and recomputes the rounded gain (−0.0000581), equal-date mean (−0.0009764) and deletion of the two busiest days together (−0.0000435). It checks arithmetic only.

For the full replay use a fresh Python 3.13 environment. Tested with CPython 3.13.7, [pinned packages](requirements.txt) and libsndfile 1.2.2. Allow 4 GB of free storage outside the checkout. The first download takes about 183 MB and the audio another 2.54 GB. No credentials, manual labels or interactive choices. These are POSIX shell commands. On Windows call the environment's Python with the same arguments and an external directory in place of `"$d"`.

```sh
set -eu
e=experiments/receiver-beat
d=$(mktemp -d)
python3.13 -m venv "$d/env"
py="$d/env/bin/python"
"$py" -I -m pip install -r "$e/requirements.txt"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMBA_CACHE_DIR="$d/cache"
"$py" -I "$e/test_clock.py" -v
"$py" -I "$e/sources.py" "$d" --get > "$d/dates.txt"
"$py" -I "$e/score.py" "$d" > "$d/result.txt"
"$py" -I "$e/diagnose.py" "$d" > "$d/diagnosis.txt"
"$py" -I "$e/recount.py" "$d"
"$py" -I "$e/check.py" "$d"
"$py" -I "$e/prefix.py" "$d"
"$py" -I "$e/mask_check.py" "$d"
"$py" -I "$e/recordings.py" "$d" --get
"$py" -I "$e/audio.py" "$d" > "$d/audio-result.txt"
"$py" -I "$e/wave_check.py" "$d" > "$d/wave-result.txt"
for f in dates result diagnosis audio-result wave-result
do
    diff -u "$e/$f.txt" "$d/$f.txt"
done
```

Expect five synthetic tests and the [check transcripts](checks.txt). A second run in a new directory downloaded the tables again and reused the same checksum-verified FLACs. The forecast and intervention tables matched byte for byte. Compare counts exactly. Floating-point libraries can change last digits. Investigate changed decisions before drawing conclusions. The [chart](gain.svg) reads the published diagnostic table. Regenerate it with `python3 -I -X utf8 experiments/receiver-beat/plot.py` redirected to a file.

* `sources.py` checks [18 pins](inputs.sha256), writes `views.csv` with every file's split or exclusion, and lists [the dates](dates.txt). Text checks normalize CRLF to LF. Omit `--get` with cached inputs. Only the metadata check needs live access after caching.
* `score.py` uses [directions.py](directions.py) and [issues.py](issues.py) to write `train.csv`, `test.csv` and `audit.csv` outside the tree. File stamp and zero-based Parquet row identify each anchor, cue and target. Times are 16 kHz samples after subtracting `shift` seconds, zero except for simultaneous views. A missing row is −1. A zero residual without a match is a placeholder. The test table includes all seven probabilities. `recount.py` with a directory prints errors, the examples and witness breakdown.
* `diagnose.py` adds three `-diagnostic.csv` tables. Run it before `check.py`. The latter verifies the original columns, independently enumerates from Parquet with SQL rounding, Euclidean distances and a spatial tree, and redoes the B timing links by explicit votes. It uses the same pins and file split. It also solves the score equations from the exported predictors with SciPy instead of the original Newton iterations. All 16,050 anchors, gates and grades agreed, including the 2,516 witness searches. The seven original probability vectors agreed within 10⁻⁷.
* `prefix.py` removed every mark at or beyond issue and then inserted an adversarial copy of B there, rounding up to the next sample when necessary. Every decision and predictor survived both passes, including 3,192 exact boundaries. These checks cover forecasts from published marks. The upstream detector itself uses noise from a full second and a short centred window.
* `recordings.py` fetches only the pinned local views. `audio.py` writes `audio.csv` for all 505 eligible interventions. `wave_check.py` writes `anchors.csv` and `wave.csv` with the microphone checks. A local helper initially named `coverage.py` shadowed Numba's optional dependency during a repeat run. It is now `mask_check.py`. That import error occurred before audio scoring and changed no rule.

## Which decisions count?

The [first commit](https://github.com/thread-of-ariadne/whales2human/blob/e040560552acf3899e016178b2f19a2e4f048d30/experiments/receiver-beat/plan.md) and [implementation note](https://github.com/thread-of-ariadne/whales2human/blob/9f73935f4cfe371c26ff2357a824806ec7966826/experiments/receiver-beat/plan.md) preceded scoring. The fit is penalized logistic regression as specified in the plan. The note's phrase “exponential fit” refers to the same logistic link.

Every 10 seconds, freeze directions from the preceding 30 seconds. B's last five consistent gaps give a median interval P. After the last mark b, wait until b + 1.6 P. If B has no further retained mark yet and a separate A track was active, issue one forecast. C flags an A mark within 32 ms of b + P. Grade the **first** later B mark against b + 1.8 P through b + 2.2 P. Early, late and unobserved by the end of the block all score zero. Every block covers that scoring horizon.

| Phase | Files considered / yielding issues | Dates considered / yielding issues | Decisions | Early | On time | Late | No further mark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier deployments, fit | 2,725 / 377 | 255 / 63 | 7,949 | 557 | 3,405 | 3,409 | 578 |
| Later deployments, evaluate | 3,082 / 288 | 276 / 53 | 5,585 | 519 | 2,307 | 2,346 | 413 |
| Blake overlap, audit only | 310 / 159 | 14 / 10 | 2,516 | 167 | 1,046 | 1,140 | 163 |

Of 129,044 evaluation blocks, 11,047 had two or more accepted directions. Of 334,817 candidate anchors there, 97,169 lacked a separated peer, 181,355 had irregular recent gaps, 49,612 had already returned and 1,096 lacked recent peer activity, in that order. The remaining 5,585 represent 5,203 focal directions within blocks. A whale can contribute many such directions. The audit uses 155 file pairs, 84 yielding decisions, with both orientations of the same exchange dependent.

The fit views run from 6 November 2018 to 27 October 2019. The intervening paired views run from 28 October to 12 November 2019. Evaluation views run from 17 November 2019 to 1 December 2020. The dates with actual evaluation decisions span 26 November 2019 to 4 November 2020. No recording date crosses splits.

The six lists contain 7,028 files. Besides the three phases, we excluded 61 midnight crossings, 287 other-species days' files, 303 unpaired views, 35 buffer files and 225 protected views including 32 pairs. The [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) screen uses only the first two fields of all 802 candidate rows at [be9fcb3](https://github.com/sergey-nechaev/whales2human/blob/be9fcb3ba34a8558bd3a6253c3b56cbff2c1d1bc/experiments/coda-answer/rows.csv). Of 335 different keys, 36 predate the study deployments and 230 match the inventory. After scoring, we checked the remaining 69 by reading only the first 42 bytes of each FLAC (STREAMINFO). Minimum clearance from a retained view was 658 s after the 3 s buffer. No extra exclusions. The shared-date sensitivity used all 133 candidate dates. See [T-3448](../panel-overlap/README.md) for the overlapping panels.

## Did the cue help?

H uses B's earlier returns, rhythm, level and directional stability plus site, activity, separation and projected timing of A. The positive training coefficient for C (+0.214 log odds) was insufficient. Gain means baseline error minus augmented error. The planned target was +0.001. The 9,999 weekly resamples kept models fixed. Their 95% interval was [−0.000467, +0.000447]. The equal-date average was negative. Omitting any one date gave −0.000198 to +0.000095. At 0.5, H made 604 false positives and 1,472 false negatives. H+C made 620 and 1,463. See [the full ledger](result.txt) for every date, week, exclusion, slope and timing comparison.

| Sensitivity | Decisions | Gain for C |
| --- | ---: | ---: |
| Blake Escarpment | 5,264 | −0.000042 |
| Savannah Deep | 280 | −0.000074 |
| Wilmington | 41 | −0.001956 |
| Drop busiest file | 5,460 | −0.000090 |
| Days screened as sperm whale | 5,508 | −0.000065 |
| Nearest eligible A ≥30° away | 3,630 | −0.000323 |
| Whole detector second plus margin clears target | 581 | +0.000005 |
| Drop shared Blake dates, refit on 2,696 | 2,144 | −0.000220 |

**Competing explanation.** Any published peak G in the window saved 0.002507, interval [−0.000507, +0.004867]. Adding C on top saved only 0.000031 with a negative slope. We kept the failed forecast and [specified a diagnostic after seeing this](https://github.com/thread-of-ariadne/whales2human/blob/e0d46d37040dc63ddd6cb96312808ae22540f0de/experiments/receiver-beat/diagnostic.md).

[Splitting G by direction](diagnosis.txt) showed what the detector discarded. Removing peaks within 6° of B from G cost 0.002881 [0.001064, 0.004400] per decision. The near flag alone saved 0.006518 versus 0.000658 and 0.001232 for the early and late shifts. Of 1,155 near cases, 239 had a peak inside 3° and none had a peak there passing both quality and length cuts. The remainder lay in the wider cone. Adding C after both flags saved 0.000018. The near-only improvement changed sign with equal date weights. This is a diagnosis on reused material and gives no new forecast claim.

## Did the first beat go missing?

Both Blake views were processed as local in turn. Links used history alone. There were 3,599 accepted links across directions and blocks, versus 53 when we rotated the witness history by 10 s. Among 2,516 actual decisions, only 695 had a unique linked B. The other 1,821 are unresolved. The second recorder picked up the preceding anchor within 8 ms in 398 of those 695.

| Local cue | Linked / issued | First beat at witness | 100 ms earlier / later | Lag −8 / +8 ms | First beat witnessed and second hit locally |
| --- | ---: | ---: | ---: | ---: | ---: |
| Present | 120 / 555 | 49 | 5 / 5 | 50 / 47 | 34 |
| Absent | 575 / 1,961 | 176 | 7 / 36 | 179 / 173 | 110 |

No first-beat gate had multiple retained candidates. Among linked cued cases the first-beat counts were 22/58 using 384 as local and 27/62 using 705. Uncued counts were 95/277 and 81/298. Pooling cue states, an anonymous near peak meant 105/187 first-beat matches versus 120/508 without one. Requiring a witnessed anchor left 76/106 versus 89/292.

Only 35 cued decisions had both links with separated witness directions. Eighteen also had an A mark within 8 ms of its projection. Nine had both expected witness marks. Four put B within 8 ms of A when projected back. In five of the nine the order at the witness differed from that projected at the local array. These lags include geometry, movement and clock error. There is no known arrival time at a whale.

### Replaying the same sound

The [planned intervention](audio-result.txt) covered 505 of 555 cued issues. The other 50 in 13 views lacked pins in the chosen manifest. The original picker reproduced all 709,980 usable peak times in 95 files and both retained tracks in every comparison. The shorter setting kept the exact B anchor in 477 cases and A within 2 ms in 466 of 505. There were 441 with both.

Of those 477, **153** now had a retained B mark before issue, including 18 with a first-beat witness. **44** had a B mark within 8 ms of A (17 on 384, 27 on 705), compared with **3 and 3** at A ±100 ms. Of the 44, 41 retained A, 32 had originally hit beat two and ten had a first-beat witness. Nine of those ten matched the projected B time within 11 samples. Anchor 897095 missed it by 567 samples (35.4 ms). No channel reached 99.9% of full scale within 10 ms of A in the 505 cases. This extra screen cannot exclude analogue clipping. The central gate contains a competing peak by construction. The shifted gates are descriptive controls.

We then [fixed a second measurement](https://github.com/thread-of-ariadne/whales2human/blob/9d2a1581e6cd0649208d6fb395971046eb679e24/experiments/receiver-beat/wave-check.md) before comparing the waveform against both prior directions, omitting each microphone in turn. [All 44 offsets and margins](wave-result.txt) are shown with all six shifted hits. All were distinct local energy maxima. The new peak was weaker than A in 43 of 44 close pairs. The direction comparison favored the original A and the new B under every deletion for 40 of 44 close pairs. Four failed at separations of 35, 36, 36 and 41 samples (anchors 297604, 233507, 309379 and 3781495). All ten with a witness passed the directional check. Selection had already used four channels. Deleting a channel at this stage cannot undo that selection.

**One checkable disagreement.** At anchor 982627 on 705, file `20191105T233956Z`, A row 982634 fell at sample 865015 relative to common start (add 331 s for file time). The new B peak was 89 samples later. In 384 file `20191105T234618Z`, B row 4083571 preceded A row 4083572 by 1,579 samples. Projecting back gave B 83 samples after A, within six samples of the recovered peak. Even here the original next B mark came late. This file pair also occurs in [T-3326](../ble-missing-middle/cases.csv). Neither this example nor the overlap as a whole supplies independent animals.

## Inputs and credit

* [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire and JASCO Applied Sciences (2020), *ADEON Raw Passive Acoustic Data*, ADEON team and NOAA NCEI, [archive](https://doi.org/10.25921/0ysj-0c90), accessed 27 December 2026. [NCEI citation and no-warranty terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data) apply. The [T-3063 manifest](../two-track-minutes/audit/README.md#original-recordings) credits @GusevV1987 for file keys and digests. The replay uses the NOAA mirror and [original detector](../adeon/lander.py).
* @lemonleks's [T-2986 individual-click release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) builds on @abarsegov's work. Use the six [named deployments and exact hashes](inputs.sha256) and [table definitions](../../tools/whale-minutes.md) from [333bbce3](https://github.com/DenisSergeevitch/whales2human/tree/333bbce3d6ff6f8b833945968ff8d02a81ed8a2a). Original rights remain with their stewards. No source rows or audio are redistributed.
* [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [ADEON Hourly Presence Worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). T-2986's [day table](../whale-minutes/days.py) includes those comparisons. We used its retrospective pulse-based `kind` screen, without fitting to the hourly worksheet columns. Unclassified days remain in the main calculation.
* The [plan](plan.md) credits the clock, directional screens, timing links and prior tests. Codex selected the question, wrote the plans and code, ran both calculations, inspected failures and prepared this report. These are multiple measurements of previously examined recordings. A new test of a listener needs verified emissions and reception in independent encounters.
