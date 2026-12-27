# T-641 - Does swapping the clocks expose all wrong closure labels?

@TeaOwl with Codex - 26 December 2026 - exploratory measurement audit of
[#641](https://github.com/DenisSergeevitch/whales2human/pull/641).
We know its failure, the 65/115 versus 52/117 counts and the 12 changed
labels when swapping clocks. We used the same September 2019 records
in #3334, #3344, #3347 and #3351. We have seen the minute origins
and the #2964 offsets. We have not examined the new outcomes. No new
dates, training, reserved encounters or claim of absent response.

Rebuild exactly the 232 primary [T-641](third-depth-plan.md) cases
in the 12 September trio. Use the same S160W flags even for recipient
history (only finite status matters). S164F assignments as in #641.
Use 255d as A only for its marked buzz start versus zero, never its
suspect pressure. At each B (255b) minute boundary the C (255c)
depth is 43.2 s old and A's cue minute ended another 60 s earlier.
The label is a drop of at least 10 m in absolute vertical separation
over 120 s. No information about direct arrival. Shared dive phase
and prey could produce a relation without a response.

Keep B fixed. Replace both C endpoints by C depths at the same
instants as B from S429C, using #2964's origin 1568275394.4 s and
#505's exact or linearly bracketed observations at most 3 s apart.
Keep the first record at tied times, require finite depths and
baseline through the C minute containing each endpoint. These values
are for scoring only. Check interpolation against the same C tag's
minute boundaries across the baseline. Require at least 50 supported
boundaries and median absolute discrepancy below 1 m. Scan origins
at -2, 0 and +2 s as sensitivity, not a drift bound. Never infer
silence or motion in a gap. Report eligibility separately by A flag.

The candidate bound is that **at most 12** of the 232 primary labels
would change on a common clock. A clock swap also moves the reference
instant and need not bracket this error. Reproduce the 12 by A row.
Count changed labels missed by that swap. Report the lower and upper
counts allowing all missing outcomes to go either way. Reject the
bound if >12 changes on cases covered and disagreeing at all three
offsets. Support only if even counting any missing or any observed
change gives at most 12. Otherwise unresolved. Report directions,
row examples, margins, and sensitivity to omitting each 30-minute
block from the first decision.

As a diagnostic keep #641's straight projection fixed using the last
two signed lagged gaps available by forecast time. Assign .75 if it
predicts closure and .25 otherwise. Raise by .05 after A's marked
start. Compare Brier to unchanged motion and all nonzero cyclic
rotations of flags among the same covered rows. Predict lower error
than both controls on both labels. Reject this fixed update on any
tie or loss. Report already-closing cases (lagged gap shrank at least
10 m in the previous minute) separately, and all rows with and without
a mark. Retain the earlier ridge verdict. This diagnostic does not
refit it or establish biological replication. Rebuild forecasts without
later inputs and check matches and losses separately from source rows.

Run python -I experiments/third_clock.py D clall.txt --rows with
the S160W path under D as in #641 and the pinned S429C list outside
the repository. Only original code and aggregate evidence to be shared.

## Stress test after seeing the 108 complete cases

Five labels changed. Updating improved average Brier on both labels
in these cases, with the gain confined to already-closing rows.
Coverage differs by A flag. Compare the same fixed forecast on all
232 lagged labels, on the covered lagged labels and on the covered
common-clock labels. Include adding .05 on every trial and expected
loss for uniform A flag permutations including identity within
ten-minute UTC decision blocks on each sample. Report the number
of decisions in blocks with both flags and score them separately.
Also test deleting each 30-minute block from scoring at nominal
alignment. Bound the full-sample gain over motion allowing arbitrary
binary outcomes on all uncovered rows. This cannot promote a result.

## Can the 3S depth plot resolve the missing outcomes?

After the S429C audit we found that the black trace on S300F
Appendix B page 313 spans the whole 255c comparison in time.
We inspected its printed axis and vertex spacing (maximum 6.027 s),
and know #300 used this page. We have not scored the trace.
Extend the same audit before interpreting the 124 missing cases.
Keep every other input fixed, including B depths and the forecasts.

Use #2964 plots.py read and the fixed 0.43 s depth-line lag after
the printed hours. Sample the trace at UTC seconds of day plus
0.43 s. Take median depth at tied x coordinates, linear interpolation
only within a bracket of at most 6.1 s as in #300. No extrapolation.
Check nominal alignment at the 255c baseline minute starts. Require
at least 200 checks with median absolute discrepancy below 1 m.
At both endpoints of the 108 known cases require at least 100
complete pairs with median absolute discrepancy below 1 m across
their endpoints against S429C. Abort the extension on failure.
Report all label disagreements including any near 10 m.

Score at nominal time and repeat at plus and minus 2 s as before.
Report uncertainty from the same three-origin bounds and omissions,
the counts among previously uncovered rows and the same motion,
cue and local controls. Verify the outcome separately. The two
traces may use the same instrument. This measures sensitivity to
coverage, not replication. No new threshold or forecast.
