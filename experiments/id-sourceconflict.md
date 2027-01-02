# Clock alignment explains the apparent discrepancies

[Original audit](id-sourceconflict-plan.md) · [Conditional plan](id-sourceconflict-tag-plan.md) · [Post-score correction](id-sourceclock-plan.md) · [Aggregate counts](id-sourceconflict-counts.csv) · [Checks](id-sourceconflict-results.txt)

**Correction after review.** Our earlier comparison used raw onsets on different clocks. It supplied no evidence of incorrect unique matches. Thanks to the [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2353#pullrequestreview-6487792741) and [second review](https://github.com/DenisSergeevitch/whales2human/pull/2353#pullrequestreview-6488770780) for identifying both offsets. The same candidates remain throughout.

## What the two lookups measure

Search [S01](../SOURCES.md#s01-dominica-dialogues) dialogues using catalogue click count, duration and every gap within 1 ms. The initial comparison requires date via an exact S19A REC lookup, leaving 967 dialogue rows undated. Each candidate is a distinct REC and onset. Neither name, role nor keyed onset selects it. These files reuse the underlying recordings.

The secondary lookup derives date from the REC tag prefix and requires the catalogue IDN on another named focal row of that deployment. Exclude the current key. Including it instead yields 1,248 unique named controls and 979 raw exact agreements. This is a deployment-conditioned locator that uses the supplied ID.

| Named controls out of 1,263 | Unique | Same REC and onset, raw | Same REC and onset, corrected | Same prefix only and onset | Partner recording |
|---|---:|---:|---:|---:|---:|
| Timing with exact REC date | 791 | 768 | 790 | 0 | 1 |
| Deployment conditioned | 1,247 | 978 | 1,009 | 238 | 0 |

**sw133a.** In dialogue minus retagged time, the 22 raw same-record offsets in the first lookup and 31 in the second are all +7,446.3355 s. Add this to sw133a S19A onset for the 1 ms agreement check only. See [#6](https://github.com/DenisSergeevitch/whales2human/pull/6), [#79](https://github.com/DenisSergeevitch/whales2human/pull/79) and [#295](https://github.com/DenisSergeevitch/whales2human/pull/295). In an additional audit after seeing the candidate counts, ordering all sw133a entries within REC and role gives the same offset for 52/52, including roles outside the controls. Counts agree throughout. Exact floating-point timing-vector equality held for 37, with differences below 1 ns for the rest. No offset was needed for other same-REC controls. All 238 prefix-only links have matching onsets under other dialogue recording names (204 sw061b and 34 sw100b). Thus **1,247/1,247** agree at deployment and onset level.

**sw091a versus sw091b.** For catalogue coda 7644 the timing lookup finds role 2 on sw091a, while the keyed sw091b row has role 1. The sw091b retagged and dialogue records include a 0.46 ms gap absent from the five-click catalogue version. Thus its six-click version cannot pass the original equal-count search. The partner candidate is +2,000.2433 s in A-minus-B time. This differs by 41.3 ms from the [documented coda offset](../SOURCES.md#s19a-retagged-deployment) of about +2,000.202 s. Excluding both candidate events, 40 reciprocal unique cross-tag matches with at least four clicks, equal counts and all gaps within 2 ms give a median +2,000.20155 s and range +2,000.1962 to +2,000.2447 s. These separate anchors use the same material. The candidate fits their range, consistent with another receiver hearing the event. It does not pass the strict same-REC check. We retain **790/791** and one plausible partner, without changing its annotation or assigning a producer.

## Missing metadata

[CETI's definitions](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md) designate S58B whale as an annotated producer and focal as production by the tag wearer. Both tables agree on all 1,375 focal flags and 108 blanks. Six keys occur in S01 and S58B only, including two blanks. Five give a unique role-1 candidate on sw078b, including one single click. The remaining single click has two possible locations with roles 1 and 4. All six yield one candidate with deployment conditioning. Single clicks supply no interval evidence.

Of 106 keyed blanks, 59 are on SALLY (15 unique same-event matches, 44 multiple candidates) and 47 on UNID with no dialogue match. Conditioning resolves all 59 SALLY locations. Accepting all positive named catalogue lookups adds only SALLY on a single date. The same five repeated IDs remain. Event links and photographs cannot independently establish who clicked.

## Replay

Supply the [ledger inputs](id-sourceledger.md) plus S01/sperm-whale-dialogues.csv under ../inputs. Python standard library. The script keeps keys in memory and writes only grouped counts.

```sh
python3 -IB experiments/id_sourceconflict.py ../inputs | cmp - experiments/id-sourceconflict-results.txt
git diff --exit-code -- experiments/id-sourceconflict-counts.csv
```
