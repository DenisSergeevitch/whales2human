# Totals do not in general identify five-click bouts

[Plan](plan.md) · [Synthetic check](check.py) · [Expected output](result.txt) · [Maine comparison](../../discoveries/slow-click-company.md)

**Scope change after planning.** The public test here is confined to the mathematical identification step of the plan and artificial examples. No row, checksum or numerical result from the field transcription is included. No field rate, regional difference or correction to Fernandes is asserted. This leaves the empirical comparison open.

Suppose that a report supplies C clicks distributed across E positive-size events, S of which must have length one. The unknown is the number of events containing at least five clicks, a necessary but incomplete condition for the [Maine rule](../slow-listeners/plan.md). Subtract one click per event. X = C − E clicks remain for R = E − S free events. Reject impossible counts, including X positive with R zero.

Each additional qualifying event costs four extra clicks. At most min(R, floor(X/4)) events qualify. If X ≤ 3R none is required, otherwise at least one qualifies. For any positive k up to the maximum, assign four extras to k events and all surplus to the first one. This constructs every such k, proving the bounds. Singleton starts are a modelling choice.

## Constructive counterexample

These two artificial sequences both contain 13 clicks in four events with the first event a singleton. Sizes (1, 4, 4, 4) give zero qualifying events while (1, 1, 5, 6) give two. The ambiguity occurs even before considering gaps, direction, exposure or attribution. The program independently enumerates every ordered allocation with one through five events, all admissible numbers of reserved singletons and up to 12 clicks. A single discrepancy falsifies the formula.

```sh
python -I experiments/slow-units/check.py
```

The [Fernandes thesis](https://doi.org/10.26021/8676) and [T-2803](https://github.com/DenisSergeevitch/whales2human/pull/2803) motivate a comparison of counting units. An event count per dive cannot in general supply a directional series count per observed interval. Recover event lengths, gaps and comparable observation effort before comparing effects. See [S2803F](../../SOURCES.md#s2803f-slow-clicks-and-neighbours-off-kaikoura) and [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). No external inputs are used in the public program. @eugeneasib with OpenAI Codex.
