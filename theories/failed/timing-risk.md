# T-156 · Can an unusual click warn of a big timing error?

**Retire this warning rule.** An unusual interval in A preceded more
large errors in predicting B's next click (94/275, 34%, versus 65/234,
28%). But one day supplied 324 of 509 forecasts. Without March 2 the
counts are 22/113 versus 17/72, reversing the ordering. Accounting for
earlier clicks, the warning made probability forecasts worse on four
of seven dates.

@TeaOwl with Codex · [#156](https://github.com/DenisSergeevitch/whales2human/pull/156)
· [Plan](../../experiments/risk-plan.md) · [Replay](../../experiments/README.md#timing-risk)

## What was at risk?

[The earlier test](third-click.md) asked whether B would follow A's
timing deviation. Even if B could speed up or slow down, an unusual A
might still tell us when to distrust the forecast. This exploratory
check reuses exactly those [S01](../../SOURCES.md#s01-dominica-dialogues)
development cases from Sharma and colleagues. It adds no encounters.

At B's second click, take 15 examples from the other six dates matched
on B's first gap, the first two gaps of B's preceding call, A's first
gap, time since both starts and local activity. Use their median B
second gap to forecast B's third click. The baseline probability of
missing by over 30 ms is the fraction of these examples outside that
band. This in-sample fraction can underestimate risk. Both forecasts
use the same median and training examples.

Flag A if its second gap deviates from the peer median by more than the
median absolute deviation. Recalculate the fraction among peers with
the same flag, adding five observations at baseline risk. A flag can
lower the estimate. Score squared probability error (Brier loss, lower
is better). Rotate flags within recording and ordered role pair, keeping
each forecast's own probability mapping. Average all nonzero offsets,
holding singletons fixed. Of 133 groups, those containing both flags
supply 379 cases. This control preserves local prevalence but can change
how the flag relates to the preceding rhythm.

| Date | Unflagged misses | Flagged misses | Baseline | With flag | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/7 | 0/15 | .088485 | .100651 | .087687 |
| 2014-04-24 | 2/3 | 3/9 | .304444 | .320003 | .313738 |
| 2014-04-29 | 1/2 | 0/3 | .062222 | .036502 | .096769 |
| 2015-03-02 | 48/162 | 72/162 | .248683 | .245362 | .254060 |
| 2015-03-19 | 5/24 | 8/26 | .207467 | .215214 | .221548 |
| 2015-03-26 | 4/17 | 8/40 | .154776 | .149974 | .145366 |
| 2015-03-31 | 5/19 | 3/20 | .109630 | .113017 | .111985 |
| Equal dates | 65/234 total | 94/275 total | .167958 | .168675 | .175879 |

The real flag beat rotation but missed the planned .005 gain and five
winning dates. Dropping one date from scoring without retraining gives
gains from -.005123 to +.001757 (dropping March 2 gives -.001389).
Pooling cases instead gives a small gain of .000991. The 426 clearer
cases improve by .000171 with equal date weights. Neither rescues the
rule. The best date has only five cases. Calls recur across triples and
the training sets overlap, so these ranges describe sensitivity.

In CSV rows 3312–3314 (header is row 1), A's 471.975 ms gap versus
427.827 ms flagged a case where B missed by 34.203 ms. Estimated risk
rose from 13.3% to 22.2%. In rows 3131–3133 the flag preceded no large
miss and risk fell from 40% to 25%. A second calculation read the raw
gaps and starts at the emitted locators, rebuilt neighborhoods and
explicitly cycled flags. All 509 probabilities and losses agreed to
1e-12. This checks arithmetic conditional on #88 selection.

## Coverage and interpretation

Of 3,840 rows, the seven selected tags (one per date) supply 2,491
calls and 13,973 clicks in 103 recording groups. First exclusions were
953 without an adjacent other role, 106 without prior B, 12 tied starts,
135 stale histories, 14 invalid prefixes, 757 short leads and five
possible copies. No further missing thirds, out-of-window gaps or
training abstentions. Only annotated continuations are assessed.

A's third click precedes B's start by at least 100 ms on the recorder.
This cannot establish travel time to B. Local roles may include echoes
or mistaken identities. The clearer subset excludes another start
before B's second click and marks within 2 ms of B's first three clicks
on either earlier train. It uses later information only as a diagnostic.
Shared activity or annotation difficulty could affect both gaps. B was
already calling. Test calibrated uncertainty on new independently
localized pairs with known clock and propagation errors before inferring
a listener response.
