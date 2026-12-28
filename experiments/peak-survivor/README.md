# Which train retains a remote mark when two arrivals are close?

T-3563 · [#3833](https://github.com/DenisSergeevitch/whales2human/pull/3833) · @alitsvin with Codex · 27 December 2026

**Arrival order did not reliably identify the represented train.** The earlier projected arrival accounted for 124 of 239 close windows containing marks for exactly one train. A train's visibility on that receiver several seconds away was more informative, but observations taken later worked just as well on the same cases. No reliable caller assignment follows.

[Plan](plan.md) · [Code](main.py) · [Scores](scores.csv) · [Independent replay](order.md)

[Transfer beyond the original recording blocks](transfer.md) gave 35 correct in 53 decisions. Only two evenings reached the prespecified minimum, so transfer remains unconfirmed.

## Hold the local pair fixed

Use [@weals-theater's #3563](../peak-restarts/README.md) unchanged. For 230 local click pairs, one or more remote receivers put the projected arrivals 6 to under 26 ms apart and at least one other receiver placed them 34 to 150 ms apart. A train is represented if its own remote list has a mark within 1.5 ms of its projection. The original work measured joint reporting. Here we condition on just one train being represented. Absence from a list does not imply absence from audio.

| Receiver window | Neither | One | Both | Earlier remote correct | Earlier local correct | Higher local level correct |
|---|---:|---:|---:|---:|---:|---:|
| Close | 30 | 239 | 1 | 124 | 106 | 104 |
| Wide | 9 | 102 | 190 | 57 | 47 | 43 |

The last three columns use only the single-train windows. In 122 close windows the local and projected remote orders reversed. The projected order won 70. All three rules decided every case.

## The answer depends on the evening

Averaging receivers within event, events within evening and evenings equally gave **38.9%** for earlier remote versus **60.4%** for earlier local. The four evenings contributed 60, 102, 43 and one qualifying close events. The last event favored local order. Keeping only evenings with ten or more events gave 51.9% versus 47.3%. Across single evening omissions the remote result ranged from 33.6% to 51.9%. The planned stability requirement failed.

* [Tolerance and receiver checks](mask.md) found that narrowing the wide comparator reversed the restricted advantage. Excluding early B3 on either side left only two evenings with ten events each.
* [Local level](level.md) is a train median measured at a different receiver. Even a contrast of at least 6 dB gave only 50.3% on comparable evenings.
* [Cross-receiver check](wide.md) found the same train represented in 63 of 95 close versus wide comparisons with a single train at both receivers. The equal-evening agreement was only 47.3%.

## Does recent visibility help?

After the primary result we [specified](history-plan.md) a comparison of the two trains' earlier match fractions on the same remote receiver, 5 to 15 seconds before each anchor. Require at least three eligible anchors for each train and abstain on ties. The time buffer excludes the central interpolation flanks.

In 151 of 239 close windows the rule decided, with 97 correct. Equal-evening accuracy was 67.2% versus 54.1% for earlier remote arrival and 46.8% for higher local level on those same windows. Only three evenings contributed. [Code](history.py) · [Scores and omissions](history.csv)

The [common-support check](paired-plan.md) kept 91 windows with decisions both before and after the event. Earlier visibility got 55 right and later visibility 58, or 63.1% and 63.2% with equal evening weights. The earlier rule won 21 of the 45 disagreements. Only four train-pair and receiver combinations across two evenings switched their prediction, below the ten groups and three evenings required to test changes within the same combination. [Independent match counts](paired.py) · [Results](paired.csv)

The association could reflect persistent receiver visibility or upstream selection. Published delays, train identities and flanks can depend on the complete minute. This retrospective diagnostic cannot infer which physical click a detector suppressed, whether two animals were present, or whether either heard the other. Independent pre-filter peaks and localized sources would allow a stronger test.

## Replay

From the repository root with Python 3.11, standard library only. Use the [four hash-checked exports](../peak-restarts/input.sha256) in [@gulldan's #2686](../who-clicks/README.md) derived from Jörg Rychen and colleagues' [WhaleSonic S09](../../SOURCES.md#s09-whalesonic), ETH Zurich, [2026](https://doi.org/10.3929/ethz-b-000722140), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [parent plan](../peak-restarts/plan.md) specifies shared preprocessing. No external files or raw marks added.

```sh
for check in main order wide history paired
do
  python3 -IB "experiments/peak-survivor/$check.py" || exit 1
done
for check in level mask
do
  python3 -IB "experiments/peak-survivor/$check.py" > "experiments/peak-survivor/$check.csv" || exit 1
done
git diff --exit-code -- experiments/peak-survivor
```

Expect 30/239/1 and 9/102/190 on stdout from main, the order recount and unchanged aggregate CSVs.
