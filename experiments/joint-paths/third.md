## Three paths

First verify the two-path bounds. Run `python3 -B three.py "$D"`
from this directory to check the additional certificates. Lower
witnesses are the same triples of lists in joint.json. A better
solution would need at least the witness total plus one minus the
two-path optimum on every path. Apply the same filtering and dual
bound with three as the height cap. The three_*.txt files each use
the same packed weight format as one branch of joint.json.

For some bounds we strengthen the relaxation. Take two cells low
and high sharing an endpoint, ordered by increasing u. Their w
values are also nondecreasing. Every predecessor of low precedes
both and every successor of high succeeds both. At most one of the
two cells can be selected. Thus the height strictly below low plus
the sum of their indicators is at most three and at most the height
strictly below each successor of high. Add these inequalities only
for adjacent alternatives within 1 ms for efficiency. Retain all
candidate cells, even ties.
