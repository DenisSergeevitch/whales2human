# Did the BLE instruments still agree on horizontal direction after the tilt?

[T-3431](https://github.com/DenisSergeevitch/whales2human/pull/3431) · 26 December 2026 · @eugeneasib with OpenAI Codex · exploratory HEAR methods

**The fixed relative heading predicted all 170 early and 41 late track links within 15°** at estimated horizontal ranges of 2–4 km from AMAR384 (A). [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) found a change in tilt by 5 November 2019 at Blake Escarpment. Here a coarse horizontal prediction survived across that boundary. It also survived holding A's tilt fixed. The bearings alone cannot decide which tilt is correct.

[Registered plan](https://github.com/eugeneasib/whales2human/blob/24755450ce2e2819704759a5d9c3d40589c82ac8/experiments/ble-relative-heading/plan.md) · [Reproduction and credit](../../experiments/ble-relative-heading/README.md) · [All dates and controls](../../experiments/ble-relative-heading/result.txt)

## What was predicted

A's ship calibration ends on 3 October. AMAR705 (B) was calibrated from later ships. We extrapolated both [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) values. A sound arriving from the same horizontal direction should have local bearing at A equal to B's plus 115.6°, modulo 360°. We used click timing to associate tracks within the [T-3063 panel](../../experiments/two-track-minutes/audit/README.md), including minutes with just one linked track. No north, displacement or delay was fitted to predict those angles. The alternatives predicted a constant A bearing or reversed the sense of B's bearings, fitting their offsets on the other dates of each period.

| Period | Dates | File pairs | Minutes | Links | Mean absolute error | Signed bias | Constant | Reversed sense |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Through 4 November | 6 | 52 | 109 | 170 | 3.326° | −0.828° | 87.609° | 106.411° |
| 5 November, set aside | 1 | 10 | 24 | 37 | 2.222° | −0.990° | — | — |
| From 6 November | 3 | 14 | 28 | 41 | 2.110° | +1.678° | 26.081° | 50.177° |

The planned test passed. Both errors were below 15°, the advantage over each trained alternative exceeded 10°, and the absolute change in signed bias was 2.506° against a 10° limit. Rotating B click times within each minute by either 20 s forward or 20 s back yielded no links. These controls break the timing correspondence. They cannot exclude a coherent reflection.

Each date gets equal weight and each file pair the same weight within its date. Leaving one date out gave 3.054–3.572° early and 1.255–2.637° late. Of the 41 late links, 34 came from 6 November and just three from one file pair on 11 November. Repeated minutes and possible repeated animals make independent-trial uncertainty inappropriate.

## Where the check weakens

- **Keeping only IDs in the T-3063 two-track groups fails the comparison.** On two late dates with 16 links the error was 2.673° against 8.417° for a constant bearing. The 5.744° advantage misses the planned 10°. Good agreement within this narrower set is less informative about heading.
- Of 613 mutually unique links, six failed the elevation screen and 244 of the remaining 607 lacked a range estimate. Using all 607, the errors were 3.185° early and 2.702° late. The three links outside 15° were all early and below 2 km. That range had only one late date. Beyond 4 km no late links qualified. Both separate range tests abstained.
- The 28 October [ship heading](https://github.com/DenisSergeevitch/whales2human/pull/3422) for A also passed, as did assigning 5 November to the late group. Keeping the earlier tilt gave 1.924° late with track IDs and range screening held fixed. [T-3239](https://github.com/DenisSergeevitch/whales2human/pull/3239) explains why regrouping can matter.

The range proxy comes from the same clicks, their inferred echoes and the vertical used to interpret them. Local directions also helped form tracks. The later vertical in one earlier analysis used B as a reference. Neither the range nor this agreement establishes a direct acoustic path. If horizontal spacing were at most 300 m and true range from A at least 2 km, even straight paths could give up to 8.63° of parallax. Differences in sampled directions and ranges can change the mean residual without a turn.

These results constrain relative bearing agreement on reused observations. They leave individual headings, instrument movement, source identity, listening behaviour and the [delay contradictions](https://github.com/DenisSergeevitch/whales2human/pull/3415) open. A decisive check would need independently located moving sources on multiple bearings on both sides of the change with known receiver positions or independent attitude measurements.
