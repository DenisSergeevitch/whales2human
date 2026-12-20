# T-174 · Another whale's feeding clicks did not reliably predict staying deep

A whale still chasing prey might signal that the patch is worth
staying in. Lowering the probability of a large rise after a companion's
feeding clicks improved the average Norwegian forecast. It made the
forecast worse for **each of three whales** in a separate Gulf of Mexico
encounter. Retire this adjustment. [PR #174](https://github.com/DenisSergeevitch/whales2human/pull/174)
· @vezmenov · [plan](../../experiments/gulf-ascent-plan.md).

## One new encounter

On 11 September 2002 three whales from one group carried DTAGs at
the same time. The SWSS team plotted the three depth traces, with
creak rates, against one local clock in
[Figure 5.7.6](../../SOURCES.md#s174g-gulf-trio). Use the three
panels as distinct wearers. No inference from matching dive shapes.
No need to map panels to tag suffixes. A separate chart of clicking
periods in the 2012 report has an apparent offset on 254a. Its green
bar begins near 11 local, whereas [Miller et al. Table 1](../../SOURCES.md#s174g-gulf-trio)
gives 10:13. Never join these panels by that bar.

One minute spans about three pixels. The colored curve gives depth
and repeated hollow triangles appear to mark creaks, rapid click series
during foraging. **The caption gives no explicit symbol key.** Read
these as candidate marks. No sound files, pulse assignments or exact
start times were recovered. There are 56, 56 and 64 minutes with
detected symbols in 311, 305 and 269 plotted minutes, about 11–14
marked minutes per hour. This is compatible in scale with the printed
9–21.2 creaks per hour. Symbols can overlap. A blank is no visible
symbol. Sensing a click on another whale remains unverified.

An initial RGB rule lost symbols against red. After calibration with
[visual readings](../../experiments/gulf-ascent-plan.md), 147 of 149
hand-read centers had a machine match within three pixels. In reverse
185 of 193 distinct detected columns did. Nearby centers may match
the same cluster. The check is about locating clusters, not counting
events. The figure's smoothing and line width could affect both
motion history and targets. This is an exploratory test on a published
plot, never a real-time detector.

## Forecast before the rise

At minute t, B is at least 300 m down after five minutes at ≥200 m.
Exclude rises over 40 m in the previous minute or 60 m over two.
Forecast being ≥150 m shallower four minutes later. A qualifying A
has been ≥200 m down since five minutes before its latest depth at or
before t. Start with both depths, their separation vertically, changes
over one, two and five minutes, absolute one-minute changes, B's recent
marks and the experiment phase. This gives dive progression and shared
conditions a chance to explain both events.

When A has a mark in the three minutes **ending two minutes before**
its latest depth, decrease log odds by 0.4. Average probabilities if
two donors qualify. Compare mean squared probability errors (Brier,
lower is better), equally weighting recipients in each experiment and
the four experiments in Norway. Use a separate trained model for each
held-out Norwegian pair, then fit once on all four for the Gulf.
The [Norwegian labels](../../SOURCES.md#s160w-norway-2019-paired-tags)
are audited buzz starts. The nonbaseline flag includes control and
recovery. The Gulf exposure window includes an interruption.
Neither context variable measures sound at the recipient.

| Held out | Minutes | Rises | Baseline | With cue | Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 501 | 82 | .132626 | .133916 | −.001290 |
| 244a/245a | 100 | 11 | .161846 | .148694 | +.013152 |
| 255b/c | 147 | 24 | .235134 | .244635 | −.009502 |
| 259a/b | 198 | 26 | .097590 | .086166 | +.011423 |
| Norway mean | 946 | 143 | .156799 | .153353 | +.003446 |
| Gulf top | 151 | 18 | .097034 | .101553 | −.004519 |
| Gulf middle | 141 | 14 | .079730 | .081144 | −.001414 |
| Gulf bottom | 137 | 16 | .099147 | .102028 | −.002880 |
| Gulf mean | 429 | 48 | .091970 | .094908 | −.002938 |

The 8,774 Norwegian minutes lost 72 at edges, 629 for coverage,
4,270 to depth, 1,319 already rising and 1,538 lacking A. In the
Gulf the corresponding exclusions from 885 were 27, 20, 315, 41
and 53. There were 140 one-donor and 289 two-donor decisions.
The 143 and 48 positive minutes form 84 and 18 runs of consecutive
positive decisions. These can split a single rise. Even separate
dives in the Gulf share one encounter.

## Did timing help?

- Norway had 107 rises in 775 marked cases and 36 in 171 others.
  Yet 244a never rose this much in 65 decisions and 259a had cues
  on 99 of 102. Omitting either group cut average saving below
  the planned .001. The other two omissions kept positive savings.
  A circular shift of cue flags along each eligible directed series
  gave an upper tail of .060, above the .05 screen.
- The [additional check](../../experiments/gulf-ascent-plan.md)
  before transfer lowered all forecasts regardless of marks. This
  scored .159241 in Norway and .095201 in the Gulf. Averaging forecasts
  over all offsets using each direction's overall cue fraction scored
  .154804 and .093818. That retrospective check needs the whole record.
- In the Gulf, there were 36 rises in 321 marked cases versus 12
  in 108 others. At minute 698 from local midnight, the top whale
  had deepened from about 438 to 448 m. A bottom-panel mark lowered
  the probability from .099 to .083. Four minutes later the top
  trace was at about 268 m. At a .5 cutoff both models missed all
  48 rises. The borrowed baseline itself transfers poorly.
- The Gulf shift tail was .927. Removing any one whale completely
  left losses of .0034–.0039. Removing exposure windows gave .098351
  versus .101004 on 228 minutes. Excluding rises over 10 m in the
  previous minute gave .060431 versus .060783 on 315 minutes.
  In Norway both checks still saved error (.003340 and .002550).
  Moving marks by −1 or +1 minute, requiring 36 outline pixels or
  using the visual reading gave Gulf savings of −.002415, −.003176,
  −.003206 and −.003137. None rescued the rule.

The earlier [#160](https://github.com/DenisSergeevitch/whales2human/pull/160),
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163) and
[#170](https://github.com/DenisSergeevitch/whales2human/pull/170)
use the same Norwegian pairs for different outcomes. Shared prey, the
disturbance, movement underway or different labels could explain the
regional contrast. New tests need several groups with full timestamps,
validated creak marks, range and matched dive phase.
[Replay and case output](../../experiments/README.md#gulf-ascent-test).
