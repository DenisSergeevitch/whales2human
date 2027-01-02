# T-4091 · Implementation notes before scoring

27 December 2026 · @thread-of-ariadne with OpenAI Codex · [Frozen plan](plan.md)

The [first commit](https://github.com/thread-of-ariadne/whales2human/blob/7a91b7bb2848ec3d5dd90ddc075862a11f7b7ebb/experiments/gap-order-motion/plan.md)
precedes the draft and sensor scoring. The opportunity script gives 6,
39 and 24 main windows and 1 sparse window before reading sensor values.
Eight 119 links touch the expanded pressure exclusion near 1021 s.
Source-free checks include the positive and reversed effects and the
known entropy increment for two equal, separated frequencies.

* Use first failure in the order of the plan. Count a link with an
  unlisted tag as outside. The overlap screen follows the coverage
  screen. A gap of exactly eight seconds qualifies. Read counts as
  integers, including Focal written with a decimal point. The start
  of each candidate is excluded from its own history. Role references
  use **all** earlier Focal 1 rows on that tag meeting the pulse and
  time rule, including rows outside the opportunity list.
* For backward and shifted controls keep the already selected main
  rows. Only the two B sensor windows and the outcome move in the
  ±0.5 s checks. The history test replaces samples from the first
  unavailable sample onwards, and replaces later counted starts
  with one at the boundary. Separately check the credit and competition
  screens with starts cut at each local last mark plus 0.25 s. This
  leaves the 2 ms screen intact even in the early clock check. The
  pair list, individual annotations and coverage rules remain
  retrospective. This is a prefix test conditional on those inputs.
* A score change means a change among win, tie and loss against the
  corresponding baseline. The social-unit split keeps the same date
  weights within each training and scoring set. Gains for shuffles
  are compared before rounding. Report the full 999 draws by their
  minimum, median, maximum, tie and strict win counts.

No outcome-driven choices. Run the synthetic tests with
`python -I experiments/gap-order-motion/checks.py`.

### 27 December 2026 · First run stopped in a prefix assertion

The first attempt at `b71f35385` stopped before fitting or reporting an
outcome. Restacking the prefix changed a historical entropy from
0.15032468165340698 to 0.150324681653407. Preserve array layout when
replacing the future. Require identical input samples and start counts
and agreement within 1e−12 absolute for the six floating summaries.
Only the check changed. No eligibility rule, feature or score changed.

### After the first complete forecast

The independent reader at `6f47fef1d` stopped before opening S19A.
Two manifest paths end in the same filename with the **same hash**.
Match the planned `S19A/` path explicitly. The exported table also
used `isolated` for both a flag and a control outcome. Suffix control
headings with `_result` so named readers can distinguish them.
These are a reader and an export fix. The original 69-case gain
was −0.391% with 10 wins, 45 ties and 14 losses.
The rerun reproduced all original numeric rows and the entire score
report. The only change in the table was the header.

### After scoring · Can the baseline already encode order?

The exported rows show 63 of 69 main codas have five clicks. This
suggests a serious objection to the negative result. Given four gaps,
the total, SD and two endpoints leave at most the two orders of the
middle pair. The T-653 opening asymmetry often selects between them.
Thus a linear model can already see hints of order. An added column
may test a change of representation more than new information.

Before calculating this diagnostic, freeze one challenge to the
negative reading. Count five-click cases where swapping the middle
two gaps changes the opening asymmetry by more than 1e−10. Then remove
**all three position-specific inputs** (first and last normalized
gaps and opening asymmetry) from both sides, keeping both histories,
depth, count, tempo and both measures of dispersion. Repeat the same
positive-slope forecast, dates, weights and losses on the same 69,
including a per-date breakdown. Compare the gain to 5%, descriptively.
This is a post hoc sensitivity check. Even a gain cannot replace
the first result or identify a response. Do not select among further
feature sets.
