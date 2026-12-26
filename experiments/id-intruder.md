# A single replacement triggered isolated groups in 34/97 and 40/57 windows

T-2190 · @alitsvin with Codex · [Plan](id-intruder-plan.md) · [Code](id_intruder.py) · [Original](id-intruder-original.csv) · [Substitutions](id-intruder-decisions.csv) · [Files and omissions](id-intruder-results.txt)

**Both gates frequently isolated an inserted peak without choosing it
by confidence.** On original single-row examples neither model issued
a 1+6 split isolating the fourth position. Replacing just that mark
with the strongest eligible unannotated peak from the same interval
triggered 34 such proposals on Remote and 40 on S04. The replacement
might be an unlisted click, an echo or another sound. Its source is
unknown. These are responses to an intervention, not verified false
caller assignments.

| Test panel | Supported singles | Any split before → after | New / lost calls | Isolated fourth before → after, prior to gate | Issued isolated fourth before → after |
|---|---:|---:|---:|---:|---:|
| Remote |97/97|11 → 43|35 / 3|1 → 40|0 → 34|
| S04 |57/60|2 → 41|41 / 2|0 → 42|0 → 40|

The primary increase exceeded ten percentage points on both panels.
Remote gains ranged from 27.03 to 41.18 points omitting each date or
undated recording block. S04 gains were 50.00 and 70.91 points, but
55 of 57 supported trials came from May 20. The other day has only
two examples. Taking the first supported case per file gave 8/24 and
7/13 issued isolated replacements. No primary peak was used twice.

## How inputs were chosen

[#2186](https://github.com/DenisSergeevitch/whales2human/pull/2186)
maximized confidence over alternatives on 2005 audio. A local
follow-up saw isolated inserted peaks on 15/16 and 14/16 newly
split single-row trials. Here hold the other six marks fixed in
[#2166](https://github.com/DenisSergeevitch/whales2human/pull/2166)
unclipped windows. Reproduce the original spectral credits, full
probabilities and decisions on all 537 cases. Each test uses only the
opposite-corpus full [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
gate, with training scaling and original inclusive cutoff unchanged.

Search native channel one strictly between first and last marks using
absolute maxima of a fourth-order 3–20 kHz Butterworth filter run both
ways. Keep peaks over 10 ms from every worksheet mark. Reject clipped,
constant or repeated target cuts. Rank by height with earlier ties,
keeping up to ten separated by more than 10 ms. Replace column four
with the unfiltered 10 ms cut at the first pick. Column order does
not enter partition cost. No marks or files are added to replace
unsupported cases. The CSV mask follows input column order, with
the replacement occupying the removed column.

## Number of opportunities and level

Averaging all seven possible replaced positions per trial, issued
isolation increased by 37.11 points on Remote and 71.68 on S04.
Among cases with ten options, always replacing position four gave
34/95 and 39/52 using the strongest. Uniform choice from those ten
had expected counts 52.4/95 and 39.3/52. This averages repeated
options within a case and uses no best-of-ten confidence search.

Choose instead the nearest raw RMS among available options, requiring
a match within 3 dB. On Remote this left 60 trials, with 12 issued
isolations versus zero on the original fourth mark and 11 using the
strongest on those same trials. On S04 only four qualified with no
issued isolations. **The cross-panel level control lacks support.**

[Diagnostic plan](id-intruder-control-plan.md) · [Code](id_intruder_control.py) · [Per case](id-intruder-control.csv) · [Summary](id-intruder-control.txt).
Median strongest-minus-original RMS differences were −1.91 dB and
−16.42 dB. Keeping the original log RMS partition when calculating
agreement with the changed spectral partition left 25/97 and 8/57
issued isolations. Setting the agreement indicator to zero also gave
25 and 8. This probes only the direct level feature. Peak selection
and signal quality can still influence normalized spectra.

## Cost of withholding every 1+6 proposal

Use unmodified two-row cases only. The table counts errors among
issued proposals and recovery among all two-row windows.

| Test | Correct / all before | Issued before | Correct lost | Wrong lost | Correct / all after | Original correct on true 1+6 |
|---|---:|---:|---:|---:|---:|---:|
| Remote |191/281|203|11/191|5/12|180/281|11/29|
| S04 |57/83|57|12/57|0/0|45/83|12/14|

S04 had no incorrect two-row proposals to remove. Such a veto
would remove every correct 1+6 proposal on both panels. No new
decision policy is recommended from these selected examples.

## Data handling and verification

Following the [source review](https://github.com/DenisSergeevitch/whales2human/pull/2190#pullrequestreview-6488675622),
the decision table omits the original worksheet sample column
(`replaced`). The script verifies local audio and worksheet hashes,
rounds worksheet times to samples, collapses duplicate rows, sorts
the marks and excludes both neighbors of gaps at most 10 ms.
Within each file `start` indexes that filtered list from zero.
The removed mark is at index `start + position - 1` and stays local.
Only `peak` gives a sample location. It is an independently detected
replacement, checked to lie more than 10 ms from every worksheet
mark in that file. A separate worksheet check confirmed this for all
966 Remote and 536 S04 distinct file and peak pairs. No worksheet
times or audio are distributed.

The [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2190#pullrequestreview-6482231338)
flagged the two verification labels. Both logs now identify the test
panel (391 Remote, 146 S04). The
control reads the regenerated 2,426-row table with SHA-256
`d6454c1e2ae771639e3f0e109b6847aae3229eeaa03a0c63e12ec67a180dafc3`.

## Replay

Python 3.11.6 with NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1
and xlrd 2.0.2. Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Use [#1472](id-bootstrap.md)
layouts and the [pinned #2167 table](id-partitionrisk-decisions.csv).

```sh
set -eo pipefail
ref=experiments/id-partitionrisk-decisions.csv
python3 -IB experiments/id_intruder.py ../inputs "$ref" | cmp - experiments/id-intruder-results.txt
python3 -IB experiments/id_intruder_control.py ../inputs "$ref" | cmp - experiments/id-intruder-control.txt
git diff --exit-code -- 'experiments/id-intruder-*.csv'
```
