# What if no two-tag change is fitted?

1 January 2027 · Exploratory after [the first grid](echo-results/summary.txt).
None of 32 noisy examples triggered the two-channel check. Check the
waveform of each channel separately for a change of dominant path.
This can also expose an acoustic change when a concurrent clock shift
has cancelled it. A channel-only warning can never tell whether clocks
changed. Keep it separate from an explained two-tag lag change.

For a constant, drift or insufficient fit only, apply the unchanged
[frame rule](echo-plan.md) to the first and last 12 complete seconds
per channel, measuring from the outside inward. Use fewer frames for
a short clip, leaving at least 8 s between the two sets. With fewer
than 6 frames on either side leave the check unavailable. With a
verified reversal on either channel return echo_unresolved and
preserve the baseline verdict for inspection. Keep other results
unchanged. No clock or transition time estimate. Default WAV/FLAC
path only. Never count this as an echo explanation or as a clock hit.
Recount the original grid and report how often the new alert fires on
a fixed mix and on unedited clips.

Before the next run add a separate diagnostic challenge. Use B only,
midpoint of the common interval from the same references. Delays
83.5 and 137.25 ms, polarity reversed on the delayed path, amplitude
ratio 0.22, 3 s linear swaps in both directions. Keep a clean swap,
a simultaneous 300 ms edit opposing the swap, and an opposing edit
exactly cancelling the swap. Splice as before in integer samples.
Also hold the early copy dominant with a signed edit exactly equal
in magnitude to the delay in both directions. For each pair and delay
check two cases with a moving copy. Change the delay by +2 ms linearly
over the full file by linear interpolation at the original rate and
swap in either direction without any splice. This is outside the
fixed-copy model. Keep every false step warning. Assess point and
size as before and check the sign convention in both directions.
No independent encounters, threshold changes or hardware diagnosis.

Implementation note · 1 January. Ignore the final partial second on
each channel. Use min(12, floor((whole seconds − 8)/2)) edge frames.
The moving copy has reversed polarity as well. Its interpolation delay
increases from d to d+120 samples inclusive. The moving-copy net path
field is left blank because the delay is changing.
