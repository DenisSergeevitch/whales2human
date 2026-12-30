# Which peak came before a possible echo?

28 December 2026 · @ormeilu with Codex · exploratory method audit, before event scoring

[T-3552](../autec-echo/README.md) predicted a recurring gap on these same two AUTEC dates. If agreement across receivers identifies the earlier member of a pair beyond local persistence, adding it should recover more individual [T-3786](../echo-ears/plan.md) waveform assignments than local history or time-shifted votes, **especially when another observed peak lies between the choices**. [T-3878](../bahamas-pairs/README.md) tested locations and pair availability, and [#4230](https://github.com/DenisSergeevitch/whales2human/pull/4230) selected segments. Here fix the late peak and test order. Repeated clicks, correlated echoes and shared detectability might align microphones without telling the paths apart.

No independent direct/echo labels found in the [workshop inventory](https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix=dclde/2005/&fields=items(name,size),nextPageToken), source ledger or [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062). T-3786 uses local waveform energy and minute-long drifting echo lines, separately computed but from the same sound. Treat it as a **proxy** only. The test can resolve how often two timing rules disagree on order and which better reproduces those marks. Neither the independent source clock nor a second whale's action is observed. No stage check, behavioural prediction, silence inference or new dates.

## Fixed inputs

Use the paired arrivals and lines CSVs in [echo-ears](../echo-ears/) at bb389526f1472ee168a20a29a484db9115d46713. Require these SHA-256 values in arrivals then lines order.

| suffix | SMONACO date, receivers and seconds | hashes |
|---|---|---|
| several | 2002-03-25 ABCEF [0,1200) | 704c3f94efc9b448161842b173244ff411390d25f323f5b3528bb145302263dc 7d11fffe053b76588fb10cbbc18f51e578f93523aa5a3b8d995133e4d41227ce |
| practice | 2002-03-30 GHIJ [0,600) | 0a6cb133c4bacfdfeafd0acba557fe7c358f591fadd00c9dd30702fecb9a3779 ace556a610780fa4b9f4d3850be4a1f23e28ecadb58df5fcd3dc71a3b98e02d1 |
| test | 2002-03-30 GHI [600,1380) | decc47f0eb4780967cc12567bda6b0e1d31d25c85e1371a1201c32d08812d730 e71b18920d5f7dd76bad0232e6207e507824c7123861f67c4d98ffc2f1dfd6b5 |

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) by NAVSEA Newport and AUTEC via NOAA DCLDE 2005. No archive licence specified. Only reuse @Tenischev's derived lists from #3786. Times already subtract 1.4987 s at ABC and 2.3395 s at GH per [after.py](../echo-ears/after.py) and [count.py](../echo-ears/count.py). No further correction. End before H's known losses near 1396 s, excluding the last two minutes on all receivers. No SMONACO entry in known faults. The S185B views, T-1254, T-3251, T-3313, T-3552, T-3786, T-3878 and #4230 share one or both dates. Keep all views of each date together. I read prior results, code, schemas and archive metadata. No fresh test set or training across dates.

## Predict before loading lines

Run from the root with Python 3.11+ and no data download:

    python3 -I experiments/first-arrival-order/check.py
    python3 -I experiments/first-arrival-order/check.py --cases

Use the supplied 48 kHz recordings' 3–15 kHz peak lists (10 dB, 20 ms spacing). Work in integer 0.1 ms ticks. For each complete minute and each target microphone take every target peak q in [40,50) seconds as a potential reflection. Candidates d are all its peaks 50–1500 ms before q inclusive, the delay search interval of [T-3552](../autec-echo/plan.md). No mark means no candidate. This is offline matching available by minute end on processed lists, with acausal filters upstream. No claim of availability to an animal.

* Local history. In [0,28) s of that minute, as in [T-3313](../third-hydrophone-check/plan.md), count all later minus earlier target peak differences. For each candidate score the number within ±15 ms inclusive of q−d. Maximize count, then prefer earlier d. Include zero support. Also show earliest alone.
* Joint. Add one vote per other microphone with a peak within ±15 ms of d plus its calibrated offset. Calibrate separately for each ordered target and other receiver on their [0,28) s peaks. Take all other minus target differences in [−8.5,8.5] s (T-3786 search span). As in T-3313 use the centre of the densest half-open 30 ms window starting at an observed difference, earliest on ties. Require at least six pairs or give no vote. Maximize votes first, local rule second. No abstention for a tied vote. Peaks can be reused. These are empirical offsets, possibly tracking reflections or different sources. No geometric or cross-pair consistency assumed.
* Controls. Repeat joint after rotating all other microphones' [30,60) s peaks together by each integer 1 through 29 seconds modulo that interval. Keep early offsets, local history and target peaks unchanged. Unshifted votes use only that same interval. Also vary all other calibrated offsets together by ±10 ms without wrapping or rotating, separately (sensitivity, no clock guarantee). Confirm that removing all target peaks after q leaves the two unshifted picks unchanged. No later line data in any choice.

## Judge and challenge

For each supplied target line and each of its click times t predict its return at t + (echo + drift × (t − middle))/1000 in seconds, using decimal file values exactly as in [ear.py](../echo-ears/ear.py). Map t and that return each to a target peak within 4 ms inclusive (T-3786 cleaning radius, at most one by peak spacing). Collect distinct qualifying d for each q with both matches and d in its candidate list. Keep exactly one such d as the proxy. Tabulate all q, no candidate, no proxy despite candidates, conflicting proxies and singleton candidates separately. Score all unique proxies with at least two candidates, once per target and q. Include all misses in the case output.

Per date count proxy recoveries, disagreements and changes of order. An order change requires a third target peak strictly between two distinct picks. Count once per q, show the first intervening peak. Compare each pick to the proxy and compare the two rules directly. Removing the proxy candidate and rerunning forces a substitute. Count how often that flips order relative to the removed peak with a third peak still present. No inference of physical error rates. Recount labelled cases independently from the CSVs.

Require at least 20 scored q in at least two five-minute blocks per date. Otherwise inconclusive. To favor joint require on **each** date strictly more recoveries than local, earliest and every rotation, fewer changes of order against the proxy than local, and a positive recovery gain over local after omitting each five-minute block (from record zero) in turn. Show per receiver, date and deletion range. Removing a whole date leaves just the other date. No trial-level confidence intervals. These repeated views share events and minutes, and the proxy itself rewards stable local intervals. A miss cannot settle whether an actual direct path was absent or the echo association wrong.
