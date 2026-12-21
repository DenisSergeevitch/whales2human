# W04 · By click four, the chance of a longer call changes

Suppose a whale leaves **440 ms** and **400 ms** between its first three clicks. Its average beat is 420 ms. If the next gap takes 105 ms, it has accelerated more sharply than if it takes 150 ms. In Caribbean recordings, the sharper change went with a much higher chance of reaching seven clicks.

## The prediction

Require each of the first two gaps to last at least 220 ms. Require the third to last at least 15 ms and less than 160 ms. Divide gap three by the average of gaps one and two. Call a ratio below one third *sharp* and the rest *mild*. Score whether the annotation reaches seven clicks.

| Sample | Reached seven after sharp | After mild | Matched sharp cases vs expected |
| --- | ---: | ---: | ---: |
| [Dominica development](../SOURCES.md#s01-dominica-dialogues) | 30 / 63 | 18 / 368 | 30 / 63 vs 7.67 |
| [May 2018](../SOURCES.md#s04-may-recordings) | 7 / 11 | 3 / 47 | 4 / 8 vs 1.67 |
| [July birth encounter](../SOURCES.md#s05-birth-encounter) | 10 / 22 | 7 / 607 | 10 / 21 vs 1.67 |
| [Older Dominica, 2005–2012](../SOURCES.md#s01-dominica-dialogues) | 4 / 11 | 6 / 271 | 4 / 7 vs 1 |
| **Caribbean total** | **51 / 107** | **34 / 1,293** | **48 / 99 vs 12** |
| [Main Pacific](../SOURCES.md#s02-pacific-codas) | 9 / 24 | 9 / 87 | 5 / 19 vs 4 |
| [Separate Galápagos sample](../SOURCES.md#s03-galapagos-codas) | 0 / 2 | 0 / 5 | No matches |

For each sharp case, find up to three mild calls from the same date and collection. For each of the first two gaps, the larger value divided by the smaller must be at most 1.15. Rank by summed squared log differences of those two gaps. Sum the peers' fractions reaching seven to get the expected count. Round only after summing.

## How the conclusion could change

The Caribbean result uses many calls from one birth encounter. It is an exploratory comparison after inspecting the collections. The small Pacific advantage after matching is a reason to test local recording and repertoire differences. Most sharp Caribbean examples still stop before seven.

The development sample excludes disputed duplicate assignments. Row 110 uses a nine-click reconstruction from [WhAM clip 1301](../SOURCES.md#s07-wham-clips). We left out the May file that inspired this comparison, `sw143a_Coda_8`. Later checks suggested at least one apparent seven could combine two shorter calls. We retain the original score and flag the ambiguity.

## Overlap and boundary qualification

[PR #494](https://github.com/DenisSergeevitch/whales2human/pull/494) applies the frozen rule to the same seven development encounters in S01 and S19A. Using every basic-valid row as a potential overlap partner, including duplicate views outside the W04 gates, the primary disjoint reading leaves **12/20 matched sharp cases versus 2.8333 expected** on three dates; the frozen verdict is **inconclusive** (`p=0.125`). A retained-partner sensitivity preserves the earlier **12/21** four-date result. The disjoint O/E is 4.24, but 600 ms any-voice rejoining reduces it to about 1.6–1.7 and changes many mild outcomes. This is an exploratory qualification of the annotation sensitivity, not independent biological replication. See the [results and replay](../experiments/w04-overlap-results.md).

[Counts by date and how to add them](../experiments/README.md#fourth-click) · [Test the ending against independent annotations](../theories/current/endings.md)
