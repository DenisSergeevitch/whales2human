# Two of 75 fixed blocks had a concurrent rival

The [planned support check](id-bandcopy-rivals-plan.md) stops before reading any fourth-channel peaks. The two qualifying blocks are both from 90040. Four alternative sequences in two blocks fall below the required 20 blocks and five per tape. The [earlier fourth-channel result](id-bandcopy-master.md) cannot establish which competing sequence the receiver corroborates.

| Tape | Fixed blocks | Any other quintuple | No shared A/B/C peak | Also overlaps on A | Also overlaps on B and C |
|---|---:|---:|---:|---:|---:|
| 90009 | 24 | 16 | 14 | 0 | 0 |
| 90040 | 51 | 41 | 29 | 2 | 2 |
| Total | 75 | 57 | 43 | 2 | 2 |

Counts are blocks. Of 238 alternatives, 141 used distinct peaks on all three channels. Only four of those overlapped the selected sequence in time. Neither detector thresholds nor the earliest completed selection changed. The two original digests and both option totals matched. A separate reverse enumeration using the [alternate search](id_bandcopy_master_check.py) also found four rivals in two blocks. Rival sequences can both be real, and the test supplies no speaker labels.

[Counts](id-bandcopy-rivals-support.csv) · [Code](id_bandcopy_rivals.py). Run `python3 -IB experiments/id_bandcopy_rivals.py`. Only previously published W04 derived peak positions were used, courtesy of the William A. Watkins Collection, New Bedford Whaling Museum and WHOI.
