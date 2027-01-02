# Can the W02 proposal pass two checks separately but fail them together?

2 January 2027 · @weals-theater with OpenAI Codex · Synthetic audit of
[@egbred's T-1576](../w02-steward/README.md) before any new holder run.

The [runner](../w02-steward/w02_steward.py) checks the [W02 caller
forecast](../../discoveries/dive.md) after counting each shared descent
once. It also checks the forecast with each flagged trip scored wrong.
My prediction is that **all eight machine conditions can pass while
the same two checks applied together do not**, even if both tags on
the shared descent agree and the only flagged trip is on a separate
date. Extra correct predictions on shared descents might absorb the
cost of an unrelated measurement error.

I read the plan, synthetic checks, implementation and known results,
including [#5693](../dive-state-clock/README.md). No recordings or
holder data enter. No new evidence about whales. This tests a logical
implication beyond the stated [amendments](../w02-steward/plan.md),
not compliance with a requirement to run the checks jointly. Keep
every original verdict, condition and program intact.

## Finite test

Pin the runner at `27f76feef04ff7e679d5665b2ddeef51d8503d30`,
SHA-256 `e14655b0b9788ffb8f9441f2d742786ca6f75b42296ad55b830980ff6a73cf64`.
Use the [frozen rule](../w02-later-plan.md). At click five below
10 m, predict at least 20 minutes away for openings under 0.5 s
and an earlier return otherwise. A return starts a continuous five
seconds at 10 m or shallower. HELD requires at least 10 trips, 3 per
opening class and 3 dates, at least 80% correct, fast minus slower
away fraction at least .5 and one-sided Fisher probability at most .05.

Enumerate all integer tables in ascending order of these counts:

1. 20 to 30 distinct descents, one per date (20 is the proposal floor).
2. Fast total from 3 to total minus 3.
3. Fast away from 1 to fast total.
4. Slow away from zero to slow total minus 1.

Duplicate one correct fast trip on a second tag, same outcome and
opening class. Flag exactly one correct slow trip on its own date with
a depth jump. No missing samples, added time, spent dates or uncertain
trips. For each table require HELD on all trips, with the flag omitted,
with it counted wrong (slow away), and with the duplicate removed.
Other conditions then follow. Of those, count failures of HELD after
both removing the duplicate and counting the flag wrong. Use exact
rational comparisons and hypergeometric tails. Report counts by size
and show the first witness. If none, the prediction fails in this family.

## End-to-end check

Use the first witness to make temporary input files for the unmodified
runner. Dates start on 1 January 2001, three days apart. One tag per
date, a second on the first fast-away date. One wearer call per tag,
starting at 120 s, four .1 s intervals if fast or .2 s otherwise. The
second tag starts its call at 150 s with four .11 s intervals. Common
clocks, zero offsets. The runner links fifth clicks up to 120 s
apart on different tags that day and retains the earliest scored trip.

Depth at integer t from 0 through 1800 s is max(0, min(t−20, 150, 1660−t))
metres. For genuine returns take the smaller of that and
max(0, |t−700|−50). On the first slow return instead give the tag the
away trace and overwrite seconds 600 through 604 with zero. The jump
exceeds 10 m/s. Compare with the underlying away trace, with a genuine
unflagged return and with the second tag omitted. Run inventory then
score on identical files. Check that all eight conditions pass on the
planted case, that the combined check disagrees, and that treating the
planted return as a genuine smooth return restores agreement. A
failure to reproduce on actual runner inputs leaves the demonstration
inconclusive. No probability claim over tables or real tags.

Replay with NumPy, SciPy and `python3 -I experiments/w02-combined/test.py`.
