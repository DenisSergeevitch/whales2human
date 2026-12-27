# A 2 ms coincidence rarely supplies a historical name

**No same-day test after removing nearby repeats is supported.** The early S01 table has calendar dates but no start times or recording identifiers. Even a match across distinct rows can come from the same short sequence. The [clock audit](id-audiotimebias.md) found no general timestamp bridge via S24G or the historical S07 excerpts. Under the [plan](id-bandcopy-coincide-plan.md), zero comparisons can certify the 60 s gap. The following counts are diagnostics of catalogue labels.

## Coverage and wrong hints

Require two or more candidate names in the supplied Unit, type and click count. Exclude the query itself. Offer the sole distinct IDN matching every interval within 2 ms inclusive, independently of how many references carry it. All other queries receive no hint. No query had multiple matching names among the competing galleries.

| Gallery | Queries | Empty / one name | Competing | No match there | Right | Wrong, true name present / absent |
|---|---:|---:|---:|---:|---:|---:|
| Same day | 1,512 | 45 / 723 | 744 | 724 | 14 | 6 / 0 |
| Same day after exact-copy removal | 1,508 | 45 / 721 | 742 | 724 | 14 | 4 / 0 |
| Separated earlier dates after removal | 1,508 | 275 / 254 | 979 | 939 | 33 | 6 / 1 |

The earlier dates end at least two calendar dates before the query, leaving one full intervening day. Only 40/1,508 queries (2.65%) received hints and seven disagreed with the label. Among 141 competing galleries without the query name, one gave a wrong hint. The screened same-day rule covered 18/1,508 (1.19%) and four disagreed. Reciprocal assignments and reuse of references make the trials dependent.

## Equal opportunities to compare labels

Within each query require both an own-name and another-name reference. The numerators count directed matches, the denominators all corresponding references. Balanced rates average proportions by query, then cell within target date, then date, including zero-match dates. Dates with any match count toward the five-date support rule.

| Gallery | Queries | Dates with matches / total | Unique matched pairs | Same IDN | Different IDN | Balanced same / different |
|---|---:|---:|---:|---:|---:|---:|
| Same day | 743 | 6/20 | 14 | 22/14,016 | 6/14,964 | 0.282% / 0.136% |
| Same day screened | 741 | 5/20 | 13 | 22/13,996 | 4/14,918 | 0.282% / 0.113% |
| Earlier screened | 838 | 13/30 | 47 | 41/34,313 | 6/45,304 | 0.089% / 0.049% |
| Same day on common queries | 476 | 4/15 | 11 | 18/10,642 | 3/10,343 | insufficient |
| Earlier on common queries | 476 | 3/15 | 13 | 11/17,303 | 2/32,173 | insufficient |

Matching was more frequent for the same catalogue name on the two separate screened panels. Eight of the 13 same-day pairs came from 11 February 2010. The comparison on identical queries falls short of five positive dates in both arms. No conclusion about proximity in time, a particular animal or the validity of any disputed ID follows. The label assignment itself can depend on acoustic evidence. Printed interval precision, tempo and unequal numbers of references also affect matching. This is a label audit rather than the date permutation or duration-bin comparison of [#3183](https://github.com/DenisSergeevitch/whales2human/pull/3183).

## Inventory and replay

Use [DominicaCodas.csv from Project CETI and DSWP](../SOURCES.md#s01-dominica-dialogues). Parse both separators day first and filter by year. The 4,930 calls from 2005–2012 use slashes, as do an additional 1,713 calls from 2015 and 154 from 2016 that are excluded. The click-count screen removes 46, the name rule removes 3,265 and the type rule removes 107 more. The 23 retained four-digit codes each occur in just one Unit. This does not independently verify their comparability across recordings. All four calls sharing exact same-day gap vectors were detected before label screening and removed in the sensitivity. Removing every near match would delete the outcome by definition.

Run `python3 -IB experiments/id-bandcopy-coincide.py /path/to/DominicaCodas.csv`. The [code](id-bandcopy-coincide.py) checks the source SHA-256. The [counts by target date](id-bandcopy-coincide-summary.csv) include hint outcomes for all queries and match opportunities only for comparable queries. Blanks denote insufficient positive dates. No source rows are redistributed.
