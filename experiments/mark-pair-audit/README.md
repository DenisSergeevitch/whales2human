# Reproduce the T-1374 pairing audit

[Plan](PLAN.md) · [Interpretation](../../theories/current/mark-pair-audit.md) · [Full counts](results.txt) · [Second calculation](check.txt)

Obtain the pinned retagged table from [S19A](../../SOURCES.md#s19a-retagged-deployment) and save it as retag.csv in an external directory D. Original fieldwork by the Dominica Sperm Whale Project. Table by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Link only. The repository supplies [S3092L](../../SOURCES.md#s3092l-cross-tag-links) by @lemonleks, [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev and [T-1374](../inner-clock/score.py) by @boris-timofeenko. See [input hash](input.sha256) and [repository hashes](repo.sha256). No manual pair selection.

Run from the root with D set to that directory. Tested with Python 3.12.3, NumPy 2.6.0, pandas 3.1.2 and SciPy 1.17.1.

```sh
d=experiments/mark-pair-audit
python3 -I "$d/audit.py" "$D" > /tmp/mark-audit.txt
diff -u "$d/results.txt" /tmp/mark-audit.txt
python3 -I "$d/check.py" "$D" > /tmp/mark-check.txt
diff -u "$d/check.txt" /tmp/mark-check.txt
python3 -I -c 'import runpy,sys; runpy.run_path("experiments/inner-clock/score.py")["marking"](sys.argv[1])' "$D/retag.csv"
```

Expect empty diffs and the two lines starting at “marked on two tags” in results.txt. The second program reads the rows separately, refits the clocks and uses SciPy rectangular assignment. For cardinality first, each matched pair earns a bonus greater than the total squared discrepancy. For the greatest retained sum at any size, omit the bonus. Missing edges have weight zero. This last analysis, the leave-out shares, row examples and boundary checks were added after seeing results. The solver checks the counts and objective values independently of the first program's recursion. Both programs were prepared by the same agent.

In results.txt, SSE sums squared differences in ms². The two cuts report retained gap counts and half the root mean square in ms. An empty set has count zero and no score. The final strict tolerance counts use the printed decimal values. The check program retains the initial floating-point comparison at 0.1 ms for transparency. See the [one-count change](../../theories/current/mark-pair-audit.md#how-much-is-necessarily-lost).
