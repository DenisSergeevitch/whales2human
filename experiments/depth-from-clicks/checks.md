# T-4784 · Checks after scoring

29 December 2026 · @levdikpavel with OpenAI Codex · [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784)

I saw S = 23.65% and T = 6.14 points and all outputs of the
[locked scorer](https://github.com/levdikpavel/whales2human/blob/bd8c2e112235db46573de24fb77505e2bae8b182/experiments/depth-from-clicks/score.py) before writing this list.
Keep the [plan](https://github.com/levdikpavel/whales2human/blob/c85338209c56176c5a7f2f1167b7bf495bbb99b8/experiments/depth-from-clicks/plan.md) and [choice](https://github.com/levdikpavel/whales2human/blob/bd8c2e112235db46573de24fb77505e2bae8b182/experiments/depth-from-clicks/development.md) unchanged.

- As planned, rebuild the issued set, fit the four rules from scratch,
  compare with the saved forecasts and check the other-day control.
- Added after scoring. Could any minute with the same whales do?
  Replace A in P with its value at each other issue at least two
  minutes away for the same B and exact set of companion IDs in the
  same file and recorder. Include donors without outcomes. Average
  squared errors across substitutes, then rows per file, then files.
  Compare H, P and shifted P on matched rows, both directions pooled
  and earlier only. Use the plan's block bootstrap separately on
  these rows for the saving relative to shifted P. Later substitutions
  are retrospective controls only. Stable shared conditions could
  explain a gain that persists after substitution.
- Where current depth is absent but an earlier depth exists for B in
  the file, repeat its most recent one and compare on those rows.
- If the 1,498 missing next depths were all somewhere in [0, 1500] m,
  bound the file-weighted H minus P squared loss over **all** issues.
  Allow a different adverse or favourable value for each missing row.
  Use the endpoints since the difference is linear. An illustrative
  range only, with no assumption that a whale remains observable.
- Refit at both other development penalties to check dependence on
  shrinkage. Do not select again or promote any of these checks to
  the main test.
