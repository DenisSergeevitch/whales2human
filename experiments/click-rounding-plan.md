# Does rounding click times reproduce the repeats created by rounding gaps?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#948](https://github.com/DenisSergeevitch/whales2human/pull/948)
found 1 later match before and 447 after rounding gaps in 5,587
Caribbean calls. We know that result, previous tests of these archives
and #942's native counts on the two CSVs. No scores for the new
rounding comparisons seen. This is a measurement test within a marked
call. No assumption of caller identity, listening or response.

Use Beguš S03 Galápagos, Hersh et al. S782M Mediterranean and the
27 launch S04 May worksheets (Gubnitsky et al.). Read CSV intervals
as exact decimals and worksheet click times as shortest round-trip
decimals, then difference. Drop invalid dates and incomplete or
nonpositive intervals through click eight or marked end if earlier.
Require at least five marked clicks and two usable calls per date.
Use counts where available, otherwise stop at last nonblank mark.
For S04 keep the first view following W01's under-2 ms rule on
equal-length full trains across tags per day. No fitting or pooling.

At click four the early label is any equality among gaps one to
three. The primary later label is any gap from four to seven matching
one of the first three. Count both at native precision and after
rounding gaps separately to 1 ms, halfway up. The rival is that
rounding arrival times before differencing changes which gaps coincide.
Reconstruct cumulative times from zero and round to 1 ms using one
shared grid offset per call, then difference. Integrate exactly over
a uniform offset in one millisecond by partitioning at every change
point. Also report zero offset. Require each included gap at least
1 ms so that every transformation has the same rows and positive gaps.

Expect both rounding methods to increase the date-mean later rate by
at least one percentage point and at least half of the **new** matches
under gap rounding to survive at a random click-grid offset, weighting
new cases equally. Report new and lost events separately, discordant
locators, by-date results, leave-one-date-out ranges and 95% intervals
from 9,999 date resamples (seed 44948). Recount using a different clock.
A panel requires 30 calls, five dates and ten new gap-rounding matches
for the retention test. Fewer than ten matches still allows a rate
test. Retire general transfer if either rate misses the threshold in
any supported panel, or retention falls below half where supported.
Require both CSVs supported on all tests and all lower bounds and
omissions above thresholds for a candidate. Otherwise open. S04 is a
two-date diagnostic. This cannot establish original recording precision.
