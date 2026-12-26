# The ship calibration does not span the BLE overlap

**Metadata audit only.** [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) gives both recorders a north. The relevant question for [#3139](https://github.com/DenisSergeevitch/whales2human/pull/3139) is whether both have an external heading check in the configurations used from October 28 through November 16, 2019.

| Recorder | North in local degrees | Reported error | Ships / recordings | Median miss |
|---|---:|---:|---:|---:|
| BLE2018-384 |−132.8°|0.8°|8 / 14|1.0°|
| BLE2019-705 |111.6°|0.4°|7 / 11|0.7°|

[Ship fits](https://github.com/lemonleks/whales2human/blob/63f00351dc69e5cd7e71eeb6451d6f5f79dd28d5/experiments/whale-minutes/ships.csv) report leave-one-ship-out uncertainty. The [orientation checks](https://github.com/lemonleks/whales2human/blob/63f00351dc69e5cd7e71eeb6451d6f5f79dd28d5/experiments/whale-minutes/ships-questions.txt) put **all eight 384 ships in the initial configuration**, with no ship for the states beginning October 3, October 28 or November 5. [#2986](https://github.com/lemonleks/whales2human/blob/63f00351dc69e5cd7e71eeb6451d6f5f79dd28d5/tools/whale-minutes.md) reports about 18° and 24° of lean in the latter two states, versus the initial 2.7°. Those dates mark available evidence rather than precise movement times. Lean changes do not prove yaw changed. Correcting tilt still leaves an unverified rotation around vertical. The 0.8° estimate cannot bound that rotation. This affects both original close windows (November 2 and 4) and the [reverse window](id-bandnull-reverse.md) (November 5).

There is also a baseline problem. [#3063](https://github.com/eugeneasib/whales2human/blob/e191ee2815bd12bc4b8f15a85b227ce0a2b67201/theories/current/two-track-minutes.md) already compared 89 m from coordinates with acoustic estimates around 250–280 m and reported a 259.4 m effective fit from matched clicks. Reusing an orientation learned from timing links would defeat the proposed external check. Different receiver locations also imply parallax. [#3158](https://github.com/lemonleks/whales2human/blob/63f00351dc69e5cd7e71eeb6451d6f5f79dd28d5/tools/whale-north.md) does not validate whale ranges. A constant north correction cannot change within-recorder angular separation.

No new calculation was triggered. No detections or holdouts were opened. An external heading check for each later 384 configuration and independent baseline geometry would allow a geometric consistency test. Agreement would still leave source identity unresolved.
