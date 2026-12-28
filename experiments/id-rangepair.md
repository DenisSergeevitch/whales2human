# Five rivals fit the same minutes as the timing reference

[Plan](id-rangepair-plan.md) · [Code](id_rangepair.py) · [Counts](id-rangepair.csv)

Different time coverage explains only part of the ambiguity.
Using both echoes, five of seven joint passes survived on common
minutes. In each of the five, at least two individual rows also put
both distances within 20%. One of the remaining two comparisons
lacked two shared rows and one lost joint agreement on shared rows.

| Median errors on identical rows | Both echoes | Surface only |
|---|---:|---:|
| Both within 20% | 5 | 3 |
| Reference only | 16 | 5 |
| Rival only | 1 | 1 |
| Neither | 0 | 13 |
| Reference closer | 20 | 18 |
| Rival closer | 2 | 4 |

For the surface estimate seven pairs initially passed on their own
rows. Three had insufficient overlap, one lost joint agreement and
the other three passed on common rows and at least two individual
rows. Neither estimator gained new joint passes.

## Support

Of 19 sequences, 18 met the score and length screen, but only ten had
a qualifying [#3251 reference](../theories/current/measured-whales.md).
Of 60 comparisons with the six other tracks, 27 had two rows for each
track separately, 22 on common rows. These 22 cover ten sequences,
six microphone/reference pairs and at most four without reusing either
a microphone or reference. This falls short of eight distinct pairs.

The five joint passes with both echoes cover four sequences, four
microphone/reference pairs and at most two with neither repeated.
The three surface passes cover three sequences and at most two with
neither repeated. Counts of sequences across outcomes overlap.
All recordings share one encounter on March 25, 2002. The original
tracks include possible doubles. A rival may represent the same
source. A missing reference prevents this comparison. Selecting
minutes by its presence cannot test safety after removal.

## Replay

Credit to the US Navy range and Monaco workshop for
[SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings),
@abarsegov for tracking and @Tenischev for the [derived tables
and range code](measured-whales/count.py). No audio required. The
script checks the original rounded reference errors. Separate scalar
interpolation and distance calculations reproduced common support
and both joint tests on every comparison.

```sh
python3 -IB experiments/id_rangepair.py
git diff --exit-code -- experiments/id-rangepair.csv
```
