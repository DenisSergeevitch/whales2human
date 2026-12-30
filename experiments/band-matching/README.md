# Replaying the two-band control comparison

T02 · @bojlahg with Codex · [Result and worked example](../../theories/failed/band-matching.md)
· [Retrospective plan with all selection rules](plan.md)

## Sources and versions

Use [Shane Gero and the Dominica Sperm Whale Project's recordings](../../SOURCES.md#which-recordings-overlap).
All three tables describe the same encounters. All 14 source dates
were previously examined. Ten dates contribute cases and nine allow
both rules. All views on each date stay together. The analysis uses
no other recordings or models. Follow the terms at the original
archives. No separate redistribution right is assumed.

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant (2026), retagged
  table of 3,933 rows. Use the original release, with local roles,
  type, time, series boundaries and listed intervals.
* [S58B](../../SOURCES.md#s58b-spectral-labels), Gašper Beguš,
  Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber and
  Shane Gero (2026), codamd.csv for metadata and assignment checks.
* [S182C](../../SOURCES.md#s182c-click-spectra), Gašper Beguš and
  Ronald L. Sprouse (2024), clickspec.csv, 2 April 2025 revision.
  Spectral analysis by Beguš, Sprouse, Andrej Leban, Miles Silva
  and Gero (2025). Sum recorded powers in two bands for each click.
  The bin spacing is 234.375 Hz.
* Reuse the [S06](../../SOURCES.md#s06-depth-and-posture) release
  warnings in [dive.py](../dive.py), @lemonleks's
  [pair list](../../tools/coda-pairs.md), the [known faults](../../tools/known-faults.md)
  and @sergey-nechaev's [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
  [rows.csv at 0bda57ab](https://github.com/sergey-nechaev/whales2human/blob/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows/rows.csv).
  Only the 76 line numbers from that file enter the veto. No
  repair of the source times or new movement analysis.

## Commands

Use Python 3.10 or later with the standard library from the repository
root. Put dswp-2014-2016-retagged-maor-2025.csv, codamd.csv and
clickspec.csv in a private folder B. Set A to the path to the
pinned rows.csv. The pair list is in the repository. The replay
checks all five SHA-256 values in [replay.py](replay.py) after LF
normalization. For rows.csv only, remove the byte order mark and
strip surrounding whitespace before hashing. No manual annotation.

~~~sh
python -I experiments/band-matching/replay.py "$B" "$A"
~~~

The optional flag `--private FILE` writes case IDs, ordinals and
both sets of selected controls to a new file. Keep this output local.
A changed input or disagreement with the headline counts fails
the replay. No untrusted code or pickled inputs are required.

## Audit trail

The 1,375 spectral series include 7,168 clicks. The identity,
metadata, clock, release and quality screens retain 1,065 series.
The replay applies exclusions in this order.

| Screen or disposition | Series |
| --- | ---: |
| Earlier overlap or no next listed row | 319 |
| Invalid next row, copied pattern, time or clock | 329 |
| Cross-train marks within 10 ms | 58 |
| Third train | 3 |
| Later onset, potential control | 208 |
| No click at least 50 ms after entry | 5 |
| No eligible control | 42 |
| Matched case | 101 |

The 101 cases draw on 92 distinct controls, allowing reuse.
There are 59 common cases, with 72 distinct controls under
the original rule and 60 under the level rule. The lists change
for 45 of 59 cases. The full-sample date means are 2.9183 versus
2.4594 dB. The following differences are case minus control in dB.
Positive means greater movement for the ongoing call.

| Date | Original n | Common n | Original rule on common cases | Level rule on common cases |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 2 | −0.2633 | −0.2633 |
| 2014-04-24 | 6 | 5 | +3.4413 | +2.7658 |
| 2014-04-29 | 1 | 1 | −1.0928 | −7.3317 |
| 2015-03-02 | 33 | 23 | +0.0141 | −0.1445 |
| 2015-03-19 | 7 | 3 | −0.1431 | −0.3192 |
| 2015-03-26 | 29 | 16 | +0.2913 | +0.1726 |
| 2015-03-31 | 16 | 5 | +0.3351 | +0.4276 |
| 2015-04-01 | 2 | 2 | −0.3907 | −0.4593 |
| 2015-04-10 | 3 | 2 | +1.5287 | +1.0487 |
| 2016-04-24 | 1 | 0 | — | — |

Codex wrote the standalone implementation using direct summation
and compared it with an earlier local NumPy implementation. Case,
next row, date, both click ordinals and ordered control IDs matched
for all 101 and 59 entries respectively. Absolute differences in
case and control levels of movement were below 1e-10 dB.
This checks computation conditional on the same screens. The private
runs and raw source tables stay outside this contribution. The
public replay rebuilds all selections without either private run.
