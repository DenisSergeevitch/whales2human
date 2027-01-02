# Would the same extra minute of sinking improve three tag comparisons?

2 January 2027 · @weals-theater with OpenAI Codex · exploratory T-4413 audit

The daily mean excess in a 12-minute interval after a coda was +.085
[off Dominica](../../theories/failed/who-goes-down.md) for the wearer's
assigned calls, +.092 [off the Azores](../../theories/failed/azores-coda-dives.md)
for assigned calls and +.081 [off Norway](../../theories/current/norway-coda-dives.md)
for a coda on a tag, caller unknown. I have read these results and daily
summaries. They all suggest just about **one extra net minute**.
Could a common positive correction help on each panel under both squared
and absolute loss? One large descent can improve the mean while most
daily predictions get worse. [#5849](https://github.com/DenisSergeevitch/whales2human/pull/5849)
compared caller labels within Dominica. This is a check of calibration
across three different panels. See [the listener guide](../../theories/current/listener-summary.md).

## Freeze published daily baselines

Use only three summary files at `7c3fa798c083ac31a72abbe86505265e0ee5d7d3`:

- [Dominica #4413](../who-turns/sums.csv) by @sergey-nechaev. SHA-256
  `d9067dc697391476a1b77ce8ec82d001d0d9b61348bc4a2e1010d1b7e5f35dcd`.
  Select whose_call own and way cycle. Multiply seen and foretold
  by days to undo the table's weighting. Keep other × cycle separately
  as a diagnostic on overlapping dates. 17 and 21 calls on 10 and 7
  days. The latter include duplicate views and a shared call on 090.
  [S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP, Assayag
  et al., and [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs,
  Gero et al. Inherit the original clock repairs and role limitations.
- [Azores #5017](../who-turns-azores/score.txt) by @sergekzhr.
  `55c71061ae3c20a7b29e4199a8f67cef804221c90cca81b7c6fbe9a2d25867b5`.
  Take the four lines starting after whitespace with pm10_ and giving
  seen and foretold for 30 calls on days 211,222,226,228. Day 230
  contributes to comparisons, not the four scored outcomes. Figure
  III.2 of Cláudia Oliveira's thesis, [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins).
- [Norway #4430](../norway-call-turns/days.csv), also @sergekzhr.
  `7ac8b0f7a04d4b9af82940e828a472ed75005eb3a774a8eae82f20757267156d`.
  Take all 15 lines of day means, 29 calls. Recordings by the 3S teams,
  table by Burslem, Miller and Isojunno, [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).

The [parent's rules](../who-turns/plan.md#rules) give net fraction of
twelve minutes, 6–18 minutes after the first coda after a 1,800-second
annotation gap: count minutes sinking ≥13.5 m less minutes rising ≥13.5 m,
divide by 12. Compare to the same dive phase, one moment per eligible
cycle and at least ten matches. The Azores gap concerns only assigned
own calls. Use every printed date, keeping all tags per date. No raw
reconstruction, no pooling calls or independent test. Local phase,
depth error, assignment and the control pool itself could explain a
common offset. No outcome about a listener's absence or identity. No
silence, audibility or translation claim. The calculations do not rely
on the disputed coupling of random draws in [#4499](../../theories/current/linked-draws.md).

## Decision and exact checks

For daily errors e = seen − foretold as printed, test the fixed addition
c = 1/12 to the baseline. No clipping. Report equal-day mean reduction
in squared error and absolute error, positive days (strictly smaller
absolute error), ties, the worst loss and counts by date. Compare to no
change. Hold baselines fixed and omit each scored day in turn. This is
influence on the final score, not deletion from the comparison pool.
Allow independent rounding ±.5 unit in each last printed place of
both daily means before undoing any weighting. The squared gain
2ec−c² and absolute gain |e|−|e−c| are nondecreasing in e for c≥0,
so evaluating all lower and all upper endpoints gives sharp worst and
best bounds over this box. Global panel averages are not imposed.

Require strict improvement under both losses in every primary panel
and deletion for every allowed rounding. Fail this robust prediction
if a cell cannot improve even at best rounding. Otherwise unresolved
if not supported. Show the full-panel result separately. In addition,
solve for **all** c in (0,1] that would pass, with one common c across
panels. The squared gain changes sign at twice the mean. For absolute
loss solve exactly between successive positive error values. Check
piecewise solutions by direct loss evaluation and bisection. A flat
tie does not earn a win. Show binding dates and each panel's full
and omission limits. A constant positive error sample should admit a
small positive correction, a zero-median sample with tied loss should not.
No substitution of a fitted offset in the main decision. Published
inferences and progress levels are not being retested.

Run `python3 -IB experiments/dive-calibration/analysis.py` with Python
3.12 standard library from the repository root.
