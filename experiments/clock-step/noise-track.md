# Can the lag follow a slow linear change?

2 January 2027 · The fixed fit missed all 16 drifting paths. Retain the
previous rule if it found a reversal or a stable path. For inconclusive
or insufficient results fit this alternative only with at least six
templates per parity. Require both fits to agree before voting.

Use each 3 ms template as before. At every absolute lag and polarity,
score each of the earlier and later windows by squared positive part
of polarity-adjusted cosine similarity, setting zero unless projection
in that polarity is 0.05 to 0.9 inclusive. Keep the higher of the two.
On each training fold search a linear change across the full duration
D in seconds from −240 to 240 samples in steps of four, including zero.
For an event at second t, shift its score curve by the rounded value
slope × ((t+0.5)/D − 0.5), nearest even. Ignore out-of-range values.
Maximize mean over training events at one integer central lag in the
original range. Ties prefer positive polarity, then first slope and
earliest centre. Both parities need ≥0.08 mean, same polarity, midpoint
lag agreement within 4 samples and slope agreement within 12 samples.
Use the opposite fit to predict each validation lag, looking ±3 samples
for the highest score, earliest tie. Vote there by the original rule.
Apply the same count and consistency checks to the pooled votes.
Report delay at the middle of the two boundary seconds (including
the whole last second) averaged across both fits. Do not resolve clocks.

New probes. In each B use 92 ms starting delay and +1.4 or −3 ms total
change over the recording. Mix ratio 0.18 or 0.32. Switch in 2 s centred
at 45% of nominal overlap in either direction, plus one corresponding
fixed-dominance control with the same initial path per case. Gaussian
noise at 0.35 times RMS, one float32 vector per clip, seed 2737+i.
32 cases total. Repeat previous cases, keep all results. These are
diagnostics on the same recordings. Count the new signed hits and false
switches without changing thresholds again.
