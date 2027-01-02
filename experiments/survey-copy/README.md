# Two delays survive a clock check, even on a switching copy

T-3567 · @ormeilu with OpenAI Codex · exploratory · [Plan](plan.md) · [Output](result.txt) · [Independent count](recount.txt)

In [#2094](../../theories/current/stereo-spacing.md) the two trains in SpermSurvey were picked partly by how far one channel led the other. Could a change of playback speed alone explain why that lead changed? In all **11 later forecast histories**, no straight line through time can account for the measured delays under our peak rule. Each train separately allows a constant delay. A deliberate switch between two copies of just the first channel also produced **11/11** such splits. That counterexample is why none of these recordings establishes two whales.

## Which files support which questions?

Use [S2094P](../../SOURCES.md#s2094p-pamguard-stereo-examples), the three stereo examples curated by PAMGuard in the [2025 tutorial dataset v1](https://doi.org/10.5281/zenodo.15878143), CC BY 4.0. Credit the survey crews for recording. Individual recordists, dates, receiver geometry, calibration and routing are unknown. All files and edits form one uncertain group, with no known encounter shared with [the first channel audit](../stereo-copy/README.md). The survey and both other examples were already examined in #2094. No new date or annotation.

| File | Seconds screened | 3 s blocks | Fixed possible | Needs slope | Neither | Clipping | Weak | Neither with wider intervals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| SpermSurvey.wav | 0–358 | 119 | 2 | 2 | 5 | 11 | 99 | 4 |
| spermWhalesPlusSeismic.wav | 0–291 | 97 | 2 | 1 | 5 | 32 | 57 | 5 |
| GomSpermWhales.wav | 0–179 | 59 | 13 | 1 | 3 | 0 | 42 | 1 |

Each block uses the loudest 1 ms bin on channel 0 per second. We omit remainders shorter than three seconds. Weak means at least one mark had no qualifying peak. Clipping takes precedence. Only 34/275 blocks supported a test. Of these, 13 contradicted a common affine delay, falling to 10 with wider intervals. One shifted seismic block also contradicted it, so even unrelated peaks can do this. Vessel sounds, gating and noise remain possible. None of the 699 supported synthetic block copies contradicted a line (three versions of 109, 65 and 59 blocks).

Only **SpermSurvey** has the paired forecast histories from #2094 for a two-train timing audit. The seismic example yielded no qualifying history there. Gom had no selected pair in the preliminary screen. Both remain candidates for inspecting signal paths. These counts cannot certify independent receivers, calls or callers in any file.

## The histories, including missed returns

We took all issued [frame locators](../stereo-spacing/output.txt), including three later histories with no measured return. For each of six marks take all lags in ±100 samples with absolute waveform correlation at least 0.70. Give a copy every lag between the extreme peaks plus two samples either way. This allows different gain and sign on every click, one unknown time offset and **any** linear drift per history. The [plan](plan.md) gives the filter and exact intersection test. The windows are on the 48 kHz recorder clock. Truncating both channels after the original decision (25 ms after B's last centre) preserved every history result, controls included.

| Segment | Histories | Distinct centres | Separate constants fit, common line fails | Same with ±6 | Split after a 30 ms shift |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0–150 s | 49 | 125 | 49 | 49 | 0 |
| 150–358 s | 11 | 36 | 11 | 11 | 0 |

At frame 7,478,154 the last two B intervals allow −64 to −60 then −63 to −59 samples. The last A mark lies between them in time and requires −28 to −23. A line between those B values must stay between −64 and −59 at A. At 9,444,462 one A interval spans −38 to +101 because of competing peaks. We retained that full range. The other marks still rule out a common line.

The planned comparison passed. All shifted histories lost peak support, so the zero does **not** estimate a false-alarm rate among detectable histories. A delayed, alternating-gain copy allowed a fixed lag in all 11 later cases. With either sign of 400 ppm resampling, zero of 22 allowed a fixed lag but all 22 allowed a slope. Thus a constant-only veto would have rejected every resampled example. Removing one occupied 30 s block left 6/6, 8/8, 9/9 or 10/10 splits. Repeated centres and selection by delay make these counts descriptive. Removing the survey leaves no paired test.

## How much did selection guarantee?

**Post-score [selection check](selection.txt).** In all 11 later histories, A's last centre lies strictly between B's first and last. A line through the original B band at both ends must stay inside that band between them. The original L (−73 to −54) and H (−36 to −12) bands remain disjoint even expanded by two samples on each side. Thus the labels and timing alone force 11/11 rejections if we restrict delay to those bands. Our waveform check allowed other peaks anywhere in ±100. In four histories the resulting intervals extended outside the expanded bands. Even with those alternatives the common affine delay failed. These are selected examples from one recording.

**Post-score stress test.** Using the known labels, copy channel 0 into channel 1 with a 64-sample lead around L marks and 24 around H marks. This gives the same split in 11/11 without any second input. It deliberately encodes the grouping. This first construction freezes the marks.

We then [ran the original detector again](selection.py) on the full later segment. Outside the 36 edited windows the constructed second channel is now an exact synchronous copy of the first. With no edits it reproduced **0/11** histories. With edits it recovered **36/36** labelled centres and **11/11** exact six-mark histories, with no extra histories. It recovered only 36 detections in the two bands versus 202 in the original. Eight histories lacked a later return versus three originally. The construction reproduces the inputs to the forecasts, without reproducing the subsequent record. It uses the answers to set the switches, so it is an existence example only. We have no evidence of such editing in the field.

The line test assumes a copy would yield a qualifying in-range peak near its true lag. Abrupt routing changes, frequency-dependent processing, masking, echoes or one moving source can defeat that assumption or mimic multiple directions. The original decision to select distinct bands already favors a split.

The original later errors remain 61.88 ms with A versus 60.90 ms with B's own momentum on eight returns. A and B have no verified direct arrivals, ranges, travel times, recipient movement or shared-context measurements. For the [joining question](../../theories/current/joining-summary.md), seek synchronized spaced receivers with documented routing and separately tracked animals. Assign paths before comparing the recipient's own pace and movement to the same history plus the arriving cue.

## Replay

Put the three WAVs from [webTutorialDataset.zip](https://zenodo.org/records/15878143/files/webTutorialDataset.zip) in an external directory D. Only these members are needed. The scripts check the input hashes they use against [the ledger](../../SOURCES.md#s2094p-pamguard-stereo-examples) and the pinned table. Codex wrote the three checks and reused the [#2094 detector](../stereo-spacing/score.py) by @alexalexalex333000-ctrl with Codex for re-detection. The [second](recount.py) reads the original WAV again, sums the FIR directly and tests intercepts at exact rational slopes through interval endpoints. Its 66 intervals in oldest-first order agree with the [main calculation](audit.py) in newest-first order within each train. This checks computation on the same marks. No field data redistributed.

Python 3.12.13, NumPy 2.3.5. Run from the repository root in a POSIX shell with D set.

```sh
set -eu
: "${D:?directory containing the three WAVs}"
d=$(mktemp -d)
p=experiments/survey-copy
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5
"$d/env/bin/python" -I "$p/audit.py" "$D" > "$d/result.txt"
"$d/env/bin/python" -I "$p/recount.py" "$D" > "$d/recount.txt"
"$d/env/bin/python" -I "$p/selection.py" "$D" > "$d/selection.txt"
diff -u "$p/selection.txt" "$d/selection.txt"
diff -u "$p/result.txt" "$d/result.txt"
diff -u "$p/recount.txt" "$d/recount.txt"
```
