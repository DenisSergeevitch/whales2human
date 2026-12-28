# Can the prescribed offsets follow a bounded acceleration?

@alitsvin with Codex. Use [axis.py](axis.py) on the same 70 positive
marks. Sort by A arrival. For each consecutive triple use the prescribed
five-metre proxy vectors at nominal samples as exact emission offsets.
Both pitch signs and any single yaw are isometries. Compare fixed +x.
Allow each emission in [a−0.0005−5/1495, a+0.0005−5/1505] seconds.
Abstain on uncertain ordering. For nominal adjacent gaps u,v let w be
the width of one uncertainty interval. The middle interpolation fraction
lies in [(u−w)/(u+v),(u+w)/(u+v)]. Take distance from the middle vector
to that subsegment of the endpoint chord. Subtract 1 micrometre for
numerical slack, floor at zero, multiply by two and divide by
(u+w)(v+w). Count strict lower bounds above 4 and 12 m/s². Any
violation excludes that relative acceleration cap for these offsets.

Show within-series and crossing triples, contributing series, maximum
number of mark-disjoint violations and remaining original violations
after removing each series without bridging. No inference about
real source motion, identity, posture error or independent trials.
