# Replay the paired rotation audit

[Result](../../theories/failed/relative-swimmer-turn.md) · [Plan](plan.md) ·
[Full output](results.txt). Python 3.11+ standard library, from the
repository root. Set D to an existing external directory. The two
requests read less than 1 MB. No manual page reading is needed.

```sh
url='https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf'
curl -fsSL --range 72592224-72985098 --max-filesize 392875 "$url" -o "$D/184.bin"
curl -fsSL --range 77460960-77809679 --max-filesize 348720 "$url" -o "$D/197.bin"
python3 -I experiments/relative-swimmer-turn/check.py "$D" > "$D/results.txt"
diff -u experiments/relative-swimmer-turn/results.txt "$D/results.txt"
python3 -I experiments/relative-swimmer-turn/recount.py "$D"
```

Expect no difference. The second program shares the input and graph
reader. It pairs actual minute rows by brute force and projects every
mark forward to candidate decisions. Complex unit vectors give the
signs before and after each decision. It verifies tag, time, class
and all four signs against the first program. Group, grades and
disagreements come first. The last three lines give the added 241
check without recent listed B buzzes. Columns are shift in seconds,
recent and older counts, and the two contrasts.

```text
186 19 8
241 27 7
244 43 9
255 15 9
259 72 30
-15 6 3 -1.0594 -0.2873
0 5 3 -0.696 -0.1854
15 5 3 -0.696 -0.1854
```

[check.py](check.py) also removes all later rows and later-ending
marks at every graded issue and checks the same decision. In
[results.txt](results.txt), the first exclusion per candidate is
counted, then recent and old are grades. Each pair of scores gives
B alone first and relative to A second. The ±150 s sensitivity
moves only 259a. The earlier control shares one time window with the
primary comparison. It is a timing check on overlapping records.

Use Burslem, Miller and Isojunno's [S2648R v1](../../SOURCES.md#s2648r-norwegian-sound-intervals)
(CC BY 4.0) via @codeproger's [heading table](../tagged-course/norway/README.md)
and @rskvazh's [interval extract](../dc-blackfish-audit/extract/README.md).
Credit the 3S field and acoustic audit teams for deployments and
annotations. The extract lacks the focal flag. Missing marks do
not establish silence. [S101T](../../SOURCES.md#s101t-paired-tag-times)
and [S164F](../../SOURCES.md#s164f-double-deployments) support the
deployment grouping via [T-401](../../theories/failed/norway-pair-separation.md).

The plot axes follow [#3943](https://github.com/dshvedov/whales2human/blob/7cc59c5f24eb51c1321cbed9ef5251585f8048d4/experiments/buzz-heading/plot.md).
We verify the inflated page content streams of Kvadsheim et al.'s
[S300F Appendix B](../../SOURCES.md#s300f-norwegian-depth-plots)
(2021, pp. 184 and 197), not the full PDF. No redistribution licence
assumed. We share no curves or figures. On 269 complete 241a minutes
the median heading error was 0.672°, the 90th percentile 1.941° and
the median pitch error 0.202°. This checks the reader on a only.
See the [plan](plan.md) for all hashes, windows and scoring rules.
