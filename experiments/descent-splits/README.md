# Four targeted merges can change the descent verdict

[T-2821](../../theories/current/joint-starts-by-stage.md) found that
two annotated voices start codas unusually close together as the tagged
whale descends. The [plan](plan.md) for this exploratory audit asked how
much the result depends on treating both voices as distinct. The earlier
22% ceiling concerned a different selection, as [#2887](../near-start-bound/README.md)
explains. We can test the decision without estimating an error rate.

**Four of 32 descent pairs suffice, but which four matters.** On the
original seven dates we reproduce 32 near starts versus 6.6 expected on
descent and 66 versus 34.2 elsewhere. The fitted within-date ratio is
2.65. With four hypothetical splits repaired it can fall to 2.17, below
the planned 2.20. No three suffice. Only 6 of 1,001 four-edit sets cross.
These are counts of possibilities with no probabilities assigned.

All six need at least three edits on March 2, 2015 (061b). Five use
only that date. One uses March 31 as well. For example, join S19A lines
241/242, 246/247, 1184/1185 and 1192/1193 (wearer first, header line 1).
This keeps every wearer onset fixed and leaves the influential March 31
stretch intact. Yet the direction survives even the most adverse edits:
none of the 16,384 sets brings the ratio down to one on all dates combined
or after dropping any one date. The [date table and variants](output.txt)
also show no loss of date support. Ignoring stereo protection gives the
same minimum, with a four-edit example at 2.15.

## What changes in a hypothetical recording?

Use the parent tag per date, copy and shared-mark screens and qualifying
stretches. Match all 116 near pairs by row to the [published flags](../near-start-bound/results.txt).
Of the 32 on descent on dates with both exposures, hold 18 fixed using
the 1 to under 20 ms nearest-gap flag or stereo evidence for two sources.
These protections are assumptions. The other 14 are not known errors.
For each selected pair replace the wearer's series with both series of
marks in time order and remove the other row. Recompute screens, stretches,
stage at wearer onset and the expected count under wrapped shifts of the
other starts by 2 to 10 seconds in either direction. Score other minus
wearer in [-0.15, 0.15) seconds. Keep surface, shallow and ascent as the
comparison. No held-out encounters or new estimates of sampling precision.

For observed descent and other counts D and O with shifted expectations
E and F, the date score at ratio q is D - (D+O)qE/(qE+F). Its sum
decreases through zero at the fitted ratio. Enumerate subsets per date
and retain the smallest summed score for each total edit count as dates
are added. At 2.20 the best three-edit score is +0.431 and four give
-0.170. Repeat at unity with and without each date. A separate
[full enumeration](check.txt) uses the #2887 reader, screen and clipped
shift integral and combines date states directly. Both use the same
stage labels and stereo evidence. The separate reader uses absolute
lag below 150 ms. No boundary discrepancy changes the minimum.

The edit family only tests original descent pairs and assigns the union
to the wearer. It does not establish that such a series could come from
one whale. The four example pairs have no stereo decision in #2887.
Check direct paths and bearings for the five editable 061b pairs first.
Verifying three as distinct sources would eliminate every four-edit
counterexample under these assumptions. Synchrony could reflect a shared
dive cue. Starts include leads and cannot show a listener's next action.

## Replay

From the repository root with Python 3.10+ and NumPy for the second command,
use the three [hash-checked files](../answer-or-together/score.py) in DIR.

```
python -I experiments/descent-splits/audit.py DIR
python -I experiments/descent-splits/check.py DIR
```

Compare stdout with output.txt and check.txt respectively. No hand labels.
Reuse Assayag, Gero, Paradise and Diamant with DSWP
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Sharma et al.
[S01](../../SOURCES.md#s01-dominica-dialogues) for the parent date and
role lookups. Reuse Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 via [bouts](../behaviour-labels/bouts.csv) and Paradise et al., DSWP
[S07](../../SOURCES.md#s07-wham-clips) via #2887 flags only. No original
data redistributed. See linked ledger for terms.
