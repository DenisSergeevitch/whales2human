# Replaying the name and date comparison

[Question, limits and sources](../../theories/current/wearer-cycles.md) · [Plan](plan.md) · [#3890](https://github.com/DenisSergeevitch/whales2human/pull/3890)

Use the files linked in the [source instructions](../../theories/current/wearer-cycles.md#replay) outside this tree. D is their directory. The independent verification needs NumPy and SciPy. The post hoc checks and synthetic test use openpyxl.

```sh
E=experiments/wearer-cycles
python3 -IB "$E/score.py" "$D/S19A.csv" "$D/DominicaCodas.csv" | diff -u "$E/result.txt" -
python3 -IB "$E/verify.py" "$D/S19A.csv" "$D/DominicaCodas.csv" | diff -u "$E/verification.txt" -
python3 -IB "$E/posthoc.py" "$D/DominicaCodas.csv" "$D/Results.xlsx" | diff -u "$E/sensitivity.txt" -
python3 -IB "$E/test_cycles.py"
```

Expect empty diffs allowing numerical rounding and 19,683 synthetic layouts passing. [Main](result.txt) · [Second implementation](verification.txt) · [Post hoc](sensitivity.txt).

For another design, supply a dictionary keyed by (individual, context) containing one cell statistic per key to [the graph functions](score.py). Inspect contrast dimension and checkable edges **before** collecting more observations in existing cells. [verify.py](verify.py) instead builds a row with a one in each of two indicator blocks, checks matrix rank before and after each row deletion, and minimizes the largest absolute residual by linear programming. These tests concern an additive model with unrestricted offsets. They do not test invariance of the full distribution or remove sampling noise.
