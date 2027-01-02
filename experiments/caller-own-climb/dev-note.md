# Development choice (2026-12-25, before any held date was loaded)

Output: [dev-output.txt](dev-output.txt). 1,506 grid points on 13 development tags (7 dates), 414 with an
own coda in the past 5 s (C1), 185 with a fast-opening own coda (C2).

Leave one development date out: C1 −0.000089 (m/s)², positive on 2/7 dates; C2 −0.000067, 3/7.
Neither is positive, so the plan's default applies: **C1 is frozen** and the plan expects failure on the
held dates. The frozen C1 coefficient is −0.0107 m/s (an own coda goes with slightly *less* climb than
the rival forecasts, opposite to the plan's expected direction). The level-free contrast on the held
dates is therefore one-sided in the negative direction, as the plan fixed.

Notes settled while coding, before scoring the held dates:

- The `--out` option only copies the printed output to a file; it changes no number.
- "edge" skips include grid times whose window runs past the repaired end of the record (106a: 95).
- Depth is the 5-sample running median of `p` without the 0.2 s shift that caller_own_turn.py applied.
