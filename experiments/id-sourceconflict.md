# A deployment lookup resolves six metadata gaps only conditionally

[Plan](id-sourceconflict-plan.md) · [Initial links](id-sourceconflict-links.csv) · [Post hoc deployment check](id-sourceconflict-tag-plan.md) · [Conditional links](id-sourceconflict-tag.csv) · [Results](id-sourceconflict-results.txt)

The [CETI definitions](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md) designate S58B whale as an annotated producer and focal as production by the tag wearer. All 1,375 entries are focal. The 108 blanks mean an unidentified producer in that release. Both spectral tables agree. The six cases missing from S19A are unique keys present in S01, including two of the blanks. There are no nonfocal named S58B rows in these files. S19A Name is constant per deployment including nonfocal rows, so it cannot independently establish a source.

## Dialogue check without coda ID as a search feature

Use S01 catalogue timings to search S01 dialogues by date, count, duration and every gap within 1 ms. The two tables reuse evidence. Neither released name, tag assignment nor keyed start enters the timing comparison. REC-to-date mapping from S19A leaves 967 dialogue rows without an exact recording key.

- 6393, 6394, 6396, 6400 and 6402 each locate one role-1 event on sw078b on 19 March 2015. The first three are on sw078b002_12471 and the others on sw078b002_13206. Four are two-click noise. The single click 6394 has eight possible onsets before date restriction.
- Single click 7486 has two candidates on 31 March 2015, roles 1 and 4 on different tags. Neither single-click case has interval evidence.
- The other 106 blanks consist of 59 sw119a SALLY rows (15 unique correct locations, 44 multiple candidates) and 47 sw103a UNID rows without a dialogue match.
- Of 1,263 named keyed controls, 791 have one candidate with an exact REC-based date lookup. 768 agree with the withheld REC and onset, 23 do not. A unique candidate alone is insufficient.

## Secondary check

Derive deployment days from tag prefixes and require IDN agreement with separate focal rows of that deployment, excluding the current key. This makes the six missing keys unique, placing 7486 on sw090b005_31618. It also recovers the 59 SALLY locations and cannot resolve UNID. Among 1,247 unique control links, 978 agree on REC and onset, 238 agree only on tag prefix and onset, and 31 fail even the latter check. This diagnostic uses presumed wearer identity and cannot independently determine who clicked.

Even the generous ceiling accepting all positive named S01 lookups adds only one distinct ID, SALLY on a single date. The same five repeated IDs remain. No source entry was relabelled.

## Replay

Python standard library with pinned S01 catalogue and dialogues, S19A/retagged.csv and both S58B CSVs under ../inputs, as listed in [sources](../SOURCES.md).

```
python3 -IB experiments/id_sourceconflict.py ../inputs | cmp - experiments/id-sourceconflict-results.txt
git diff --exit-code -- 'experiments/id-sourceconflict-*.csv'
```
