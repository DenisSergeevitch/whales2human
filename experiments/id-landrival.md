# Nine rivals also match the main timing pattern on AMAR705

[Plan](id-landrival-plan.md) · [Code](id_landrival.py) · [Days and omissions](id-landrival.csv)

Across the same 102 [test queries](id-landbeam-plan.md) on eight dates,
nine of 446 rival groups pass the original timing link against the
main 705 group. They occur in nine recording pairs on four dates,
five on 30 October. Reversing the link arguments gives the same
classification for every rival.

| Rival's timing link | Unique reciprocal link to another 384 group | No such reciprocal link |
|---|---:|---:|
| Matches main 705 group | 2 | 7 |
| No match to main 705 group | 60 | 377 |

The 62 reciprocal rivals occur in 42 queries. In 96 queries at least
one rival has neither flag. Omitting one date leaves 4–9 within-705
matches and 37–62 reciprocal rivals. Two rivals satisfy both tests,
so the flags cannot classify physical sources. An echo, a split
series or coincident timing could pass. A missed link need not mean
a different animal. These counts cover **all candidates**, before
ranking. They cannot attribute particular model errors to duplicates.

## Replay

After [roster construction](id_landroster.py), run with the same four
[BLE inputs and credits](id-bandnull-approach.md) from
[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).

```sh
PYTHONPATH=../inputs/landers3536/lib ../inputs/env/bin/python -B experiments/id_landrival.py ../inputs/landers3536
```

The pinned helper verifies the recording and click tables. The script
checks the selected directions and reciprocal pairing against the
roster and uses only the first 30 seconds. A separate count of other
roster links at each selected minute reproduced all eight daily
totals. In the CSV, same and other denote the two timing flags,
and any columns count queries containing at least one such rival.
