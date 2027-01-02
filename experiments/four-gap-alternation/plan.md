# Does the direction of a four-gap timing contrast carry across roles?

27 December 2026 · @madf12 with OpenAI Codex · exploratory T02 follow-up

[T-3059](../../theories/failed/third-click-partner-late-contour.md)
found that the tilt of A's first two gaps made the forecast of B's
third-to-fourth gap change worse on the same 14 Dominica date groups.
If B's next coda echoes something finer than overall pace, a ramp or a
bend, a signed contrast that cancels all three should help more than a
sign borrowed from another A call of the same type in the same section.

Known outcomes include T-3059, [T-2434](../../theories/current/coda-contour-contagion.md)
on type carryover, [the opening failure](../../theories/failed/opening-contour.md),
[the failed May transfer](../../theories/failed/coda-contour-may-transfer.md),
[T-817](../../theories/current/coda-817.md) and [PR #3610](https://github.com/DenisSergeevitch/whales2human/pull/3610)
on movement on three of these dates. Also checked open PRs and
[the archive discussion](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No scores for this rule seen. This is a new prediction of **annotated
timing** on already studied recordings. No test of silence, hearing,
movement or identified listeners. See [shared rhythm](../../theories/current/shared-rhythm.md)
and [coda choice](../../theories/current/coda-choice-summary.md).

## Clock and inventory

Use Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged CSV (aab40e2, separate dataset rights unclear) and Sharma
et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues CSV
(7228c8e, identical [Zenodo copy](https://doi.org/10.5281/zenodo.10817697)
CC BY 4.0) only for the section crosswalk. Both draw on Dominica Sperm
Whale Project observations. Link only. Use T-3059's [reader and ridge
solver](../recheck-third-click-partner-late-contour/score.py), which
verify these SHA-256 digests in that order.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2
```

As in [the T-3059 plan](../recheck-third-click-partner-late-contour/plan.md)
use all REC sections of the following single primary views, each
prefixed sw. Keep every alternate, excerpt, S01, S04 excerpt where
applicable, S06 and reannotation of the same encounter within the date.
Only the specified S19A view supplies timings. No reserve or new dates.
No identity transfer across recordings. A date may repeat an animal.

| Date | Selected | Other views excluded |
| --- | --- | --- |
| 2014-04-16 | 106a | 106b |
| 2014-04-24 | 114b | 114a |
| 2014-04-29 | 119b | 119a |
| 2015-03-02 | 061b | — |
| 2015-03-19 | 078a | 078b/c |
| 2015-03-26 | 085a | — |
| 2015-03-31 | 090b | 090a/c |
| 2015-04-01 | 091a | 091b |
| 2015-04-07 | 097a | — |
| 2015-04-10 | 100a | 100b |
| 2016-04-12 | 103a | — |
| 2016-04-24 | 115b | — |
| 2016-05-12 | 133a | 133b |
| 2016-05-13 | 134a | — |

* Group by tag date. Reject conflicting DD-MM-YYYY dates after replacing
  Hebrew מרץ, אפר and מאי by 03, 04 and 05. Retain unparsed dates on
  assigned tags. Drop missing REC or invalid onset. For sw061b00 use
  exact decimal TsTo to split into S01 sw061b002, 003 and 004 (first
  nine REC characters, optional underscore suffix). Quarantine all
  three if any merged row has other than one matching section.
* Work within (tag, section), with no offset. Use decimal TsTo plus
  consecutive ICI1…40 through the last finite gap in (0, 1.500] s
  before the first failure. No reliance on eventual length, type,
  pair labels, duration or later A clicks to issue. B requires Focal
  and Whale both 1. A requires Focal 0 and integer Whale >1. Possible
  B boundaries include every B, Whale 1 or Focal other than 0.
  Numeric roles are section-local labels, not confirmed animals.
* [Known faults](../../tools/known-faults.md) include weak surface
  coverage, double credits, loudness-based labels, echoes, wrong IPI,
  merged numbers and missing clicks. Use no IPI or cross-tag clocks.
  The S01 133a time error cannot enter the 061b crosswalk. Exclude
  133b. Separately refit without March 2 (merged roles and suspect
  rows 52 and 129) and without all dates with known double wearer
  credits or skipped time (119, 090, 091, 078). No waveform, sensor
  lag, attachment or propagation bounds. With a single annotation
  clock we abstain on direct arrivals, caller identity and causal
  order on every case.

## Freeze the opportunities

T-3059 thresholds apply, now requiring five usable clicks in each of
three rows. A usable prefix has the first four gaps each in [0.020,
1.500] seconds and no click of a different row in the same section
within 0.002 s inclusive of any of its five clicks, counting other
marks only through that prefix's specified cutoff.

1. For each A row consider the fifth marked click t, sorted by t then
   CSV line (header line 1). Count rows without a fifth separately.
   Find the latest possible B start through t inclusive. Require a
   unique start with confirmed B strictly before A's start, t no more
   than 30 s from B start. Thus an intervening B already starting on
   this clock, including exactly at t, blocks the old forecast.
2. That B anchor must have a usable prefix before A starts (strict
   cutoff at A start for conflict checks), and its last click observed
   before A starts must precede A by more than 1.500 s. A must have
   a usable prefix through t. Issue once per B anchor at the first
   qualifying t. If multiple qualify at the same t skip that tie.
   Recheck issued predictors after removing all later marks and check
   the effect of inserting a B start exactly at t.
3. Link the first possible B onset in the section strictly after t
   through t+20 s. A tied or ambiguous start, missing or unusable
   first five clicks abstains, with no search past that row. Screen
   B conflicts through B's fifth click, even if it is after the start
   deadline. Count missing starts separately when the last marked
   click is earlier than the deadline. None implies silence. Report
   exclusions by cue sign and onset margin. Refit once requiring B
   to start more than 1.500 s after t as a sensitivity to immediate
   overlaps. This later screen cannot affect original issuance.

## Which prediction wins?

Let z be natural logs of the first four gaps in seconds. Use four
orthogonal projections with vectors (1,1,1,1)/2, (−3,−1,1,3)/√20,
(1,−1,−1,1)/2 and (−1,3,−3,1)/√20. Call the last value q. It vanishes
for a constant, linear or quadratic sequence of log gaps. A stepped
pattern (a,a,b,b) can also produce a large q, so this contrast does
not isolate alternating clicks or establish imitation.

Forecast the next B's q. On scored cases fit on all other dates,
weight training cases equally. Baseline features in order are the
four prior B projections, A's first three projections, |q(A)|,
log(1+t−B anchor start), and the number of row starts of any role
in [t−10,t) in the same section. Add only q(A) for the full model.
Copy T-3059's ridge, unpenalized intercept, training population SD
and mean, constant columns mapped to zero, sum of squared errors
plus sum of squared slopes, penalty 1. Also report repeating B's
prior q. Each fit needs at least two other supported dates.

Use mean squared error (MSE) within date then equal mean over scored
dates. Gain is baseline MSE minus full MSE divided by baseline MSE.
Print individual forecasts, every miss, date counts and unscaled
q(A) coefficients. Report the range of gains after omitting each
scored date and refitting on the remainder. For description give
the exact upper sign tail at the observed number of winning dates
under independent fair date signs, counting ties as losses. Shared
animals limit that assumption.

**Repertoire challenge.** On scored cases with an explicit, nonempty
guy_coda_type (exclude case-insensitive nan, none, unknown and ?),
form groups of same date, tag, section, A role and A type. For each
nonzero q(A), replace its sign with that of each other nonzero cue
in the group. Keep magnitude, all baseline features and fitted models
fixed. Average squared errors over donors, then cases then dates.
Report separately the informative subset with both signs in the group,
on exactly the same cases for baseline, actual and displaced. This
retrospective control uses later labels, never a forecast. It need
not preserve a realizable rhythm. Also refit with prior timing alone
as the comparison by removing all four current A baseline terms
(keep B, elapsed time and activity), adding signed q(A) as before,
to expose a gain already explained by coarse shape.

Require at least 50 scored cases on six dates and ≥5% gain, improvement
and positive coefficient each on ≥2/3 of scored dates (as in T-3059).
A lead must beat repeating B, keep positive gain on every deletion
and the three sensitivity screens, and beat the displaced signs on
≥20 informative cases across ≥4 dates. If basic coverage fails, call
the test inconclusive. If coverage holds but the primary performance
criteria fail, retire this prediction here. Otherwise missing robustness
or control support leaves the result inconclusive. No threshold search.
This exploratory test can distinguish an error reduction from reusing
B's timing and A's unsigned shape. It cannot settle an absence of
response or advance the listener stage.

Run in the repository with NumPy and Python 3.11 or newer. D is an
external directory holding both pinned CSVs under their source names.

```sh
python3 -I experiments/four-gap-alternation/score.py "$D"
```
