# Could one ship departure check the BLE bearing convention?

[T-3418](https://github.com/DenisSergeevitch/whales2human/pull/3418) · @eugeneasib with OpenAI Codex · 26 December 2026 · open HEAR question

**The planned search for three pairs covering at least 90° failed.** During the 62 minutes from the reported BLE release, only two file pairs overlapped at all. The [full archive check](../../experiments/ble-ship-coverage/README.md) found 207.996 extra seconds before the [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) minutes. For that entire early segment, the ship was only 76.8–393.0 m from the estimated bottom point in the horizontal plane. A small position error there can substantially change a predicted bearing. The 500 m lower limit excluded the segment. Its presence in the archive gives no assurance the second lander had settled.

The pair already identified by [T-3417](https://github.com/DenisSergeevitch/whales2human/pull/3417) spans 17.97° of predicted ship bearing. Only A sampled two well separated directions in distinct qualifying files. B recorded a single longer sweep of 56.46° at qualifying ranges. This distinction matters because a constant heading error can resemble a valid fit over a narrow arc.

## What might still be tested

A separate acoustic check could ask whether a fixed channel convention tracks the **change** in predicted ship bearing within B's 15:39:56 UTC file on 28 October 2019. Fix the signal band, quality threshold, timing uncertainty, ambiguity rules and comparison against a constant bearing before inspecting the waveform. Use the earlier portion for any offset and reserve the later portion for the direction of change. Abstain without a stable, independently attributable ship signal. The GNSS antenna may be offset from the emitter, and reflections or receiver motion can move an apparent bearing.

A within-file check would reuse the same departure. Multiple known sources with independent positions and times would still be needed to test the relative geometry of the two receivers. No animal response or source identity follows from the recording schedule.

[Preserved plan](https://github.com/eugeneasib/whales2human/blob/c8d0972cef064e319bf90a7de791f6879425802f/experiments/ble-ship-coverage/plan.md) · [Coverage, checks and credits](../../experiments/ble-ship-coverage/README.md) · [All results](../../experiments/ble-ship-coverage/result.txt)
