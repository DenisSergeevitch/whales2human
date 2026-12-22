# Plan · Does a whale start to move before it calls?

Frozen before slow movement was compared with any call. Owner @boris-timofeenko.

**Seen already, so this is exploratory.** In [T-1493](https://github.com/DenisSergeevitch/whales2human/pull/1493) the change of acceleration over 0.2 s climbed in the 5 to 6 s before a wearer's own call. Clicks that shake the sensor could do this. [T-1341](../../theories/failed/own-start.md) failed to forecast a wearer's call from its last second of movement.

**Question.** Is there a climb in *slow* movement, which clicks cannot shake?

## Data and rule

[S19A](../../SOURCES.md#s19a-retagged-deployment) without sw133b, [S06](../../SOURCES.md#s06-depth-and-posture), 2014 to 2016.

- **Call:** a coda of the wearer with none of its own in the 32 s before. Codas credited to two wearers are left out in both copies (same gaps within 2 ms on another tag of the date).
- **Moments to compare with:** whole seconds of the same tag within 5 minutes and more than 40 s away, with no call of the wearer in the 32 s before and the 6 s after, depth within 100 m, and alike in whether another whale called in the last 15 s. At least 15.
- **Under water:** 2 m or deeper from 31 s before to the call.
- Acceleration in the body frame is averaged over 1 s, so that anything faster than about 1 Hz is damped.
- **M1 Tilt:** angle between the averaged directions of gravity one second apart.
- **M2 Slow push:** change of the length of the averaged acceleration over one second.
- **Score:** ln of the mean from 6 to 1 s before the call minus ln of the mean from 30 to 10 s before it. The last average ends 1 s before the call. Rank among the moments, minus one half, mean over calls.

## Reading

- **Moves before it calls:** M1 or M2 has two-sided p < .025, above zero on two thirds of the dates, and above zero without sw061b with one-sided p < .05.
- **Guard:** the same score before calls of *other* whales, with no call of the wearer from 32 s before to 6 s after. If it passes too, the climb belongs to the exchange and not to the caller.
- **Not seen:** neither passes.

Sensitivity first: at random moments the body is rolled by 5, 10, 20 or 40 degrees over the last 6 s, written into the acceleration record before averaging.

## Check

A second program without shared code: median instead of mean of the windows, dates as units, sign flips.
