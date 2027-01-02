# Matching half the smaller SanctSound reference class requires a 135-day tolerance

T-5950 · [#5950](https://github.com/DenisSergeevitch/whales2human/pull/5950) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/dcb3d32f835740fdeecb5ffb56ce7dbddda4aeef/experiments/season-pairs/plan.md) · [Analysis](../../experiments/season-pairs/analysis.py) · [Output](../../experiments/season-pairs/result.txt) · Related [#5402](https://github.com/DenisSergeevitch/whales2human/pull/5402), [#4329](https://github.com/DenisSergeevitch/whales2human/pull/4329), [#4676](https://github.com/DenisSergeevitch/whales2human/pull/4676)

**Only two station-day pairs fit within seven days and three within 30 days. Matching 41 of the 82 pinniped days requires at least 135 days.**

The [reference study](../../experiments/recheck-sanctsound-reference-season/README.md) found strong season effects. Calendar boundaries might have exaggerated the problem. I matched dates directly, allowing a pair to cross months and years, but never stations. Consecutive dates a day apart now cost one day even on New Year’s Day.

The 240 pinniped and 239 humpback reference clips collapse to 82 and 199 station-days respectively. Quiet references are outside the comparison. No same-day pairs exist. All pinniped days lie at CI02. Only 85 of the humpback days lie there, with 66 at MB01 and 48 at MB02. Without CI02 the test is undefined. Dropping either other station leaves the threshold at 135 days.

Dropping 2018 or 2019 leaves it at 135 days as well. Without 2020 the target becomes 16 and the minimum 162 days. Without 2021 the target is 25 and the minimum 114 days. The planned one-week failure persists. A calendar-month boundary cannot account for this lack of comparable controls.

The sorted comparison discards a day only when even the earliest remaining day opposite it is too late. Otherwise matching the earliest compatible pair cannot reduce the count, since crossing matches can be uncrossed at fixed tolerance.

## What the comparison establishes

Independent bipartite matching verified the counts at every search step. These are reference-set labels, not verified species in each clip. Matching days on the same station still allows recorder changes.

**Next test.** Sample both reference types in the same deployment weeks and ask blind readers to identify each clip before scoring the detector.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/season-pairs/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/season-pairs/analysis.py | diff -u experiments/season-pairs/result.txt -
```

Expect no differences. See the [complete results](../../experiments/season-pairs/result.txt) for the comparisons and checks.

[S4329S](../../SOURCES.md#s4329s-sanctsound-monterey) (NOAA and US Navy SanctSound, Simone Baumann-Pickering and Scripps) via @crimeacs #4329 and @SeiOkami #5402, temporal matching of reference dates.
