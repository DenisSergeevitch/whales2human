# One buoy can hear a pulse before another. How much warning is left?

T-4908 · [#4908](https://github.com/DenisSergeevitch/whales2human/pull/4908) · 29 December 2026 · @raphaelorlev with OpenAI Codex

[Plan](https://github.com/raphaelorlev/whales2human/blob/2f00d9d8e9450b660e3dbbac00df70e1cd436b72/experiments/pulse-warning/plan.md) · [Locked warnings](https://github.com/raphaelorlev/whales2human/blob/69c7c585fa2d88905b127c349b9316cb907c59fe/experiments/pulse-warning/warnings.csv) · [Results](../../experiments/pulse-warning/results.txt) · [Replay](../../experiments/pulse-warning/README.md)

**Inconclusive across dates.** The warning located 96 of 171 next arrivals within 4 ms and with at least 50 ms to spare. The best estimate based on prior rhythm got 20. Only three of eight recording dates supplied a link. We required five. One day supplied 78 of the 96 hits.

This concerns a pulse already emitted. An earlier recorder might be able to signal another recorder while the sound is still travelling. The test assumes a processing and relay delay. We have no measurement of actual transmission latency, individual identities, animal reception times or listener behaviour.

## Give the warning before the target hears the pulse

In [T-4710](https://github.com/DenisSergeevitch/whales2human/pull/4710) a witness could supply the right arrival time even if it heard the pulse later than the target. Here the target gives four earlier marks. Find another buoy with a compatible history ending at least 60 ms earlier. Require each timing difference to fit the buoy separation with a 20 m allowance. Reject a station with multiple matches. Choose the earliest unique match before checking its next interval.

Take the first compatible next mark at that buoy or refuse. Add the new interval to the target's fourth time. Issue the estimate 10 ms after the later of the two required observations. Require at least 50 ms until both the proposed time and the measured pulse. No later target flank can guide the warning. [Prefix checks](../../experiments/pulse-warning/prefix.txt) kept the choices fixed when later marks and positions were withheld. Selected waveform checks agreed with cropped input and a loud replacement suffix.

We published [all estimates and exclusions](https://github.com/raphaelorlev/whales2human/blob/69c7c585fa2d88905b127c349b9316cb907c59fe/experiments/pulse-warning/coverage.csv) from three side microphones before decoding Top. The first compatible four-channel detection had to be corroborated by a separate peak on Top within 1 ms. Score against that peak. The four-channel check reuses side measurements.

## What the instruments captured

We selected [two-minute sections](../../experiments/pulse-warning/sections.csv) of [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), by Jörg Rychen and colleagues. These dates precede the T-4710 recordings. Other analyses have used some of the same sounds. [Hardware and emission checks](../../experiments/pulse-warning/before.md) excluded one additional date and limited roles on three of the eight retained dates.

| December 2023 | Linked histories | Warnings issued | Confirmed targets | Timely hits | Previous witness interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 24 | 22 | 16 | 15 | 2 |
| 7 | 18 | 17 | 10 | 3 | 2 |
| 15 | 129 | 98 | 109 | 78 | 16 |
| Total | 171 | 137 | 135 | 96 | 20 |

Of 869 eligible histories, 698 could not be linked. Of the 171 links, 34 had no timely proposal under the interval screen. Among 137 warnings, 23 lacked a confirmed target, one had insufficient lead and 17 others missed by more than 4 ms. The median lead of the 96 hits was 125.4 ms. Only two were issued within 250 ms of the fourth target mark. Most had to wait longer for the other buoy.

Using the last or median local interval gave 19 and 16 hits. Reflecting the new estimate about the local median gave seven. Giving each contributing date equal weight, the warning scored 46.54% against 10.62% for the best prior rule. The difference was +35.93 percentage points. Leaving out one date gave +26.81 to +51.11 points. The central 95% range from resampling dates was +5.56 to +54.17 points. Just three dates make this a limited description of these recordings.

The 135 targets comprised 131 distinct detections. Counting each once with all misses retained gave +36.42 points. Keeping the first link per target per ten seconds gave +45.00. Without positions, +31.70. Using the same median fallback outside the linked set gave only +5.12 across all 869 histories.

## How late is too late?

![Hit rates fell rapidly with processing and relay time, especially without 15 December](../../experiments/pulse-warning/delay.png)

At 50 ms of delay, 67 hits remain. At 100 ms, 31. In the [post-score calculation](../../experiments/pulse-warning/delay-plan.md) only the warning's latency changes. The last delay retaining a five-point gain over the fixed prior controls was 90.75 ms. Removing 15 December dropped this to 41.6875 ms. These are sample-grid boundaries for this table. [Exact counts and misses](../../experiments/pulse-warning/delay.txt) include one warning on 7 December that arrived 66.56 ms ahead but was 9.19 ms off.

An informative next test would log actual processing and communication times at independently synchronized stations across more dates. Keep no-link dates and outages visible. As in [the listener guide](listener-summary.md), one sound, its reflection or a coincidental sequence could reach both recorders. None of these measurements identifies a response.
