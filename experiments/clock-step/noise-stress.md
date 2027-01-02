# Does an exact-copy detector transfer?

2 January 2027 · The revised detector recovered the 64 new fixed swaps.
Probe failure conditions before recommending use. Keep the same search.
Check all 20 original S04 files in audio.sha256 individually for alerts.
No negative labels are known for those files. In both B clips use
100.5 ms delay at the start, 3 s crossfade at half nominal overlap,
both directions. For each of the 0.1 and 0.25 amplitude ratios test
constant path, path drifting by 2 ms over the recording, and a delayed
path alone filtered by the symmetric coefficients [0.25, 0.5, 0.25].
For a drifting path interpolate linearly with delay increasing from
6030 to 6150 samples inclusive, zero before the input. Add Gaussian
float32 noise at 0.3 or 0.6 times original RMS from default_rng(1062+i).
Reuse one vector per file. Use the delay at midpoint of the fade as
reference for drift. Report signed hits within 1 ms, abstentions, wrong
directions and intervals. These reuse previous dates and noise types.
A negative case can restrict, but a positive cannot establish, field use.

Integrate as an optional independent diagnostic. A transient swap sets
echo_unresolved only on previous constant, drift or insufficient fits.
Retain existing warnings and ambiguity with the additional details.
Check all 32 earlier noisy cases end to end. Preserve #5644 by default.
