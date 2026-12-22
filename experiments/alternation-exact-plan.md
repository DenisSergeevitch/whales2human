# T-872 · Independent distribution check

The original S01 replay gave 272/616 alternating windows vs 256.36
expected, +2.68 points by date. Of 9,999 random reallocations 1,478
reached the observed score. No threshold changes.

Verify the entire primary distribution by counting all admissible
positions of singleton runs, holding the actual interior lengths available
to each role fixed. Keep the number of successive singleton runs and
the remaining inventory by role as states. Convolve across segments
within each date. Check the upper tail of the equally weighted date
statistic by integer counts. Independently recount all actual six-call
windows directly on the expanded label sequences. Check tiny examples
by exhaustive enumeration. This is verification on the same observations.
