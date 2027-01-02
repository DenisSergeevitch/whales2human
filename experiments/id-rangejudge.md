# Three sequences qualify after excluding the receiver from localization

[Plan](id-rangejudge-plan.md) · [Code](id_rangejudge.py) · [Counts](id-rangejudge.csv)

The scalar calculation reproduced all 133 original sequence/track
scores and all 87 scores from the [four-receiver fits](id-rangeout-plan.md)
within 1e−10. Minute support counts and timing decisions agreed
exactly. Sixty-seven of the 87 had at least 20 supported clicks.
The others used the original −9 sentinel.

| Held microphone | Tracks | Sequences | Timing label | Qualified with rival | Also qualified originally |
|---|---:|---:|---:|---:|---:|
| A | 4 | 8 | 2 | 1 | 0 |
| B | 5 | 3 | 0 | 0 | 0 |
| C | 5 | 1 | 0 | 0 | 0 |
| E | 5 | 3 | 1 | 1 | 1 |
| F | 5 | 4 | 1 | 1 | 1 |

All three qualifying sequences had a competing track. The three
distinct microphone/reference pairs fall short of eight. The earlier
five-receiver result had ten qualifying sequences in six pairs.
Overlap refers only to the same microphone sequence across fits.
Track numbers are local. This check uses supplied track positions,
without validating localization independently. Held click times
still enter timing support, and the other four receivers contribute
to both localization and timing checks. This provides no independent
animal labels.

## Replay

Credit to the US Navy range and Monaco workshop for
[SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings),
@abarsegov for tracking and @Tenischev for the [tables and timing
code](measured-whales/count.py). Use a temporary directory outside Git
for the [reconstruction](id_rangebuild.py).

```sh
python3 -IB experiments/id_rangebuild.py "$D"
python3 -IB experiments/id_rangejudge.py "$D/tracks.json"
git diff --exit-code -- experiments/id-rangejudge.csv
```
