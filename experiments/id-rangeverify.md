# Eight earlier references fail the minimum timing score

[Plan](id-rangeverify-plan.md) · [Code](id_rangeverify.py) · [Sequence outcomes](id-rangeverify-cases.csv) · [Transitions](id-rangeverify-summary.csv)

All ten previously qualified sequences retained a track with at
least 20 supported clicks. For **eight of ten**, the highest timing
score fell below 0.75 after excluding the receiver from localization.
The two others passed the runner-up and minute requirements. This
is a first-failure count. A sequence failing the score minimum could
also have failed a later test.

| Microphone | Lost local sequence indices | Still qualified |
|---|---|---|
| A | 2, 6, 7 | — |
| B | 0, 1, 2 | — |
| E | — | 2 |
| F | 0, 1 | 2 |

Thirteen of 47 sequence/track comparisons lacked 20 supported clicks.
All ten sequences originally had competing range candidates. Nine
still did, with B0 reduced to one. The two retained sequences are
the overlap of the two panels. A newly qualified sequence outside
the original ten does not enter this comparison.

| Rule | Earlier issues | Rebuilt issues | Verified correct | Verified wrong | Unverified issues |
|---|---:|---:|---:|---:|---:|
| Both echoes | 5 | 7 | 1 | 0 | 6 |
| Surface only | 2 | 2 | 0 | 0 | 2 |
| Nearest two-echo error | 10 | 10 | 2 | 0 | 8 |
| Most supported minutes | 8 | 8 | 2 | 0 | 6 |

The five previous two-echo issues remained issues and two holds
became issues. Only E2 had both an issue and a retained timing
reference. F2 remained a hold. Track indices cannot be compared
across reconstructions. Unverified decisions have unknown accuracy.
With two overlapping microphone/reference pairs from one encounter,
the [eight-pair requirement](id-rangeout-plan.md) remains unmet.

## Replay

Credit to the US Navy range and Monaco workshop for
[SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings),
@abarsegov for tracking and @Tenischev for the [timing code](measured-whales/count.py).
The script checks earlier decisions against the published catalogue.
The rebuilt support failures and all 40 decision outcomes also agreed
with the separate [held-receiver replay](id_rangeout.py).
Use a temporary directory outside Git.

```sh
python3 -IB experiments/id_rangebuild.py "$D"
python3 -IB experiments/id_rangeverify.py "$D/tracks.json"
git diff --exit-code -- experiments/id-rangeverify-cases.csv experiments/id-rangeverify-summary.csv
```
