# W04 plan · Does sharpness add to recent coda lengths?

2026-12-22 · @SeiOkami with Codex · [W04](../discoveries/fourth-click.md)

A local role may repeat a long coda type several times in a bout. If that
persistence is enough to explain W04's advantage on these annotations, a
forecast using recent marked lengths and opening pace should gain little
from the current call's sharp fourth click. Compare those predictions on the
same calls, with the same outcome and the same training dates.

## Cases and timing

Use the seven exploratory [S01 development dates](README.md#which-recordings-count),
one launch view each as in [#557](../theories/failed/fourth-budget.md).
The included tag views are sw106a, sw114b, sw119b, sw061b, sw078a, sw085a
and sw090a, respectively. Keep each date together, using the original REC
as the local history boundary. Other tags, later spent dates, WhAM
reconstructions, May and birth recordings are outside the test. Tags may
share whales across dates. S01, S06, S19A and the row 110 audio reconstruction
share physical encounters. No new encounters are reserved. W04's count
contrast, #557's alarm comparison and #1342's fifth-click results are known.

At the fourth mark, require gaps 1 and 2 ≥220 ms and gap 3 in [15, 160) ms.
Sharp means six times gap 3 is strictly below the sum of gaps 1 and 2.
Predict whether the same marked coda reaches seven by its assigned end.
The unit is a coda, grouped by REC and date. Use the source's local role
as a caller proxy. A nearby recipient is possible, but the annotations
supply neither a verified listener nor a response. Use positive gaps
and a nonempty local role. Reject an anchor with a different row's mark
within 2 ms of any of the four anchor marks, stopping the comparison
at click four. This cannot resolve echoes, overlaps farther apart, missed
clicks, propagation delays or motion and encounter context.

## Forecasts and decision

Context is assigned marks of rows that started in the 30 s before anchor
onset in the same REC. For every prior row, count only its marks strictly
before anchor onset. Accept that count as a length proxy if its most
recent visible mark precedes onset by at least 500 ms. Later marks must
never veto a proxy or change its count. Require at least one same-role
proxy and reject a tie for its latest start. This simulates a mark-stream
timeout on retrospective row assignments. It does not establish silence or
the availability of these labels from live audio. Report accepted proxies
that resume at or after the anchor onset as a retrospective diagnostic.

Baseline features are log gaps 1 and 2, log(1 + count of accepted same-role
proxies), log(1 + count of all accepted proxies), indicator that the latest
same-role proxy reaches seven, fraction of accepted same-role proxies
reaching seven, and corresponding all-role fraction. Add only the sharp
flag to the cue model. Standardize columns using training means and
population standard deviations (set a constant column to zero). Fit
ordinary squared loss with an L2 penalty of 1 on the standardized slopes,
an unpenalized intercept, and clip predictions to [0, 1]. Keep each entire
test date out of fitting, and split the two models identically.

Primary gain is mean date Brier loss (baseline minus cue). Report both
scores by date and pooled, and a descriptive 95% percentile interval
from 10,000 whole-date bootstrap resamples of paired fold gains (seed 4031,
nearest-rank percentiles). Require at least four scored dates, 20 sharp calls
and 20 total sevens. With support, the incremental forecast holds if gain
is at least +0.005, the interval lower bound is positive, and gain is
positive after deleting and refitting without the date with most scored
calls (earliest on ties). With support and nonpositive gain it fails.
Otherwise it is unresolved. Report every case prediction, false alarm
and miss at probability ≥0.5, screening counts and date composition.
Repeat the primary fit at a 1 s history timeout as a descriptive check.

Secondary, without a verdict: for primary-cohort calls with a fifth
mark, refit both models with an additional ICI4<130 ms indicator in both
models, as in [#1342](../discoveries/fourth-click-fifth.md). Apply the
same competing-mark guard through click five for this cohort. Show the
incremental sharp gain on that risk set. This tests whether sharpness
adds to history and the quick fifth together, while #1342 compared fast
and slow fifth gaps. [#1289](../discoveries/fourth-click-tails.md) and
[#1323](https://github.com/DenisSergeevitch/whales2human/pull/1323)
compare later tail rhythms, [#494](https://github.com/DenisSergeevitch/whales2human/pull/494)
tests boundaries, [#99](https://github.com/DenisSergeevitch/whales2human/pull/99)
tests early gaps and span, [#412](https://github.com/DenisSergeevitch/whales2human/pull/412)
tests interval ordering, and [#504](../theories/failed/dominica-order-gap.md)
adds the preceding role's gap order to B's own gaps. Here the rival is the
prior annotated local repertoire. Even a gain leaves unmeasured repertoire
and selective merging possible.

## Replay

Use [Sharma et al., DSWP and Project CETI, S01](../SOURCES.md#s01-dominica-dialogues),
CC BY 4.0 Zenodo archive (matching the pinned GitHub table). SHA-256
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
Python 3 standard library. Do not redistribute the original table.

```sh
python3 -I experiments/w04_recent_lengths.py "$D/S01/sperm-whale-dialogues.csv" --cases
python3 -I experiments/w04_recent_lengths_check.py "$D/S01/sperm-whale-dialogues.csv"
```

Independently reconstruct eligibility and history counts from source marks,
and recalculate decisive fold scores without changing the rule.
