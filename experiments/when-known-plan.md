# Does the first click still help once three clicks have arrived?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory T02

[@hikkamisama's #543](https://github.com/DenisSergeevitch/whales2human/pull/543)
at [03466a7a](https://github.com/hikkamisama/whales2human/blob/03466a7a3f274909912c32eb1b2bdce753b1f43b/experiments/onset.py)
reports gains of −.00493, +.05455 and +.19479 bits. It also shifts
timestamps by 100 ms, fits again and separately excludes some fast
returns. I know these results and the code. [#413](https://github.com/DenisSergeevitch/whales2human/pull/413)
added ongoing clicks to starts. [#425](https://github.com/DenisSergeevitch/whales2human/pull/425)
waited for click two on a different clock, compared onset to
recognition and found sensitivity to the 2 March training date.
[#464](https://github.com/DenisSergeevitch/whales2human/pull/464)
matched recent second clicks. No new scores for the comparison
below. All dates previously examined. No biological confirmation.

## Freeze the comparison

Could a detector that waits for **two measured gaps** use the
remembered onset to improve its timing prediction for B? I predict
a positive gain on separate recording dates. Recent individual
clicks, recognition time and the ongoing activity of B could
already give as much information. This is an information restriction
on annotations, not a detector, a minimum recognition time for a
whale, a propagation model or evidence of hearing.

Keep #543's exact return task. B is the local wearer label, A pools
the other voices. Use the same partial recordings, tag views and
microsecond rounding, cross-tag disputed B and ±2 ms onset collision
filters. Adjacent B starts in the same REC, more than 1 and at most
10 s apart. Keep every eligible return whether or not A is detected.
At each 100 ms step from 1.0 to 9.8 s strictly before the return,
forecast the next 100 ms, last bin deterministic. Same B history,
ridge logistic hazards (summed natural loss plus twice squared
slopes, unpenalized intercept), seven right-closed ages ending at
.2, .5, 1, 1.5, 2.5, 3.5 and 5 s. No recent mark gives all zeros.

- First reconstruct the original history and age forecasts. Split
  their **unchanged** bit savings by whether the latest eligible
  A1 in the last 5 s has A3 + 100 ms strictly before this tick.
  Include no such A1 separately. Count actual hit and survival
  bins. Also reproduce #543's shifted 100 ms pair and contrast
  waiting 100 ms with original timestamps preserved. Refit each.
- Strong baseline at tick t. Keep the B terms. Count **releases**
  in [t−5,t) and [t−20,t−5) and encode age of latest release.
  A row with valid onset is released at its third click plus
  100 ms, strictly before t, or never if absent. In addition
  include the same counts and age terms for all individual A
  marks reported 100 ms after each click, using report times.
  Include even marks in onset-vetoed A rows in this ungrouped
  stream. No A grouping needed for those features beyond role.
  Retrospective A/B and click membership are still assumed.
- Augment only with the age of the latest **original A1** among
  already released rows, using true times and the same seven
  ages. A release may occur out of onset order. Never give
  a model information about a pending series before its release
  except via reported individual clicks. No filling earlier ticks.
  For diagnosis also compare against the baseline with a duplicate
  release-age block, which likewise reduces ridge shrinkage.

## Scores and challenges

Use the seven #543 development dates (106a, 114b, 119b, 061b,
078a, 085a, 090b), leaving one whole date out. Train on all seven
for each other panel. Primary evaluation is its historical six
S01 dates (091b, 097a, 100b, 115b, 133b, 134a), always reporting
133b even if empty. Require ≥4 scorable dates and ≥50 returns for
a descriptive verdict. Retain the original failed coverage check
(≥10 on each date) separately. Secondary transfer on 103a, 140,
143 using the S19A and May selections in #543. Keep each exchange
together. No tuning, no concatenation of views.

Sum step log losses in bits per return and take the equal mean
of nonempty date means. **Primary** is strong baseline loss minus
augmented loss. Nonpositive fails. To support the prediction require
≥.01 bits, gains on ≥4 historical dates, positive on omitting
each, positive vs the duplicate block and strictly beating ≥975
of 999 circular controls. Otherwise inconclusive. For each draw,
rotate A1-to-release durations among valid released-series records
in each REC in release order (including zero shift), preserving
release times, individual clicks, B and the fitted coefficients.
Recompute the extra age from the resulting synthetic onsets only
after release. Seed 543552, NumPy default generator. This uses
the complete REC as a diagnostic. It is not a prospective rival
or an exchangeable null for whales. Show counts of changeable
records and an exact whole-date sign reference on the primary
gain under symmetric independent dates. Dates may share whales.

Report per-date and per-return misses, exclusions, largest
recording influence and sensitivity to the following separate
changes, none used to choose the winner.

- A2 + 100 ms, A3 without processing delay (keep the individual
  stream at 100 ms in both), omit 061b from training, and use the
  alternate historical views 091a, 100a and 133a together.
- Exclude the known repeated wearer 097a from the date average.
  Also retain only disjoint B intervals greedily in anchor order
  per REC (touching endpoints count as overlap) in evaluation.
- On S01 add to both models wearer pressure at B's anchor divided
  by 10 and signed change per second over the last 5 and 20 s.
  Sample S06 p at the last grid point strictly before each time,
  first sample at zero, native fs. For missing inputs set all
  three terms to zero and flag missing. Also shift all pressure
  lookups 11.27 s earlier as in the clock sensitivity of #488.
  These are nominal tag seconds and do not resolve A's movement.
- As a stricter source check, withhold an A report if any of
  its first three marks is within 2 ms of another row's mark on
  that recording. Keep all individual-click predictors and B rows.
  Collision checks can use 2 ms of later marks, covered by the
  100 ms reporting delay here. The initial B selection remains
  retrospective throughout.

Inputs are [S01](../SOURCES.md#s01-dominica-dialogues) dialogues
7228c8e, [S19A](../SOURCES.md#s19a-retagged-deployment) aab40e2,
[S04](../SOURCES.md#s04-may-recordings) 27 sheets from
[inputs.sha256](inputs.sha256), S19A SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
and [S06](../SOURCES.md#s06-depth-and-posture) v2 as pinned in
[translator/sensors.sha256](translator/sensors.sha256). No S05
birth rows for this question. Verify by a separate implementation
and compare original cases to #543. No inference of missing calls,
independent sources, behavioral response or semantics.

## After the primary run · 21 December 2026

[First run](https://github.com/weals-theater/whales2human/commit/60585337e3d83909955124c4cfa848377f07aa92).
On 83 historical returns the gain was .02707 bits on four of five
dates. It beat only 658/999 rotations (975 required). Only 12/83
hit ticks could change age band in those controls. Verdict stays
inconclusive. Adding pressure left .02006 bits on three dates
of five. All outcomes are now known.

One post hoc diagnostic on the **same** opportunities. Could a
fixed offset from the third report explain the gain? Give a rival
the identical seven added columns but replace each released A1 by
report time minus the pooled median report delay among valid A
releases on training dates only (even REC without scored B). Use
the arithmetic midpoint for a tie, in microseconds. Refit this
rival just like the real model. The rival never needs the first
click time at evaluation to construct the extra columns. This
tests whether changing the boundaries of the report-age bands
suffices. Unlike the rotations it needs no future durations in
the evaluation recording. It still requires assigned marks and
a third report.

Report equal-date bits saved by real over proxy, per-date changes
and how often the extra columns actually differ at hit ticks and
overall. Compare development out of fold and both transfer panels
separately. Historical is the descriptive focus. Nonpositive there
would give a concrete counterexample to the need for a measured
onset at this resolution. A positive difference cannot confirm a
new prediction here. No tuning, threshold change or new claim of
confirmation.

A pressure audit also found 18 of 37 training intervals on 106a
after a possible tag release. Show the historical comparison again
after omitting that entire date from all fits and the offset
estimate. Include the original strong comparison with and without
nominal pressure in this check. Use the identical targets, release
rule, clock, penalty, baselines and data versions above. Verify
independently. No additional inputs.
