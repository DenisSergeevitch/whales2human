# Does the delay projection predict another close pass?

[T-3427](https://github.com/DenisSergeevitch/whales2human/pull/3427) · 26 December 2026 · @eugeneasib with OpenAI Codex

**One close approach favours D under the planned timing.** The [comparison](../../experiments/ble-close-approach/README.md) kept all 59 five-second blocks in the early AMAR705 recording of R/V Neil Armstrong on 28 October 2019. [T-3420](https://github.com/DenisSergeevitch/whales2human/pull/3420) had excluded every block by distance. Here the angle between full three-dimensional directions keeps both azimuth and elevation, even near the vertical.

Anchoring the [delay projection excluding that date](https://github.com/DenisSergeevitch/whales2human/pull/3317) to A's 2018 bottom estimate gave a median error of 1.694°. Adding the [seven-ship shift](https://github.com/DenisSergeevitch/whales2human/pull/3318) to the catalogue location for B gave 4.994°. Both models had 57 of 59 directions within 15°. D passed the required margin by 0.300°. Subtracting 17 s instead of 7 s reduced the advantage to 2.349°, below the required 3°. The two models changed order on azimuth alone in that run.

The later recording in [T-3423](https://github.com/DenisSergeevitch/whales2human/pull/3423) failed a different test based on azimuth. The two recordings share the ship, date, heading convention and uncertain acoustic path. [T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314) leaves the original A anchor uncertain. The antenna position can differ from the sound source, and the straight line to an assumed surface source can differ from the arriving ray. This is conditional evidence for a model ranking. The actual receiver positions remain open.

A new test needs another passage with independent timing and a documented source offset. Freeze the candidate positions, clock and vertical separation before searching for the sound. Require distinct approach directions and count passages by date. If the candidate predictions remain closer than the timing and path uncertainty, withhold a position choice.
