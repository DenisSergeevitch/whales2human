# NEW · Does uneven spacing predict uneven spacing in the next voice?

20 December 2026 · @weals-theater with OpenAI Codex · exploratory plan before scoring

Related to [T02](../theories/current/shared-rhythm.md) and [W03](../discoveries/paired-starts.md).
[PR #16](https://github.com/DenisSergeevitch/whales2human/pull/16) asked about
switching to one split pattern. [#6](https://github.com/DenisSergeevitch/whales2human/pull/6),
[#9](https://github.com/DenisSergeevitch/whales2human/pull/9) and
[#34](https://github.com/DenisSergeevitch/whales2human/pull/34) studied pace or
duration. Here we test **continuous unevenness**, ignoring interval order.
Stretching every gap equally leaves this target unchanged. I know launch and
related PR results, including [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
on disputed sources and [#30](https://github.com/DenisSergeevitch/whales2human/pull/30)
on pitch. These archives were examined before, including the dialogue schema and
example rows. No scores for this rule inspected. No new encounters.

## Measurement and risk set

Use [S01](../SOURCES.md#s01-dominica-dialogues) and [S06 v2](../SOURCES.md#s06-depth-and-posture),
[launch hashes](inputs.sha256), seven [development dates](README.md#which-recordings-count)
only, one tag each in order (sw106a, 114b, 119a, 061b, 078a, 085a, 090a).
Never pool views. Within exact REC take B = presumed wearer (local 1) and A =
any other role. Test whether greater variation across A's first four gaps
predicts more variation in B's next opening. Use 100 × population SD / mean
(CV points) for each opening. Require all four intervals in [20, 500] ms to
screen close double marks and extreme breaks. Extra clicks allowed.

- At A's fifth arrival plus 2 ms, find the last B start. Require it within
  16 s before A's onset, a usable prefix ending before that onset and no B
  marks from A's onset through decision. Keep the first qualifying decision
  per B start. Require usable sensor history. Count exclusions sequentially.
- Discard disputed B prefixes (another tag's B on this date matches each of
  four gaps within 2 ms). Reject prefixes with a mark from any other call
  within 2 ms of any of five clicks on this tag. Screen possible echoes by
  rejecting a prefix matching a different same-tag prefix within 2 ms per
  gap and 1 s of onset. Check only through decision for past and current
  calls, through target fifth plus 2 ms for target. Cross-tag credit audit
  is retrospective, never a predictor. Keep all starts as barriers.
- Score only the first subsequent B start in this REC, 0.25–8 s after
  decision inclusive, with a usable unambiguous prefix. Count missing,
  early, late, short and suspect returns. No inference of silence, hearing
  or a physical response. Timing at one recorder cannot verify direct
  paths, assignment, attention or earlier preparation.

## Rival, forecast and attempted falsification

Shared activity and each animal's own habits may explain the pattern.
Fit change in CV from B's previous opening. Baseline features are that prior
CV, its log span, time from prior to A onset, numbers of B and non-B starts
in the preceding 16 s, change in B CV since the preceding B and most recent
earlier non-B CV (use the same 16 s window and usable prefixes complete before
A, zero plus an availability indicator for each missing value). Include depth
and pitch and their five-second changes (five-sample trailing medians ending
1 s before A, 10 Hz floor indices, W02 release stops). Give both models A's
log opening span in seconds, its square, and two flags for A, max/min ≤1.5
and W03 split gaps regardless of final count. Add only A CV. Also score
repeating B's last CV. Logarithms are natural.

Leave each date out, training ridge on all other rows (summed squared error
plus 10 times summed squared slopes, free intercept, training population
z-scores, constants zero). Score mean absolute error in CV points within
each held date then equally across dates. Show each date, pooled results,
every miss by source row, whole-date sign flips of paired gains, and delete
each date and refit all folds. No tuning. As a check on anomalous marks,
refit with a 30 ms lower gap limit. Separately rescore fixed predictions
with ≥1 s margin, then excluding any third call's marks from A onset through
target fifth and any A mark during the target prefix. Repeat separately
on the last alphabetic tag per date in the S06 manifest.

Challenge specificity by circularly shifting A CV within REC, A role,
fixed 60 s onset bin and 200 ms A span bin, keeping histories and outcomes
fixed. Refit 999 times with NumPy default_rng(20261220), independent uniform
shifts including zero, singletons fixed. Show movable count and add-one
upper tail for gain. This is a local comparison with approximate pace
matching. Date flips and shifts are descriptive, with shared training sets
and imperfect exchangeability.

Need ≥40 returns across ≥5 dates, else inconclusive. With support retire
this prediction here if it saves less than 0.5 CV points over baseline
(equivalent to 0.5 ms of SD for 100 ms mean spacing), fails to beat
persistence or lacks a positive added slope in a majority of folds. This
is a practical screen. A candidate also needs positive gain in every
deletion and sensitivity, ≥20 movable rows and both tails ≤0.05.
Otherwise inconclusive. No discovery claim. A decisive follow-up needs
independently identified pairs on fresh recordings with coverage and
propagation checks. Independently reconstruct selections and errors.

Run with the [external files](README.md#dive-forecasts), Python, NumPy and SciPy.

```sh
python3 -I experiments/regularity.py "$D" --details
```
