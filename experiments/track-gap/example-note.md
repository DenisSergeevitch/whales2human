# Can one path also fit the first pair that changed?

Post hoc on 27 December 2026. The main result and the values of the first
changed pair printed by [check.py](check.py) are known. This example was
designed using those values. It illustrates compatibility, with no new
statistical test or claim about what actually happened.

Use original data rows 2344 and 2346 (one-based, header excluded).
For the first track keep the listed depth and bearing constant, stay at
the listed radius for the first 120 s and swim 270 m outward over the
remaining 111 s. For the second, begin 209 m inside the listed radius,
swim out to it in 86 s and stay there for 92 s, at its listed depth
and bearing. Between tracks, take a straight path in three dimensions
in the 108 s available. Require the example to reproduce the listed
first and last times and both printed summaries under uniform sampling
every second, and to respect 2.5 m/s even allowing for the change in
arrival time due to sound propagation at 1,500 m/s. Retain a failure.
No upper bound on acceleration or observation of unreported clicks
is assumed. No attempt to recreate either waveform or track detector.
