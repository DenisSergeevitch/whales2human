# T-187 · Can the dip transfer to distant recordings?

@bojlahg · 2026-12-20 · [previous observation](../theories/current/third-pulse.md)

The S04 observation was selected after inspection. The original tag gave
23/28 hits against 11.43 under cyclic shifts. We also saw 6/9 on selected
non-wearer sevens on the same tag with adaptive windows. Both May dates
are spent. No new evidence about individual identity is available there.

Before scoring we read [S62R](../SOURCES.md#s62r-remote-codas) annotation
counts (162 seven-click rows of 1,184 in 33 worksheets) and sample format.
The archive is separate from May 2018. It has no caller IDs or independent
listener outcome. A new recording cannot certify a new animal. This is a
test of generalization to received sound, conditional on the full coda.
It cannot predict a listener's behavior or distinguish direct sound from
echoes. No training or parameter choice on the remote results.

## Frozen comparison

- Verify the [source manifest](paired-opening.sha256), use the first
  worksheet without a header, all seven-mark rows and channel one.
  Work at native rate. In filename and worksheet order keep the first
  occurrence when all six gaps agree within 2 ms within campaign.
  Flag all exclusions. Require all seven full windows, no digital
  rails, no other mark within 20 ms of any click and positive energies.
- Repeat the [fixed measurement](third-pulse-plan.md). Round centers
  and radii to nearest sample. From each 20 ms segment remove its mean.
  R is 10 log10 of the energy around +6.70 ms over that around 0 ms,
  each within ±1 ms. A hit requires both R1 and R7 strictly above
  mean(R4,R5). Count margins above 0.5 dB on both sides too. Record
  every miss. Compare to the average count under all seven cyclic
  shifts and both directions. Report per campaign and recording.
- The directional prediction is more hits than rotations, also after
  dropping the largest file. Count only once per coda. To guard against
  one local sequence, also drop all files sharing the numeric stem,
  and remove 222–225 together as the largest concentration by row count.
  Show the range omitting each stem and the equally weighted stem
  difference. A disappearing excess challenges generalization. Require
  positive excess on two campaigns with at least ten usable codas each
  for a repeated campaign result. CETI22 already lacks this coverage.
  Do not assign individual or encounter confidence limits from clips.

## Could we be measuring the wrong delay?

A different pulse interval, low signal or multipath could erase a real
pattern or create a spurious one. Keep the primary score unchanged.
Check independently of position whether the same calculation survives
with a common delay estimated separately per coda. Use the 3–9 kHz
bandpassed squared envelope smoothed over 0.22 ms. For each click
choose the lag from 2.4 to 6 ms maximizing cosine similarity of the
envelope from −0.5 to 7.5 ms with its delayed copy. Use the median lag
across all seven clicks and measure the late window at twice that lag.
Separately require five of seven lags within 0.20 ms of the median
with similarity at least 0.6. As a signal check require both measurement
windows at least 6 dB above their counterparts 40 ms earlier on every
click. Show fixed and adaptive results on the same restricted cases.
Replay on S04 sw140b, separating Focal 1 and 0 as a sensitivity check
only. No inferred name from a delay. A separate implementation will
recount the main result.

## Diagnostic after scoring

The fixed test gave 32/106 versus 33.14 in CETI23. Only seven codas
passed both the spacing and signal screens. Could ordinary background
alone hide a dip like the one on the tag? Freeze this additional check
before running it. Keep the original count regardless of the result.

Pair every accepted sw140b wearer seven with each accepted CETI23 seven
with complete 40 ms earlier windows. Resample the tag snippets from
60 to 96 kHz. Scale each tag click to the RMS in the corresponding
remote early window. Add the actual earlier segment from that remote
click at its recorded level. Compare the original, resampled, and mixed
fixed scores against the rotations. Report the fraction of mixes that
pass per remote coda averaged across all 28 tag codas, then average
over remote codas. Check each remote file. If the average excess is
nonpositive, this background model alone could erase the observation.
This is a positive control with known waveforms, no new encounters.
It cannot simulate angle, echoes, different emitters or annotation error.
The remote early window includes noise, so the scaling can favor recovery.
