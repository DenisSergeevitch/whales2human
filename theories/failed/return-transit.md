# Adding the final ascent worsens forecasts of the next deep departure on nine tags pooled

T-5983 · [#5983](https://github.com/DenisSergeevitch/whales2human/pull/5983) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/71133a3b39f3537e5797eebb2be2b129929524ef/experiments/return-transit/plan.md) · [Analysis](../../experiments/return-transit/analysis.py) · [Output](../../experiments/return-transit/result.txt) · Related [#2907](https://github.com/DenisSergeevitch/whales2human/pull/2907), [#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405), [#3096](https://github.com/DenisSergeevitch/whales2human/pull/3096)

At the end of a deep dive, adding the time taken for the last part of the ascent did not improve a ten-minute forecast of the next deep departure. **Depth and total duration alone did better in this neighbour rule.**

[The recovery clock](../current/rest-clock.md) uses time since the previous dive and its depth. Here the forecast is issued once on return. Each tag supplies its own last 20 finished examples. Match the previous dive by depth and duration. The transit version also compares time from the last reading at or deeper than 80% of maximum depth to return. The extra-duration version instead doubles the duration weight. A fourth rule takes the latest five examples. Each forecast is the number of ten-minute departures among five neighbours plus one, divided by seven.

| Comparator | Mean Brier loss, equal tags |
| --- | ---: |
| Depth and duration | 0.18997 |
| Add final transit | 0.19957 |
| Double duration weight | 0.18986 |
| Five latest | 0.20334 |

Of 2,106 listed dives, ten have no next entry on that tag and 189 more lack enough earlier examples. The remaining 1,907 include 1,259 departures within 600 seconds. Tag 4405922 never qualifies. Only two decisions represent 4400829, which has the same weight as the 628 on 4810843. Omitting any one tag leaves the transit rule behind depth and duration by 0.00187 to 0.01180. Omitting a UTC return date changes evaluation only.

The result varies within tags. On 4810843 transit improves from 0.21763 to 0.20961. On 4405963, with known record breaks, it worsens from 0.19784 to 0.20435. This comparison reuses the parent’s deep-dive definition, with a threshold of 200 m. Future deployment requires reliable detection of completed excursions. No recipient or caller is identified.

## Replay and scope

[S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) (Irvine, Mate, Palacios and Follett, Movebank 2019, CC0) via @NikitaZhidkov’s #2405 dives.csv. Predict the next listed deep departure with earlier cycles from the same tag. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/return-transit/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/return-transit/analysis.py
```

Compare with [the complete output](../../experiments/return-transit/result.txt). Separate integer and fractional distance rankings matched. The loss persisted under all nine tag omissions and all 55 date omissions. These are intervals between listed deep dives. The tags carry no sound and intermediate shallow dives remain possible.

**Next test.** Freeze the stronger depth and duration comparator before testing a sound cue on new tags with complete pressure and independent timing.
