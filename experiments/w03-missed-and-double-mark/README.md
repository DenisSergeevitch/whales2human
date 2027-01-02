# Replay W03 with a missed click and one surplus mark

[Result](../../theories/current/w03-missed-and-double-mark.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/294f4449ab910bcabeefcf5f2367866756daed56/experiments/w03-missed-and-double-mark/plan.md) · [Full output](output.txt)

From the repository root, use Python 3.10 or later and SciPy with its HiGHS mixed integer solver. The recorded run used Python 3.11.9 and SciPy 1.16.2 with one solver thread.

```sh
python -I experiments/w03-missed-and-double-mark/check.py
```

Expect the following final lines.

```text
Rows 1784/1785 primary/wide: published infeasible/infeasible; distinct feasible/feasible; double infeasible/infeasible; surplus feasible/feasible
Rows 1917/1918 primary/wide: published infeasible/infeasible; distinct infeasible/infeasible; double infeasible/infeasible; surplus infeasible/feasible
Independent assignment agrees at all scored endpoints.
```

The bundled [summary](marks.json) gives arrival times relative to the first marked arrival, group ranks and history locators for each pair. These are derived from [S01](../../SOURCES.md#s01-dominica-dialogues) and contain no original source rows. Obtain sperm-whale-dialogues.csv from the [Zenodo release](https://doi.org/10.5281/zenodo.10817697) to reconstruct the summary independently of the bundled data. Pass its filename after `--source`; its SHA-256 and screen are in the [plan](plan.md). The complementary source extraction used `read_cases` in [#1355](../w03_delayed_pick.py). The [prior pressure replay](../w03-surface/README.md#verification) supplies the four fixed depth limits. It is unnecessary to download the depth file for this computation.

The primary method enumerates ordered assignments and eliminates rational constraints to obtain the A2 and B1 endpoints. The second method searches all mark-to-slot binary assignments with continuous times, including crossings. The checked positive bisection bracket is 20.839076051–20.839991893 ms. The match witness recomputes the shape, mark windows, omitted slot and cue order before it is reported. The summary and witness times use relative milliseconds, and rank 1 denotes the earliest recorded mark.
