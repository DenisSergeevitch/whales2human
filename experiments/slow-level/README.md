# T-3668 | Slow marks and the next minute of depth

[Report](../../theories/failed/slow-level.md) and [plan](plan.md).
Use Python 3.11+ (tested 3.14.7), NumPy 2.5.5 and SciPy 1.18.1.
FILE is the external experiment_clean.RData from
[Burslem, Miller and Isojunno with 3S teams, S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
OSF g698z v1, CC BY 4.0. Keep outside the tree. Both commands verify
SHA-256 22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9.

~~~
python -I experiments/slow-level/model.py FILE
python -I experiments/slow-level/check.py FILE
~~~

Compare [output](output.txt) and [check](check.txt). No manual steps.
The reader adapts [#2648](../click-imprint/intervals.py) via #3652 and
uses [#2960](../transit-dive-boundaries/score.py) for minute samples.
Only fixed primitive vectors are read. Group numbers 0 through 6 follow
GROUPS in model.py. Both sound lists must span the nominal lookback
through the decision by first and last annotation start. This does not
prove continuous coverage. Use median GMT minus elapsed time on each
tag, round to milliseconds and screen clock discrepancies as planned.
Use starts only. Removing a positive-duration guard inherited for RC
in the initial implementation left both output files identical.

Flow counts are ordered pair minutes, before selection by A marks.
After exclusions 9,691 minutes are available across all groups.
Zero listed marks can enter training. Test groups never enter their
own neighbor pools. The two B sound indicators have unit weight.
Within each shift block the columns after the label are count, MAEs
for baseline, reduced, last and zero, saving and maximum saving (m).
Common means repeats also eligible exactly 120 seconds earlier.
Earlier uses the baseline available then. Equal rows average groups
with repeats, singles and the earlier comparison. Delete rows omit
each included group in turn. Shifts move A marks only.

The second script shares extraction and eligibility, independently
counts slow marks by inequalities, computes distances with SciPy,
selects the eighth ordered target and recomputes nominal errors. It
prints the first repeat per group with B elapsed milliseconds, count
and signed changes (positive deeper), then common and all-group MAEs.
The latter is a post-score sensitivity check.
