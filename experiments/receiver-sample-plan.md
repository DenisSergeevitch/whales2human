# T-244 · Which previous lag locates the other tag's depth sample?

@weals-theater with OpenAI Codex. Exploratory. [#244](../theories/failed/vowel-move.md)
used a whole-record median offset on 206 hand-labelled cases.
[#596](https://github.com/DenisSergeevitch/whales2human/pull/596)
recovered the same sample from earlier marks in 112/206.
[#467](https://github.com/DenisSergeevitch/whales2human/pull/467)
used the other recorder's own marks to retime pitch on 95 dual-labelled
cases (27 sample changes). We know these outcomes and the disputed
directions in [#297](../theories/current/pair-range.md). No scores seen
for carrying the previous directed lag to the local reference.

If the credited direction tracks the sound path, its last delay may
locate the new ending better than the most recent delay regardless of
direction. Recency alone could follow drift and shared motion. Changing
range, reflections or inconsistent credits could defeat either rule.

## Frozen timing comparison

Use the [#244 build and hashes](vowel_move.py), corrected floor version.
S01 dates, S19A marks, S58B hand categories and S06 v2 pressure and
pitch. All dates spent. Keep all 206 parent cases in the coverage count.
For each wearer A's labelled coda, B is the other tag, a potential
recipient. At A's last click estimate the **last B sensor sample at or
before the corresponding local B ending**. No B mark of this coda in
the prediction. These are offline timestamp reconstructions. Full-file
alignment sets eligibility and a coarse history cutoff. Neither clock
nor local annotation establishes a direct path, hearing or identity.

1. For scoring only, apply #467's reciprocal match to all hand cases.
   Same click count and each gap within 2 ms, B start within 1.5 s of
   the mapped A start, unique both ways among all rows. Require B Focal
   0.0 and local role >1. Check #244 B valid span, disputed 30 s history
   and finite motion coverage again at B's own end. Missing means unknown.
2. Keep histories ending strictly before A **starts** minus 3 s and its
   full-clock counterpart on B minus 3 s. Thus no target enters either
   stream. Refit the #244 clock on these prefixes (lexical tag order,
   ≥5 matches). Form reciprocal links on the prefixes with this new
   offset as in step 1, ≥3 clicks with positive complete gaps on both,
   one valid wearer and one nonwearer. Use the latest A end, breaking
   ties by larger A row. Express every lag as B end minus A end in the
   current tag order, even on opposite credits.
3. Add to A end either the latest lag with A credited (test), latest
   directed lag of either credit (main rival), prefix median start
   offset (clock rival), or parent full offset (reference). Abstain
   without the prefix clock or an earlier same-direction link. Compare
   the four on identical cases. Count exact floor hits, signed sample
   misses, absolute timestamp error and how often the two latest
   choices differ in history or sample. Report switched cases separately.
4. Primary statistic is the equal-date mean difference in exact hit
   rates, same minus latest either. Require ≥5 percentage points over
   latest either and a positive gain over the prefix median, positive
   primary gain after deleting any date, and a win over ≥950 of 999
   controls. Require ≥3 dates with ≥5 common cases each and different
   sample predictions on ≥10 cases over ≥2 dates. Below support call it
   inconclusive. Otherwise any missed criterion fails the prediction.
   Rotate the binary direction sequence over the ordered prior links
   within each case. For each replicate use one shared uniform fraction
   per date (NumPy default_rng(244596), replicate then sorted date,
   floor times prefix length, right roll). Keep lag order fixed and
   carry the latest pseudo-same lag. Allow zero rotations. Report ties.
   This is a descriptive control on dependent histories.
5. Report sensitivity on the same predictions keeping only targets
   reciprocal by gap shape alone across the entire pair, excluding
   other B rows with a click within 10 ms of any target B click, and
   keeping the earliest case then ≥10 s apart per recipient by B end,
   each separately. Also rerun with a 30 s history guard. No conclusion
   about a mechanism from a small or unstable advantage.

## Consequences for depth, secondary only

On common cases quantify absolute error in reconstructing B's 10 s
depth change at each proposed sample versus the local ending. Report
later lookups explicitly. These shifted values are diagnostics only.
For the forecast fix every target at the local B floor sample, positive
down. Use #244's date-held-out ridge and local histories at A and B
ends, recomputing B's features, plus seconds since last valid earlier
coda end before each local start and that earlier coda's mean gap
(use 30 s capped recency, zero gap if absent or no intervals).
Compare history and rhythm alone, adding A's hand a/i spectral label,
carrying B's last 10 s movement, and no change. Only train scaling and
coefficients off the held date. Repeat on the spaced subset. Compare
signed B movement by label in the 10 s before B's first click and
after its last, by date. Call a depth gain suggestive only at ≥5%
lower equal-date squared error than all rivals, positive vs history
on every date and on spaced cases with the same minimum date support.
No rescue of the primary test. The label, match and clock are
retrospective. This cannot establish a reaction, silence or semantics.

Run `python3 -I experiments/receiver_sample.py "$D" --details` with
[the parent inputs](README.md#vowel-and-movement). Print row IDs,
exclusions, timing failures, depth errors, dates and controls. Check
the decisive rows and scores with separate code before submission.

## After primary scoring · does the 100 ms grid hide a difference?

[Primary code](https://github.com/weals-theater/whales2human/commit/c618bdf4ebd73c3d10654321f78b7d3e1eda761f).
Of 104 common cases, recent scored 103, direction 101. Seventeen
switched histories gave only two different sample predictions. The
comparison lacks support. Carrying prior movement beat both ridge
models in the equal-date mean (1.1712 vs 2.5019 and 2.8410 m²).
Keep the main result fixed. The following diagnostics are post hoc.

- On the 104 cases, allow the origin of the 10 Hz sample grid to vary
  through a whole period independently per B recorder, held constant
  for all its cases. Add the same phase to that recorder's reference
  and all four estimates before flooring (times rounded to nearest ns).
  Enumerate changes, including phase zero. Report attainable min/max
  numbers of differing direction vs recent samples, bounds on the
  equal-date hit-rate gain and the mean over a uniform phase per tag.
  Test whether **any** origins allow the planned ten differences or
  +5 points. Also bound recent minus prefix median. No refitting
  or retiming pressure. A grid perturbation is not a sensor correction.
- Is the 30 s drop just selection? Count exact hits at both guards on
  their common rows. Also remove the two current coda rows from the
  full clock used to cut the 3 s histories. Freeze reference eligibility
  and parent roles. Count missing offsets and changed donor rows or
  predicted indices. Remaining history gates are still retrospective.
- Is the label useful with a stronger movement baseline? Use the same
  common and spaced dates and fixed targets. Predict persistence errors
  (next minus previous 10 s displacement) with a train-only intercept
  or separate mean by hand label, falling back to the intercept for
  missing labels. Compare both to unadjusted persistence under the same
  held-date squared error. Expect no consistent gain over both. Report
  held dates and omit each date altogether and refit. A benefit
  everywhere would challenge that expectation. No rescue of the primary
  result. Run the original command with `--checks`.
