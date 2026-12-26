The unrestricted second conversation also has a strict three-path
upper bound. Keep the first 92 A indices against all 311 B indices.
This was one of several blocks investigated after the full LP timed
out. Remove no candidate from the block. Restricting any feasible
solution to those A marks preserves feasibility. The same upper
certificate with the extra inequalities gives at most 91 matching
pairs on the block. Each of the 219 other A marks can add at most
one, so the full range is 308–310. Run
`python3 -B part.py "$D"` to check the packed weights in part_weights.txt.
