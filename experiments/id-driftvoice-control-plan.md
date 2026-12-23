# Which cue survives a change of hydrophone?

After the primary scores, keep the same 485 cases. Reverse the
microphone roles for spectral scoring. Take the second-channel
center at the rounded stereo offset from the first-channel mark,
and compare channel 1 histories against channel 2 returns and
vice versa. No numerical delay or sign enters spectral distances.
The opposite channel samples require the measured stereo lag so
this is a sensitivity check only. Also downsample channel one
to 16 kHz, measuring #1631 bands from 500 to 7,800 Hz.

Check an abstention rule on the original channel. Use the original
spectral radius plus a temporal veto if a mark differs from the
median-gap forecast by more than twice that path's median absolute
gap deviation, with a 30 ms floor. Compare both, either alone,
and neither in both represented and masked trials. To keep the
thresholds from selecting between two histories, first remove
ineligible paths then choose the nearest spectrum if any. Report
daily, disjoint and deployment results with the original 5% masked
and 30% recall targets. The 30 ms floor and all diagnostics are
exploratory choices. No assertion about identity.
