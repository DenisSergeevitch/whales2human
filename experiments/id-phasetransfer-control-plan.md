# Could shared waveform, clipping or choice of channel drive failure?

After seeing 324/678 masked issues and 364 versus 431 agreements at
equal volume, check native PCM before resampling or filtering. At
120 kHz, build an index of all nonconstant 1200-sample blocks aligned
on either channel of each retained crop and search at every position
of either channel across other retained crops. Require exact equality
of samples, excluding both sides of any match. This catches any shared
2399-sample span containing a nonconstant aligned block. Shorter or
transformed overlaps can escape detection.

Recount on retained contexts after the native PCM screen, then remove
also entire crops with either channel reaching |x| >= .999 or absolute
zero-lag whole-crop Pearson r >= .99. Report the two exclusions and
their overlap. Repeat both panels with A and B exchanged, rebuilding
detections, table matches, masks and quotas with identical cutoffs.
Retain all outcomes irrespective of the sign. Require the primary
>=30 linked queries across ten contexts and three clusters for any
directional interpretation of the reduced panels. These are diagnostics.
