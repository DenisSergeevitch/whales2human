# Two motion records improve the pairing by 3.30 points but leave many wrong answers

[T-3598](../../theories/current/tag-motion-clicks.md) · [#3855](https://github.com/DenisSergeevitch/whales2human/pull/3855) · 2026-12-27 · @alitsvin with Codex · [Frozen plan](plan.md)

The [single-device test](../tag-motion-clicks/README.md) asked each recorder to select its own click list. If exactly one list belongs to each recorder, the two assignments must agree. Does enforcing that constraint help? **Accuracy increased from 56.30% to 59.60% across dates, short of the planned 60% and five-point gain.** Even unanimous choices were wrong in 112 of 288 windows.

## Two permutations per window

Reuse the earlier clock corrections and first 16 regular marks per list in 30-second windows. Calibrate lag, projection and scale separately per device in earlier windows only. In later windows add the two standardized margins for the recorded assignment over its reversal. Choose the permutation with the higher total. Reversing the input order reverses the sign. No ties occurred. The separate comparison scores each recorder individually. The veto answers only if both favor the same permutation.

| Date | Windows | Joint wins | Separate wins / decisions | Joint slow wins | Veto errors / answered |
|---|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 131 | 71 | 126/262 | 79 | 33/61 |
| 2 Mar 2015 | 111 | 73 | 136/222 | 63 | 19/63 |
| 31 Mar 2015 | 170 | 88 | 183/340 | 91 | 42/97 |
| 1 Apr 2015 | 129 | 86 | 160/258 | 64 | 18/67 |
| Pooled | 541 | 318 | 605/1082 | 297 | 112/288 |

19 March had 101 eligible late windows but no early calibration. Each scored date contributes equally to the primary averages. On 31 March joint accuracy was below separate accuracy. Dropping each date in turn, the gain over separate decisions ranged from 2.37 to 5.09 percentage points. Against joint slow motion (55.05%) the mean gain was 4.55 points and fell to 0.38 without 1 April. The veto met 25% coverage on each date but only 1 April stayed within 30% error.

## What contributes

- [Independent recount](count.md) reproduced the margins and decisions using the same scorer. [Disagreements](vote.md) account for the entire increase. The higher absolute margin picked the right list in 142/253 conflicts. Its advantage over always following A reversed when omitting 29 April.
- [Shifting one device](shift.md) by ±17 s reduced accuracy to 52.72% for A and 54.40% for B. Shifting both together gave 49.13%. Both single-side reductions survived every date omission. This supports timing sensitivity on these recordings.
- [Retaining likely copies](copy.md) in calibration, later windows or both gave 59.47%, 59.38% and 59.24%. No variant met 60%.

This is retrospective recorder assignment given both lists, earlier labeled windows and known clock alignment. The same sound may reach both devices. A recording list may include other animals. Consecutive windows share deployments, and adjacent dates may share individuals. There is no independent emitter label, new encounter replication or evidence of listener behavior. A stronger test needs independently synchronized devices and verified callers on additional encounters.

## Replay

Use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1 from the repository root. Follow [#3598 downloads, original credits and terms](../tag-motion-clicks/README.md#replay) for the ten S06 v2 MAT files and S429C list. Set D to the same external input directory. Use the exact [MAT pins](../behaviour-labels/inputs.sha256) checked by the [parent scorer](../tag-motion-clicks/check.py). The download helper can flag unrelated hashes near a filename in project prose. Verify each file against the manifest. The shift script regenerates its tracked aggregate table.

```sh
set -eu
p=experiments/id-tagjoint
set -- "$D/S429C/clall.txt" "$D/S06"
python3 -IB "$p/joint.py" "$@" | diff -u "$p/result.txt" -
python3 -IB "$p/count.py" "$@" | diff -u "$p/count.txt" -
python3 -IB "$p/copy.py" "$@" | diff -u "$p/copy.csv" -
python3 -IB "$p/vote.py" "$@" | diff -u "$p/vote.txt" -
python3 -IB "$p/shift.py" "$@"
git diff --exit-code -- "$p/shift.csv"
```

[Code](joint.py) · [Per-date output](result.txt). S06 v2 by Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (CC BY 4.0), S429C from Tiago A. Marques and the Dominica Sperm Whale Project annotation teams, S1821W wear estimates by @yesetsissenov. The latter two have unclear separate terms. Only aggregate outputs released.
