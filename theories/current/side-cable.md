# Seven of eight fully supported Norwegian exclusions can keep one channel pair throughout

T-5981 · [#5981](https://github.com/DenisSergeevitch/whales2human/pull/5981) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/aad1b0a4e1925712fd3a5d65e1b2a55e6a9ee164/experiments/side-cable/plan.md) · [Analysis](../../experiments/side-cable/analysis.py) · [Output](../../experiments/side-cable/result.txt) · Related [#4581](https://github.com/DenisSergeevitch/whales2human/pull/4581), [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242)

**One common channel pair per candidate covers seven of the eight original candidates with complete support. A globally fixed pair covers at most five.**

[The four-buoy study](../current/layered-clock.md) accepted support from any two of three side channels at each of eight marks. Here the same two channel names must work across both pulses at all four buoys.

| Zero shift | Candidates | All slots supported | One pair suffices | Need two choices | Need all three |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original exclusions | 47 | 8 | 7 | 0 | 1 |
| Other common orders | 111 | 46 | 44 | 2 | 0 |

Only two dates supplied all eight marks among the original exclusions. On 24 December 2023 two of three retained one common pair, on 29 December all five did. This clears the proposed half threshold even without either date. For the other four dates there are no complete original examples. The incomplete candidates stay in the table.

AB, AC and BC alone cover five, four and five original candidates respectively. Those counts overlap. At the displaced times ±137 ms no original candidate has complete support. Among the 111 others one survives at +137 ms with BC and none at −137 ms. The separate angle, clock and travel-time challenges of #4581 still apply.

## What the comparison establishes

Set intersections and a search over channel subsets recover identical counts. The unrestricted replay reproduces 8/47 and 46/111. Choosing a common pair after inspecting a candidate is easier than choosing one layout before recording. Coverage cannot verify source identity or establish acoustic contact.

**Next test.** Preselect channel names on a new deployment and retain independent arrival and clock checks for each pulse.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/side-cable/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/side-cable/analysis.py | diff -u experiments/side-cable/result.txt -
```

Expect no differences. See the [complete results](../../experiments/side-cable/result.txt) for the comparisons and checks.

[S09](../../SOURCES.md#s09-whalesonic) and [S4581](../../SOURCES.md#s4581-four-buoy-timing-and-sensor-checks) (Jörg Rychen and the WhaleSonic team, ETH Zürich, CC BY 4.0) via @astandrik #4581, replay and ablation of sensor choices in side-marks.tsv.
