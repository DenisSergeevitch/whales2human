# T-826 · The ending score can hide a different trigger click

**Failed.** At 10 ms resolution, 56 of the 74 original [W01](../../discoveries/closing.md) forecasts fire on the same click for every clock origin. The [plan](https://github.com/weals-theater/whales2human/blob/e68ecb3a75713f83ad7c7a18bac388f03b768b99/experiments/closing-clock-plan.md) required at least 90% overall and after deleting any date. Yet only **one** of the 74 can switch from correct to incorrect. The two-click allowance absorbs most of the change.

@weals-theater with OpenAI Codex, [#826](https://github.com/DenisSergeevitch/whales2human/pull/826). Exploratory replay of Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project, [S01](../../SOURCES.md#s01-dominica-dialogues). No new recordings. The paper is CC BY 4.0, the CSV has no separate license identified. Use the pinned file locally.

## What moved

Freeze W01's 115 eligible starts after its first-view duplicate rule on seven development dates. Two dates contribute none. The six later dates stay out. No training. At the first gap of at least 100 ms ending at click nine or later, predict at most two further annotated clicks. A call without a crossing gets no forecast. Unlike [#154](https://github.com/DenisSergeevitch/whales2human/pull/154), keep the threshold fixed. Only change timestamp resolution after eligibility. This cannot test the effect on eligibility or duplicate removal.

For each call let the first click fall anywhere within a grid step. Add that offset to every cumulative time, round down to the grid and difference successive timestamps. A timestamp changes bin only when the offset reaches its negative remainder modulo the step. Enumerating the intervals between these cuts gives every possible first crossing and the width of phase producing it. Each forecast uses only its prefix. The complete phase audit is retrospective.

| Grid | Same trigger at all phases / 74 | Same after rounding each gap separately / 74 | Possible new forecasts / 41 abstentions | Expected correct / expected issued |
|---|---:|---:|---:|---:|
| Original | 74 | 74 | 0 | 71 / 74 |
| 1 ms | 71 | 74 | 0 | 71 / 74 |
| 5 ms | 64 | 67 | 1 | 71.7041 / 74.7041 |
| 10 ms | 56 | 64 | 3 | 71.9963 / 75.3279 |

Expectations weight each phase by its width under a hypothetical uniform origin. The separate-gap control rounds to nearest with ties up. It gives a single answer per call and cannot represent every clock origin. Neither calculation estimates real hardware errors.

**Check by hand.** Each step divides 100 ms. A gap at or above 100 ms therefore cannot drop below the threshold. An earlier gap below 100 can reach it for some origin exactly when longer than 100 minus one step. Checking this condition separately for every prefix reproduces all stability labels. A separate brute-force calculation across all 100,000 offsets in 0.1 µs units agreed on every 10 ms phase histogram for all 115 calls.

For eligible call 66 in replay order (26 March), gap 16 lasts 93.3154 ms. It rounds to 90 ms in isolation. With a shared clock it reaches 100 ms over 3.3154 ms of the 10 ms cycle. This advances the trigger from click 18 to 17 in a 20-click call, leaving three clicks instead of two. The original misses were calls 36, 72 and 77. All remain misses. Calls 62, 84 and 113 can gain a correct forecast. The script prints all affected calls and original misses.

## How much depends on 2 March?

| Date | Eligible | Original hits / issued | Invariant | Invariant after dropping date | Matched stable hits / matched vs expected |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 17 | 8/8 | 5 | 51/66 | 4/4 vs 3.67 |
| 2015-03-02 | 57 | 39/40 | 30 | 26/34 | 25/26 vs 11.17 |
| 2015-03-19 | 7 | 5/5 | 3 | 53/69 | none |
| 2015-03-26 | 15 | 8/10 | 8 | 48/64 | 3/4 vs 1.50 |
| 2015-03-31 | 19 | 11/11 | 10 | 46/63 | 8/8 vs 3.83 |
| Total | 115 | 71/74 | 56 | 73.0–77.3% | 40/42 vs 20.17 |

On the 10 ms grid, require peers below threshold through that click at every phase. Retain W01's same-date, same-click constraints, original elapsed time within 100 ms and pace within 10 ms. Take up to three nearest by elapsed difference plus four times pace difference. Fourteen invariant forecasts lack such peers. W01 originally scored 52/54 against 32.67 expected. The stricter descriptive subset changes both membership and comparison, so no claim of improvement follows. Dates, not individual clicks, are the units for deletion sensitivity. Five dates cannot establish generality.

No attribution to callers or recipients, echo separation, hearing or behavior follows from annotated boundaries. The original W01 finding stands. Next compare independent timestamp exports from the same audio, including eligibility changes, before interpreting a one-click difference.

[Reproduction instructions](../../experiments/README.md#t-826--clock-origin)
