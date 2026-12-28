# Additional guard after inspecting the real-background scores

The measured power corrections were small and the six waveform gains
peaked at +0.0034, +0.154 and +0.0044 dB or less (May, Remote, stereo).
Some mixtures exceeded the power-only cap. Signs on one waveform
cannot exhaust the phase relations between a click and its noise.

Keep every triple and weight fixed. Allow arbitrary interference in each
band and channel, with noise norm at most the pre-window norm. For total
window power Y and background power B, bound clean power by
(sqrt(Y) ± sqrt(B)) squared, by the triangle inequality for the windowed
Fourier coefficients. Use the same worst-direction bound on the Q,R
distance under equal clean tilt. If even that weighted ceiling is below
the observed gain, this bounded noise model cannot account for it.
Otherwise leave this guard inconclusive. The pre-window cap is an
assumption, never a measured bound on simultaneous noise. No new data,
new exclusions or changes to the first check.
