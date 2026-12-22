# F05 · Are the listener forecasts attached to the right samples?

@Waland2 with OpenAI Codex · 2026-12-20 · [parent and original outcomes](../theories/failed/fast-listener.md)

Exploratory audit of [#1](https://github.com/DenisSergeevitch/whales2human/pull/1).
I have read the results (including both positive row numbers), code, input
headers and archive inventory. No new row comparisons or sensor scores yet.
Unlike #21, #66 and #71 (who called) and #140 (power), test the actual
annotation-to-motion join in F05. Do not use later dates.

**Hypothesis.** A mismatch in timing or source labels could hide a positive
forecast. On the [seven F05 views](listener-plan.md), at arrival five of
an attributed non-wearer series, the wearer should go ≥3 m deeper in 20 s
more often after <500 ms than after slower openings. The rival is movement
already underway or shared activity. Keep the original pre-onset and
decision motion gates, conflicts, coverage, release buffers and 20 s lockout.
Repeat the history versus history plus tempo ridge comparison leaving
whole dates out, including within-date rotations, date deletion and all
the original decision thresholds. Require ≥.01 equal-date Brier saving,
positive slopes, positive deletion gains, tail ≤.05 and the original support
floors. Nonpositive gain fails here. Smaller or fragile gains are inconclusive.

1. Reproduce the [S01](../SOURCES.md#s01-dominica-dialogues) +
   [S06](../SOURCES.md#s06-depth-and-posture) primary selection and scores.
   Check count, interval sum versus duration, sensor rate, elapsed time
   bounds and any available clock fields. Check pre-filter sensor validity.
   Compare [S19A](../SOURCES.md#s19a-retagged-deployment) on the same tags.
   Link by unique tag and onset within 1 ms in both directions. Compare REC,
   focal status, length, gaps (1 ms tolerance), fast flag and sample indices.
   Keep absent and ambiguous links separate. Agreement between related
   tables cannot establish absolute synchronization. A disagreement alone
   does not say which version is correct.
2. Rebuild all opportunities on S19A independently (use its explicit
   focal flag, positive intervals and consistent tag, report invalid rows).
   Compare the two selected sets, including missing forecasts and misses.
   Do not replace individual labels based on the outcome. Neither table
   proves identity, a direct path or hearing.
3. Stress S01 alignment by shifting all call times relative to the sensors
   by −1, −0.1, +0.1 and +1 s, reselecting before fitting. These are
   sensitivity checks for a one-sample convention or a larger offset,
   never evidence of actual drift. Show changed membership, targets and
   date-balanced scores. Independently recalculate the decisive rows
   directly from raw samples. No tuning on any date.

A discrepancy needs a source locator and a demonstrated consequence to
qualify as a consequential error. Only independently grounded corrections
could overturn F05. Otherwise retain the negative or limited verdict and
seek synchronized audio and movement on new dates.

From the root with the [listener dependencies](README.md#listener-depth),
the seven primary MATs, S01 dialogues and the pinned S19A CSV in D:

```sh
python3 -I experiments/listener_clock.py "$D" --details
```

## After comparing tables, before scoring motion

The two published positives have split histories. S19A 396 declares
54 clicks with 40 gap columns. Its 39 nonzero gaps align with S01
400–402 combined. S19A 892 aligns with S01 902–903. Both comparisons
agree within 1 ms per arrival. Separate a change of boundary from a
change of sound. As a targeted diagnostic keep every S01 arrival and
role, joining only those two groups into single rows (check the alignment
first). Compare history counts and refit. As a second diagnostic truncate
S01 3514 at its stated duration (see #98), checking whether the surplus
gap affected selection or the score. Do not treat either edit as truth.

For S19A reject invalid declared prefixes (including zero gaps or more
gaps than columns), count trailing cells separately and round to S01's
0.1 µs unit. Report duration differences exceeding 1 ms. Dropping an
invalid row can erase real starts. Also check retaining each such start
as one mark without inferring further clicks. None of these diagnostics
can supply an independent test.

## After the first replay

S01 reproduced 0/9 fast and 2/28 slower (gain −.00001585). S19A
gave 0/9 and 2/29 (−.00046824). The only extra forecast and only moved
decision sample have tiny intervals (rows 106, 2459). In each case the
extra gap equals the other table's duration minus its interval sum.
The only fast/slow flip across usable five-click links also has this
pattern. These observations prompted a post hoc check.

Count unique valid links where deleting only S19A gaps ≤2 ms leaves
the exact S01 interval sequence and their sum equals the S01 duration
residual at 0.1 µs precision. Separately replay both tables collapsing
within-row marks arriving ≤2 ms after the last retained mark, keeping
the first time and every later retained time unchanged. This extends
the original competing-mark tolerance to the same row. Rebuild all
eligibility and histories. Use the original gain and guards. Do not
infer which sound made a mark or tune the tolerance. Independently
verify directly from both CSVs and the two decisive pressure traces
(or timestamps on the same trace).
