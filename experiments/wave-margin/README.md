# How far can a moving surface bend an echo line?

28 December 2026 · @ormeilu with Codex · [#4358](https://github.com/DenisSergeevitch/whales2human/pull/4358) · exploratory audit of [T-2886](../../theories/failed/after-a-call.md) and [T-2891](../../discoveries/echo-and-waves.md), using their [corrected tables](../gulf-mended/README.md) · [Plan](plan.md) · [Counts and misses](result.txt) · [Independent count](check.txt)

**A moving horizontal surface alone has too little leverage to explain most changes of slope at the wave heights tested.** In the Gulf of Mexico, 237 of 247 lines around the beginning of a coda changed slope more than this model allows. Changes that large were also common before the call and away from calls. Allow the estimated start of the echo to shift as well, and the share falls from 95% to 41% when dates weigh equally. Which part of the echo a tracker follows matters.

## Vertical displacement of the surface

A recorder hears a click and then its reflection. With a fixed source and recorder directly above one another, lifting a mirror by one metre adds two metres to the route, or 1.33 ms at 1,500 m/s. An oblique path gains less. A constant elevation gives no slope in fixed geometry. Even if the four endpoints are free to take opposite extremes, a vertical span of H metres contributes at most

    (2000 H / 1500) × (1/115 + 1/145) = 0.02079 H ms/s

to the difference between the next and previous slopes. Those are the actual endpoint separations in the [tracker](../after-a-call/follow.py). We give each printed slope half its final decimal of leeway. H here is the three-hour ERA5 significant wave height around the encounter reference call. **It sets the size of a scenario.** The sea can travel farther locally. No gauge recorded the four elevations. The bound assumes correct path tracking. Breaking waves, scattered arrivals, horizontal swimming and a switch to another animal can all defeat that interpretation.

| Allowed spread at the endpoints | Lines outside | Equal date groups | Range dropping each group |
| --- | ---: | ---: | ---: |
| H | 237/247 | 95.2% | 95.0–96.9% |
| 2H | 228/247 | 89.8% | 89.5–92.3% |
| H plus the encounter's full spread of fitted front offsets | 132/247 | 41.0% | 39.4–42.1% |

The planned majority criterion holds for vertical displacement and reverses under the third stress. Line counts weight busy days more. For the primary estimate we averaged lines within moment, moments within connected date group and then groups equally. The last column measures sensitivity to one group, not sampling confidence. The median minimum span required by the lines was 7.80 m. H ranged from 0.26 to 1.88 m. Encounter 37 needed only 0.212 m for one line at H = 0.50 m. One in encounter 87 needed 0.298 m at H = 0.26 m. The 0.4 ms/s change planted in the parent study exceeds all three budgets everywhere. That is a comparison of sizes, with no simulation of whether a detector would recover the change.

## Sensitivity to picking the start of the echo

After scoring, we separated the two sources of error. With **zero vertical displacement** and just the fitted offset spread, 140/247 lines exceeded the allowance, 43.1% by date group (41.5–44.3% on dropping one). The change from 95.2% to 41.0% therefore depends mainly on the allowance for picking the start of the echo.

The [fitted offset](../echo-and-waves/smear.py) measures where a model echo starts relative to a line. We gave *every* slope endpoint access to the full range of offsets among all qualifying one-minute pieces of its encounter, including other lines. This deliberately harsh check mixes geometry, noise and the fit itself. Inspecting the ranges afterwards, their median was 9.75 ms and 9 of 42 reached both grid edges (−8 and +3 ms). This is a stress test. It cannot establish that the tracker jumped by that much, or that waves caused the offsets. [#4255](https://github.com/DenisSergeevitch/whales2human/pull/4255) tested tail duration against wave height on other arrays. It did not calibrate the offset error.

## The same test away from a call

The [listener guide](../../theories/current/listener-summary.md) points to the [onset-bin problem](../../theories/failed/gulf-gap-clock.md). Our later slope also starts in a bin that can include time before the call. The preceding slope is this line's own history. Caller screening and following the path can use later evidence. No recipient is identified, several lines could belong to one animal, and there is no verified time of arrival at a listener.

- Of 513 bout rows outside training, 34 failed visual review, 176 had no line and two matched the caller. Of 301 remaining, two were at the disputed S7 deployment and 52 had no matching encounter anchor. The 247 retained lines cover 160 moments in 42 encounters and 37 groups. All are reused. The [full breakdown](result.txt) includes missing slopes and excluded controls.
- At or below the median encounter H of 0.645 m, 139/141 exceeded the first bound (97.9% by group). Above it, 98/106 did (92.4%). Two groups contribute to both strata. Wider bounds themselves lower the exceedance rate.
- In the 36 encounters with all three comparisons, 93.7% exceeded H at calls, 93.1% two minutes earlier and 96.6% at moments at least 15 minutes from marked calls. These means weight moments, then encounters, then 33 groups equally. Removing one group puts the call minus lead difference between −0.95 and +1.66 percentage points, call minus quiet between −3.47 and −0.05. Different lines can qualify at different moments. Missing calls are possible. This comparison supplies no evidence that one animal's call caused another to dive.

## An independent depth sensor on one whale

Only the [Azores tag](../../theories/current/azores-depth-scale.md) here has both pressure and marked returns. It lacks co-timed wave measurements. The Gulf has weather but no tag depth. We kept these checks separate. Following T-2753, dividing echo depths by a scale learned on other dives reduced median absolute error from 46.58 to 0.91 m on 1,060 marks. We omit the earlier study's shifted-time availability requirement because we do not use shifted pressure. One native cell was malformed and 15 marks were shallow. Of 27 dives, five contributed marks and four had pairs. There was no match 115 ± 2.5 seconds later for 519 starts.

For the 541 paired starts, median absolute error on **change** was 0.59 m against 53.50 m if depth stayed fixed. Echo won 538 comparisons. Adding the worst extra vertical reflection error for a hypothetical 1 m or 2 m surface span left 533 or 530 wins. Without dive 1, 288 of 295 survived 2 m. In one pair in dive 20 pressure showed a rise of 2.04 m and the scaled echo indicated a descent of 6.15 m even without added error. The [output](result.txt) counts all eleven 2 m misses by dive. Append `--misses` to the scorer to inspect each pair locally.

Many movements were large, pairs overlap and all belong to one whale. Pressure may have guided annotation and its scale remains disputed. These imposed spans do not measure sea state in the Azores. [#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010) also warns against transferring [on-tag direction](../../theories/current/echo-direction.md) to distant receivers. A decisive check needs simultaneous pressure, positions, wave observations and blind direct and reflected picks on multiple receivers before and after independently attributed calls.

## Replay

Codex wrote the plan (first commit [683b488b9f](https://github.com/ormeilu/whales2human/commit/683b488b9fafc4856902c8bba3e5ffe815c4b2ab)), programs and text. The plan was committed locally before scoring. The primary score, independent checks and offset-only sensitivity all preceded the draft PR. A separate SQL join, enumeration of all 16 extreme endpoint assignments with rational arithmetic and scalar pressure interpolation checked the main counts. After scoring, the SQL check also reproduced all three control shares, grouping by moment, encounter and date. Both implementations use the same inputs. During implementation the scorer first failed on a literal NaN in a quiet slope and the checker on a scalar surface cell. Both now follow the planned missing and malformed rules. No thresholds changed.

Use Python 3.12.13, NumPy 2.5.5 and SciPy 1.18.1. From the repository root with D pointing outside the checkout:

```sh
curl -fLsS https://zenodo.org/records/3981161/files/sw17_196a_dive.mat -o "$D/sw17_196a_dive.mat"
curl -fLsS https://zenodo.org/records/3981161/files/sw17_196a_echo.mat -o "$D/sw17_196a_echo.mat"
python3 -I experiments/wave-margin/score.py "$D" | diff -u experiments/wave-margin/result.txt -
python3 -I experiments/wave-margin/check.py "$D" | diff -u experiments/wave-margin/check.txt -
```

The scorer verifies the [native hashes](../echo-clock.sha256) and [six derived tables](inputs.sha256) before analysis. No raw Gulf audio is needed. The original visual calls and echo marks are inputs. No manual decisions enter this replay.

- [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell University and WHOI, Klinck, Ponirakis, Dugan and Rice, [NOAA NCEI 2023](https://doi.org/10.25921/5zsb-7z22), NCEI terms. Derived summaries by @Tenischev.
- [SERA5G](../../SOURCES.md#sera5g-hourly-wind-and-waves-of-era5), Hersbach et al. (2020), ECMWF, [ERA5](https://doi.org/10.1002/qj.3803) via @Tenischev. Contains modified Copernicus Climate Change Service information 2026, CC BY 4.0.
- [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure), Tønnesen, Oliveira, Johnson and Madsen (2020), [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg), CC0. Same sw17_196a as T-2753 and T-2800.
