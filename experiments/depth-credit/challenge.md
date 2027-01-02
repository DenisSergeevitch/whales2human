# Can the 187 unknown starting depths hide the whole effect?

2 January 2027 · exploratory challenge **after** [result.txt](result.txt).
We saw −0.052 points on complete transitions and a 283.75 m sensitivity
radius with current depth observed. We now ask a different question about
the full published denominator. No second chance to pass the first test.

1. All 2,085 **scored** H/P rows of [T-4784](../depth-from-clicks/plan.md),
   including 187 without x. Inherit [plan.md](plan.md), now with all 334
   scored recordings equal, cases equal inside each. Fix y and both forecasts.
   Do **not** change the weights of the 1,898 known steps. How much could
   those unseen steps add to the published saving? Keep the measured steps
   fixed and start missing x at y. Report both contributions to movement in
   points of H's next MSE. Let a=2(P−H). Under |y−x|≤C on missing x only,
   sharp radius in m² is C times the sum of w|a| there. For a conditional RMS
   budget R, radius is R times sqrt(sum(w) sum(w a²)) on those rows. No
   clipping. Find minimum C and R for movement to deliver +5 points or the
   entire observed saving, allowing perfectly favourable signs. Check also
   x in [0,1500] alone (range in T-4784 for unknown y, not a measured bound).
   Report the measured maximum absolute step and counts of measured exceptions
   to reference scales, not just comfortable scenarios. For each scale, report
   separately the adverse mean G(y) over the 2,423 anchored issues from plan.md
   under the same uniform cap on the 525 missing y. No claim on missing both.
2. A second way to defeat any motion story: on the 1,898 measured transitions,
   keep the two possible signs per row but recompute H's denominator under
   **each** reassignment, including the most adverse one. Find the sharp
   minimum of sum wG / sum w(H−z)², z=x±|step|. At a candidate fraction q,
   minimize sum w[G−q(H−z)²] by taking each row's smaller endpoint value.
   Check positive minimum denominator and bisect between −1 and 1 (double
   outward if necessary) for 60 steps; show a direct witness. Repeat omitting
   each full date block. These are bounds on the score, not feasible paths.
3. For scale, not validation, use actual independent pressure measurements.
   We have seen hashes, headers, first timestamps and published summaries,
   not computed changes. Read all five [S2870J](../../SOURCES.md#s2870j-japanese-pressure-records)
   CSVs ([hashes](../dive-transfer/inputs.sha256), CC BY 4.0), Kagari Aoki,
   Masao Amano and the Nemuro and Ogasawara field teams via BiP Earth. Use
   [T-2870's provisional attachment caps](../dive-transfer/plan.md) from
   sample zero: July 18 2013 6965854a 14400 and 7999363d 19800; July 26
   3c6b030a 14040 and July 27 f64bed83 32400 (possibly the same animal);
   September 9 2005 da23d6e1 28080. Never go past available rows. No new
   encounters claimed. Split on nonfinite depth, missing time or a clock
   increment other than exactly one second. All starts, no dive screens.
   Report per-file counts and largest absolute change between means of two
   consecutive 60-s windows, and largest max−min over any 120 consecutive
   readings (broad envelope for two within-minute estimates). Use both pooled
   maxima as uniform C in part 1, with the measured Blake maximum as a third
   benchmark. No matching, transfers of identity, or assumption that maxima
   from Japan limit movement or errors in Blake acoustic tracks. Fields `time`
   (UTC) and `depth` (positive down in m) only. These sliding windows overlap.
   Run `python3 -I experiments/depth-credit/challenge.py "$out/issued.csv"
   "$Japan"`; omit the last argument for the Blake-only calculations.
