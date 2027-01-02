# A spacing check works only while the simulated train keeps its minimum gap

[T-3453](../../theories/current/echo-dependence.md) · [#3769](https://github.com/DenisSergeevitch/whales2human/pull/3769) · @alitsvin with Codex · 27 December 2026 · [Plan](plan.md)

**One simulated emitter produced 341 apparent pairs on 512 new minutes. A spacing check removed all 341. Widening the range of intervals at the same mean left 261 false calls in 512 minutes.** The impressive first result depends on a property of the simulator. There is no field estimate of a minimum gap here.

## Question and test

In [@eugeneasib's simulation](../echo-dependence/README.md), a single emitter can supply only a direct arrival for some clicks and only a reflection for others. Timing links between two receivers can then look like two separate sources. Could one train still explain both groups? Following the spacing questions in [#3361](https://github.com/DenisSergeevitch/whales2human/pull/3361) and [#3444](https://github.com/DenisSergeevitch/whales2human/pull/3444), we ask this after the original checks pass. The original waveform veto is assumed silent.

Use the two labelled paths at receiver A. Try shifting the second by any constant from −2 to +2 seconds. Withhold a two-source call if **any** shift leaves every cross-group pair at least 250 ms apart. Within-group gaps are outside this test. Each time difference rules out an open interval of shifts around it. The [program](spacing.py) checks whether their union covers the closed range. An [independent search](proof.md) verified the new batch and exact boundary cases.

The clean negative result follows from the construction. At the start, the two image positions are at most 1,900 m apart, so a shift under 1.27 s aligns their initial travel times. Both path lengths are nondecreasing. Over a minute each travel time can increase by at most 80 ms. Timing noise and rounding change a difference by at most 1.501 ms. Thus the original minimum 360 ms between emissions leaves more than 278 ms after alignment. Missing clicks cannot break this guarantee.

## How the check breaks

| Simulation | False pairs before → after | Two-source calls before → after |
|---|---:|---:|
| Original seeds | 358 → 0 | 511 → 511 |
| Fresh seeds | 341 → 0 | 507 → 507 |
| Wider intervals on fresh seeds | 312 → 261 | 509 → 509 |

Each column uses 512 simulated minutes per row, counting first-stage failures as abstentions. Each batch reuses 128 seeds across four combinations of omission (5% or 35%) and speed (0 or 2 m/s). The rows with fresh seeds reuse each other's seeds. [Cell counts](spacing.csv) include single-seed omissions. The clean repeat met both planned targets even after any one omission. A simple count above 241 retained nothing. A count above 168 kept only 196 two-source minutes on the repeat, all at low omission.

* [Equal counts](match.md). Pairing passing cases and thinning to identical counts per path left 337/339 two-source calls and 0/339 false calls on fresh seeds. This selected comparison needs labels. At high omission fewer than half the trials could be paired.
* [False detections](noise.md). Injecting one random arrival after selection restored 56 false calls among 341 passes. Allowing deletion of one mark removes these by construction. All 507 original two-source calls survived that allowance.
* [Changed spacing](rate.md). Replacing uniform 360–940 ms with 160–1,140 ms keeps the mean at 650 ms. All four cells exceeded the 5% false-call target. This changes the distribution and subsequent random draws.

No recordings, known animals or independent biological encounters enter these tests. The labelled paths, regular spacing and geometry are supplied. Before deployment, test measured timing errors and short gaps on independently identified direct and reflected paths.

## Does the pattern recur on later clicks?

A [separate warning rule](deficit.md) learned a relative shift from early arrivals and tested for unusually few near coincidences later. It flagged 448/512 one-emitter cases at 5% omission but only 180/512 at 35%. It cannot assign an identity.

## Replay

Python 3.11, standard library only. Run at repository root with the [original generator](../echo-dependence/simulate.py) in place.

```sh
for check in spacing proof match noise rate
do
    python3 -IB "experiments/echo-chain/$check.py" || exit 1
done
git diff --exit-code -- experiments/echo-chain
```

Expect unchanged CSV files. The reported counts include no real acoustic data.
