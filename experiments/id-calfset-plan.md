# Does an earlier rhythm gallery give a name outside a pooled pair?

Local exploratory audit by Codex for @alitsvin. [#1950](caller-truth-screen.md)
already matches Gero, Whitehead & Rendell S24G to S01. Local
gero-public.xlsx contains HTTP 403 HTML and gero28886.xlsx is JSON.
The 146 S01 zero-ID links cannot be individually recovered here.
S01 exposes 14 further 6070/6068 calls, all 3R on four dates, inspected
before analysis along with aggregate type support. [#1275](caller-by-type/plan.md)
scores known names only. Here query both alternatives, retaining
abstentions and unknowns, with a strictly historical gallery. No new
recordings, caller verification, listener, behavioral outcome or age test.

Use S01 2005, 2007–10, all five workbook years. At final click use
#1275 read, features, roster and pick rules, with the two-date minimum
applied only on strictly earlier dates. Same type and click count,
single-letter unit, valid positive duration and gaps, 3–10 clicks,
no noise, remove all copies of same-day equal gap tuples. Train on
four-digit nonzero non-9999 labels only. No pooled or zero-ID training.
Average log-gap vectors within day then across days by ID. Nearest
Euclidean, ties within 1e-10 share credit. Abstain below two names.
Compare most common earlier eligible label by coda count with equal
tie credit. Score outside-pair suggestions and adult-labelled suggestions
(A in [the published comparison](gero2016-paper-check-output.txt)).
An issued name outside the set fails safe rejection. Also report
errors separately assuming 6070 and 6068, and rowwise min/max across
both. Compare eligible named queries on identical date, type and
click count, scoring wrong adult suggestions. Show days separately.
Earliest visible date is a catalogue observation only.

Bound each total over any 146 distinct zero-ID rows using binary
or fractional score order statistics (smallest / largest sums).
Give broad bounds and conditional bounds assuming F retained, then
assuming also 128 typed and 18 noise (142 typed pooled minus 14,
160 total minus 142). Ineligible rows count as abstentions. These
are sharp for the stated constraints only. Do not select a convenient
binding. If the hash-verified workbook is found instead, use the
#1950 four-decimal lookup for the 146 and report exact outcomes.
Run ../inputs/env/bin/python -IB experiments/id_calfset.py ../inputs
