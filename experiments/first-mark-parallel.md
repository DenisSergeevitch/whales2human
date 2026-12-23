# Do two competing peaks keep the same timing pattern?

T02 · [#919](https://github.com/DenisSergeevitch/whales2human/pull/919)
· 21 December 2026 · @weals-theater with OpenAI Codex

Exploratory follow-up on [the original rival sets](https://github.com/weals-theater/whales2human/commit/e040eaf5c9a99cea3c3b9faf0357823d53613b6d).
We know the 15/16 strongest-peak hits, the candidate starts (including
some about 200 samples apart), the one miss and all four-mark energy
checks. We have not extracted and tested the exact peak trajectories.
No change to those earlier tests.

## Question

Several local pulses, repeated internal pulses of one click or multipath
could keep two separated peaks in parallel through four marks. Alternatively
the broad search neighborhoods could contain unrelated strong samples
at different relative times. Can a much tighter timing rule alone still
admit two conflicting first times, one inside and one outside the 1 ms
worksheet tolerance? We test ambiguity only. No assignment of direct
sound, echo, caller, recipient or behavior. A and B are recording devices.
All four marks and both complete recordings are available retrospectively.
No forecast horizon or fitting on training groups.

## Frozen rule

- Same [14 S04 hashes](sensor-shape.sha256), #202 links, three warm pairs
  per excerpt and [#919 search](first-mark-history-rivals.md). Use all 25
  forward queries, primary denominator all 16 with reference links in
  a15/b19 and a16/b21. Keep the nine without a link separate. One reused
  date, 20 May 2018. Two windows from the same devices. No holdout.
- For each surviving first peak take the earliest absolute maximum in
  the original ±30-sample window of each of the four projected A marks
  using that first peak's fixed lag. Do not repick to improve the fit.
  Require every winner to be the earliest absolute maximum in its **own**
  centered ±30 samples. Exclude incomplete searches and report them.
- Let x be each A mark's sample difference from its first, y the B
  winner's difference from its first minus x. Anchor the first peak
  exactly. At each remaining mark require abs(y − m x) ≤6 samples
  (0.10 ms at 60 kHz), one fifth of the original half-width. Intersect
  the exact closed slope intervals with [−.006,.006] samples per sample
  (±6 ms/s, a stress limit). The old ±30 alone admits m=0 by construction.
- For two tracks require a **common** m and the same ordering with actual
  winner separation strictly over 120 samples at every mark. Require one
  first peak within 60 samples of the B worksheet onset and one outside
  to count a conflicting pair. This definition does not assume either
  candidate represents the true first arrival.

## Decision and challenges

Predict at least one such conflict in **each** window. Zero in either
defeats this prediction. A single witness rules out guaranteed uniqueness
on that window. Report all rows, attrition, and retained worksheet hits
beside the original largest peak. Count single survivors outside tolerance
as errors and zero or multiple survivors as abstentions for a separate
unique-peak rule. Give the minimum residual attainable for each best
pair with opposing labels and all per-mark separations. Report loss of
any window, exclusion of A queries whose original B first search touches
a 16-bit rail and sensitivity to removing each reference query.

Compare to no slope, separate slopes and a common slope with tolerances
3, 12 and 30 samples. Also test separation without requiring agreement
with a label. At the primary setting translate the whole ±10 ms search
by −50, −25, +25 and +50 ms, retaining all checks and A intervals,
without moving the reference data into these searches. Count any two
parallel paths irrespective of worksheet labels for these and the
original. These are local background controls. Separately permute the
three later residuals together for all candidates of a query (all five
nonidentity orders), holding the A times fixed and recomputing the
slope and separation tests. This checks dependence on chronological
order conditional on the energy screen. Neither control estimates
a population false positive rate. No secondary check can rescue the
primary gate. An independent reconstruction and synthetic boundary
tests must precede interpretation.
