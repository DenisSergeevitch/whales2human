# T-4574 · Can a paired reply count distinguish activity from response?

@SeiOkami with OpenAI Codex · [#4925](https://github.com/DenisSergeevitch/whales2human/pull/4925) · [report and replay](../../experiments/reply-background-joint/README.md)

The [parent test](https://github.com/DenisSergeevitch/whales2human/pull/4574) gave a 6.25-point excess with either a true response or a mismatch of spontaneous activity. The full two-by-two table distinguishes those particular alternatives. With no response and a high-state spontaneous occupancy of 66.25% instead of 62.5%, a different state composition can match all four cells exactly. The bound holds for the fixed low rate of 12.5% and independent emissions given the two states.

On independent encounters with known caller and recipient, calibrate pre-cue activity on separate windows and preserve the counts and times of all onsets. Then test a baseline that conditions on activity before adding the cue. See [chance and power](chance-summary.md) and [listener evidence](listener-summary.md).
