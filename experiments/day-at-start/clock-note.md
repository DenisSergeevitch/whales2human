# What is on the clock

2026-12-27, before scoring. Reading [tables.py, function one](../whale-minutes/tables.py)
shows that the reported seconds count **finite** noise values. This need
not be the physical duration. Keep the advertised P and its 60-second
variant as tests on the nominal clock. Add two sensitivity checks to the
primary count.

* P20 requires the same P files to have started at least 1,200 seconds
  before the focal stamp. [The table guide](../../tools/whale-minutes.md#use-it)
  reports recordings up to 19 minutes.
* PH requires P20 and a different UTC start hour. The recordings have
  already been selected by a scan at the start of their hour. This check
  disallows the focal hour entirely. It cannot restore discarded hours.

For each check require at least one track in its own prefix, as in P.
Count changes to P labels across **all** focal files as well. No variant
certifies a real-time detector. Whole recordings, tracks, calibrations and
the hour selection are fixed as published, even when the focal file is
subsequently excluded from a label.
