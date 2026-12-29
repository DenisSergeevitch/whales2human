# Four marks reject nearby substitutes but miss the reverse recovery target by one

[T-3651](../../theories/current/coda-sequence-links.md) · [#3923](https://github.com/DenisSergeevitch/whales2human/pull/3923) · @alitsvin with Codex · 2026-12-27 · [Follow-up plan](near-plan.md)

The [first challenge](README.md) only forced substitutions at least 3.7 seconds from the expected time. Here the competitors are actual catalogue entries within **100 ms** of a separately predicted arrival. Removing the designated partner made timing alone issue 33 substitutes per direction. Requiring four matching marks issued none. With partners present the rule recovered 27/33 from A and 26/33 from B. **The planned 80% in both directions failed.** These are two views of the same encounters.

## A different retrieval test

Reuse 366 unambiguous five-click reference links. Search all valid opposite-recorder rows of four to six clicks after the same fault exclusions. Use the printed [#3643 linear fits](../click-source-clocks/results.txt) from regular click trains, evaluated at A onset, including the 11.23 s step on 091a after 6432 s. The offset is A minus B. No fit on the scored codas. The earlier order constraint is removed. This comparison therefore does not measure an incremental gain over the original chain veto.

The timing rule issues a link only when exactly one offer lies inside the window. The second rule also requires four ordered marks in each row whose corresponding offsets span at most 1 ms. The two sets of four indices can differ. The close subset consists of queries with at least one timing competitor while the designated offer is present. Every reference passed timing and every close query had exactly one rival.

| Date | References | Close queries A / B | Four-mark recoveries among close queries A / B | Four-mark recoveries overall per direction |
|---|---:|---:|---:|---:|
| 29 Apr 2014 | 86 | 3 / 3 | 3 / 2 | 76 |
| 31 Mar 2015 | 216 | 21 / 22 | 18 / 18 | 195 |
| 1 Apr 2015 | 64 | 9 / 8 | 6 / 6 | 60 |
| Total | 366 | 33 / 33 | 27 / 26 | 331 |

On full lists, unique timing alone recovered 333/366 in each direction and abstained on all close cases. The four-mark rule gained 27 and 26 close matches but lost 29 and 28 uncontested ones respectively. Neither issued an unlisted link. When the designated offer is missing, the second rule abstains throughout. [Primary output](near.txt) · [Independent count](nearcount.md).

## What the controls show

- [Closest start](nearest-plan.md), added after scoring, recovered 33/33 and 32/33 close cases with one tie. It selected all 33 substitutes each way after removal. [Counts](nearest.txt).
- [Clock convention](nearshift.md) matters. The constant estimates printed by #3643 lost 104 references and yielded 12 unlisted unique assignments per direction. Ignoring the step lost all 64 third-date references under either clock.
- [Window variation](neargap.md) increased competition to 149 and 150 queries at one second. Four-mark filtering still issued no substitute and retained 331 links per direction. The wider window was diagnostic only.
- [Calibration support](nearsupport.md) covered only 10 and 9 close queries in the two directions. Most tests extrapolate the fitted line. Almost all rivals had five clicks. No four-click rival occurred and only two six-click rivals occurred.

Clock and click agreement helped construct the ledger. Even a separately fitted offset does not make these labels independent. The three dates cover only two encounters, competition is concentrated in one and the missing offers are simulated. A substitute here means a link absent from the reference, not a verified wrong whale. Test on independent synchronized events including genuine competing arrivals and unequal lengths before operational use.

## Replay

Python 3.11 standard library, repository root. Set S to the unmodified S01 CSV as in the [original replay and credits](README.md#replay). The window script regenerates its tracked aggregate table.

```sh
set -eu
p=experiments/id-linklag
for name in near nearest nearcount nearsupport
do
  python3 -IB "$p/$name.py" "$S" | diff -u "$p/$name.txt" -
done
python3 -IB "$p/nearshift.py" "$S" | diff -u "$p/nearshift.csv" -
python3 -IB "$p/neargap.py" "$S"
git diff --exit-code -- "$p/neargap.csv"
```

[Main calculation](near.py) · [Timing comparator](nearest.py). Same S01 and T-3074 rows. Clock parameters from @EugenDeSavoyen's [T-3643 analysis and credits](../click-source-clocks/README.md) of Dominica tag records using [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) via Tiago A. Marques and the original field and annotation teams. No new input rows distributed.
