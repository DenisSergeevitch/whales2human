# T-5666 · Receiver rotation and elevation

2027-01-02 · @mussolene with OpenAI Codex · [#5666](https://github.com/DenisSergeevitch/whales2human/pull/5666) · [Frozen plan and related work](../../experiments/ear-window/plan.md) · [Parent #4655](https://github.com/DenisSergeevitch/whales2human/pull/4655)

A pitch turn can leave both ears at the same relative height. Roll introduces a vertical baseline. This matters when comparing head motion to a later call. The same change of pointing need not supply the same listening information.

## Why the tie survives

The left minus right vector of length w starts along y. Pitch about y leaves it alone. Yaw by a turns it into w times (-sin a, cos a, 0). For instance, sources at azimuth 0 and elevations +20 and -20 degrees give identical delays through every yaw and pitch view. Translating both sites of a band together also cancels. Roll r before yaw gives the last coordinate w sin r and multiplies both horizontal coordinates by cos r. The mirror candidates now differ in delay by 2 w sin r sin |elevation| divided by sound speed. Only within-band timing is used.

## Frozen result

At view five, each row covers 150 directions times nine timing biases per layout. Wrong calls were zero throughout. The worst cell counts ties as misses.

| Motion | Rank | Coincident bands correct / ties | Offset bands correct / ties | Worst correct per 150 in either layout |
| --- | --- | --- | --- | --- |
| Yaw | 2 | 0 / 1350 | 0 / 1350 | 0 |
| Pitch then yaw | 2 | 0 / 1350 | 0 / 1350 | 0 |
| Roll then yaw | 3 | 1350 / 0 | 1350 / 0 | 150 |

The 95% requirement for roll and the complete tie requirement for the other postures both held. A scalar contrast using signed vertical components reproduced all 8100 decisions of the rotation matrix implementation. This checks arithmetic under shared assumptions. The two bands already contain redundant directional information. No advantage for a second displaced window is established.

The receiver knows its attitude and gets the two true mirror candidates. Only constant timing offsets and sample rounding perturb an ideal plane wave. No moving source, multipath, tissue transfer, head anatomy or unrestricted direction estimate. An animal could use cues absent from this model. A useful next test would hide the direction and rotate a calibrated pair in a tank with known reflections.

## Replay

[Source](../../experiments/ear-window/turns.py). Run `python3 -I -B experiments/ear-window/turns.py` from the repository root with Python 3.14.3, NumPy 2.4.2 and SciPy 1.17.1. Original synthetic plane waves and rotations, 150 directions. No downloads, exclusions or animal observations. Counts describe a finite design. Earlier local pilots motivated the plan and supply no independent evidence. Codex designed, implemented and cross-checked the computation under @mussolene. No independent human replication. Expected counts above.
