# Directional balance accounts for over half the Gulf net change even where direction is undefined

T-5963 · [#5963](https://github.com/DenisSergeevitch/whales2human/pull/5963) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/093a2ad66e972956028a75f65c3c4e860cde54b1/experiments/echo-direction-share/plan.md) · [Analysis](../../experiments/echo-direction-share/analysis.py) · [Output](../../experiments/echo-direction-share/result.txt) · Related [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386), [#5218](https://github.com/DenisSergeevitch/whales2human/pull/5218), [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746)

The [Gulf comparison](../../discoveries/down-after-a-call.md) counts the excess of sinking over rising fits relative to all fits plus three. The same net can increase because more fits have a direction or because a greater proportion of those point down. A symmetric split puts **most of this difference in direction** in each panel.

For sinking S, rising R and level L, define activity a = (S + R)/(S + R + L + 3) and directional balance q = (S − R)/(S + R). Net is their product. For each matched comparison, multiply the change in q by mean a, and the change in a by mean q. Those two contributions add to the difference in net. This averages the two possible orders of changing factors.

| Published panel | Calls / controls | Net difference | Direction at zero fill | Activity at zero fill | Direction range |
| --- | ---: | ---: | ---: | ---: | ---: |
| New | 73 / 1,898 | 0.11542 | 0.10462 | 0.01080 | 0.07357 to 0.13567 |
| Known | 87 / 2,262 | 0.12672 | 0.10219 | 0.02453 | 0.07253 to 0.13185 |

The windows cover minutes 6–18 after selected calls and control times, with equal control weights within encounter and equal encounter weights. In the first panel 25 call and 538 control windows have no signed piece. In the earlier panel the counts are 25 and 563. Direction then has no observed value. For the lower bound assign −1 at every such call and +1 at every such control. Reversing them gives the upper bound. A contribution may exceed the total when the other factor offsets it.

The smallest margin above half was 0.00159 on removing dep04_s3 in the older panel. Some individual encounters go the other way, including number 21 in the new panel at −0.37154 with zero fill. Date omissions cover both sides of midnight. Shared recordings and overlapping control windows can correlate these quantities, and a change of distance or path assignment can alter apparent direction.

## Replay and scope

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI via NOAA NCEI) via @Tenischev’s #4386 moments and encounters. Decompose the net score change and bound missing directional shares. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/echo-direction-share/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/echo-direction-share/analysis.py
```

Compare with [the complete output](../../experiments/echo-direction-share/result.txt). Net reconstructed from counts. Both lower bounds stayed above half the net after each deployment or recording-date omission. This decomposes fitted echo slopes under one symmetric allocation of the interaction. It cannot assign an echo to the caller or a recipient.

**Next test.** Check the directional term on independently localized paths with matching depth and coverage measurements.
