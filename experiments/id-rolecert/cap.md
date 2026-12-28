# The reversed cap preserves both budgets

Keeping the last twelve disjoint pairs per scene retained 1,209 targets
and 65 exchanges across eight dates. With equal date weights, the recorded
score was −0.002581 bits and the attainable range was −0.010399 to
+0.009389. One swap reached at most −0.000405 and two reached +0.001069.
Six optimally chosen locks left +0.000308 attainable and seven limited
the maximum to −0.000248. Both budgets matched the first-twelve analysis.

[Counts by date](cap.txt) stayed constant but the recorded score on
2 March 2015 changed from +0.028940 to +0.028055 over 974 targets.
The cap affects target exclusion even at zero swaps. These are separately
selected panels on the same recordings. Equal counts cannot establish
that the same rows survived or that either choice reflects true roles.

Run `python3 -IB experiments/id-rolecert/cap.py retagged.csv` with
the [shared loader](maps.py) and [budget check](check.py). The two output
headers describe date summaries and budget boundaries respectively.
