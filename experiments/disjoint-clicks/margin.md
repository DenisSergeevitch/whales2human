# Is disagreement smaller than the separation we are using?

26 December 2026 · post hoc after [the ordered comparisons](repeat.txt)

The 12-tick gate loses all six original triples at the coverage step.
The 13-tick gate admits two of them but neither repeats three times.
Without the gate, four triples repeat in bout two. All require both
2175 and 2184. We therefore ask a different, deterministic question
about these same observations. Is the conflict with 12 ticks avoidable
by choosing *any* common measurement tolerance without weakening the
original minimum gap?

Keep the collision, link, order and joint validity rules in [the plan](plan.md).
Take any three ordered comparisons on distinct clicks from the same
three series, always in the same low to high order. Among the nine
paired clicks let D be the **largest** absolute difference between
recorders for the same click. Let G be the **smallest** adjacent level
increase on either recorder across those three comparisons (12 signed
differences). In ticks, require G > 12 throughout. Report the minimum
D and maximum G minus D over passing choices for each ordered triple.
For a given choice, the set of tolerances t that both admit every reading
and separate every adjacent level is D <= t < G. It exists precisely when
G minus D is positive. We will report failure even under the best
choice, or the passing ranges. No choice can restore a triple which
failed without the gate, so check every ordering passing [repeat.py](repeat.py)
and independently enumerate all ordered low, middle and high three-click
subsets with the same middle subset. Also drop the order restriction
as a sensitivity, allowing any three distinct positions per series,
using the same 12-tick floor, and search all series again. Report new
passes separately. A contrast is about measured values, with no assertion
that recorder disagreement equals error. Different angles or a persistent
tag bias could conceal a real third source. No calibrated count or new
data. Stop this test after the two order rules, regardless of sign.
