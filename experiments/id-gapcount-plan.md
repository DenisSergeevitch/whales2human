# Does the largest peak-height gap predict worksheet count on a fixed grid?

@alitsvin with Codex. #2255 and #2260 supplied seven targets and coarse
endpoints, then tested completeness at a fixed boundary. #1477 and
#1480 searched for interleavings. Here supply neither a target count
nor endpoints inside a second. Test a fixed rule without training
on the outcomes. Worksheet sparsity, ties, suppression and repeating
impulses could separate the largest gap from the worksheet count.
No claim about counting actual clicks, identifying callers or
handling empty soundscapes.

## Metadata audit and eligibility

All 33 Remote and 27 S04 file pairs in the #2166 manifests, with
no identical audio file digests. First worksheet, all numeric times
on Remote, skip header and first four columns on S04. Round seconds
to nearest native sample. Collapse identical complete timing rows
within file. Preserve ties across distinct rows and close events.
Use half-open, nonoverlapping one-second windows from sample zero,
dropping partial tails (zero Remote marks, three S04). Predict only
on the conditional evaluation set with 1–12 entries. Metadata before
audio scoring showed 1,510 Remote and 1,147 S04 eligible seconds.
Report empty and >12 windows separately as outside scope. Flag
internal adjacent entry gaps <=10 ms and exact ties. No switching
to distinct timestamps. Read only eligible audio and filter context.

## Fixed audio rule and controls

Use channel one with 20 ms separate context before and after each
window, reflecting missing samples at recording boundaries with
NumPy reflect. Preserve clipping and flag absolute amplitude >=.999
in the second itself. Fourth-order Butterworth bandpass 3–20 kHz,
SciPy SOS forward and backward. Find absolute local maxima on the
padded interval with default find_peaks and retain only those inside
the target second. Greedy descending height, earlier ties, strict
>10 ms separation. Stop after 13 survivors. Across k=1..12 predict
the smallest k maximizing natural log(hk/h{k+1}). Assign zero gap
when either peak is missing or nonpositive and disclose short pools.
For a predicted count use the strongest k survivors, checking all
times by sorting against the sorted worksheet times with inclusive
2 ms tolerance and requiring equal lengths. Count exact without full
time recovery separately. Never consult worksheet times in scoring.

Compare to the opposite corpus's mode (smallest tie) and conventional
median on its eligible seconds only. Both medians are integers.
No count model fit or tuning. At each control count use the same
strongest-prefix timing diagnostic. Primary metrics are exact count
rate and mean absolute count error. Require strictly higher exact
rate and lower MAE than both controls on each panel and after every
date-group omission leaving >=100 seconds. Report smaller omissions,
files, count strata, close marks, exact ties, clipping and incomplete
timing matches. Keep opposite-panel constants fixed. Remote date
groups include filename proxies as in #2166. Repeated recordings and
adjacent seconds are dependent. Coarse annotation practices may
affect counts across sites.
