# T-889 · Does it matter *what* the wearer heard begin?

**Status: no difference detected; inconclusive on 2014–2016 (1.10, 0.53–2.27), evidence gap on
May 2018.** The estimates for matching and non-matching heard onsets were similar, but too imprecise
to compare. The interval allows a matching onset to raise the wearer's start hazard by half as
much as a non-matching one, or by more than twice as much. One date sets the interval.

**Question.** [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) and
[T-865](lead-placebo.md) ask whether *an* onset from another whale predicts the tagged whale's
(the *wearer's*) next coda start. The project's goal is a *specific sound*. Here we split heard
onsets by content. Their first gap is known once the second click has arrived. An onset
**matches** if that gap is within 15% of the first gap of the wearer's own last coda. If
whales join codas that open like their own, matching onsets should invite a start more than
non-matching ones.

[Plan](../../experiments/content-match-plan.md), frozen in
[`6661b601`](https://github.com/DenisSergeevitch/whales2human/pull/889/commits/6661b601f359085e5272cea2b2c5724e8895475f) before any
onset was split by content. Owner @YevgeniyMovsesov,
[PR #889](https://github.com/DenisSergeevitch/whales2human/pull/889). It uses the readers merged
with [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) and was rebuilt on main and
rerun after that merge. Both collections passed the #737 reproduction gates and were scored once
each.

## Result

The model is the own-cycle Cox model with base covariates, as in #737. Heard onset is
(t − 1, t]. The unheard placebo is the same split for onsets in (t, t + 1], which the wearer
cannot yet have heard.

| | 2014–2016 (S19A, 959 starts) | May 2018 (S04, 248 starts) |
| --- | ---: | ---: |
| Heard, matching: O / E_own, HR | 77 / 38.06, 2.42 | 17 / 8.50, 2.07 |
| Heard, not matching | 84 / 46.06, 2.20 | 13 / 8.84, 1.78 |
| Heard, content not yet known (second click after t) | 106 / 55.34, 2.27 | 23 / 10.84, 2.13 |
| Unheard placebo, matching: HR | 1.52 | 1.11 |
| Unheard placebo, not matching: HR | 1.43 | 1.15 |
| HR_match / HR_unmatch, heard (95%) | **1.10 (0.53–2.27)** | 1.16 (0.39–3.93) |
| Same ratio, unheard placebo | 1.06 | 0.97 |
| Dates favouring content (informative dates) | 5 of 9 | 1 of 2 |
| **Frozen verdict** | **inconclusive** | **evidence gap** (E_own match 8.50 < 15) |

*Corrected after review: the date count was "5 of 12". Three dates had no expected exposure in
one category, and the script compared them with NaN as "against".*

- **Heard onsets carry more than unheard ones, in both content classes.** The placebo's own
  hazard ratios (1.43–1.52 on S19A, 1.11–1.15 on May) are well below the heard ones (2.07–2.42).
  Only the match/unmatch *ratio* is similar on both sides.
- **The content-unknown class says nothing about timing-only cues (withdrawn after review).**
  Every one of these onsets began less than one click gap before the start (median 0.115 s on
  S19A). That is the near-coincident zone where #865 could not separate heard from unheard. The
  same rule applied after the start gives HR 2.21 on S19A against 2.27 heard; May gives 1.11
  against 2.13 on small counts (figures from @siriusfreak's review). *Earlier wording: "The
  content-blind onset carries as much as a matching one … This is what a timing-only cue
  predicts."*
- **No band choice rescues content.** On S19A the ratio was 0.93 at a 10% band, 1.22 at 25% and
  1.16 after the shared-click screen. On May it was 1.02 and 1.09 for the two bands, and 1.16
  after the screen.
- **It is not refuted,** because the S19A upper bound (2.27) does not exclude an effect of 1.5×.
  The per-date counts are small (often under 5 matched starts).

## What this means

Within the #737 own-cycle model, this test detected no difference between matching and
non-matching heard openings. It also could not rule out a moderate one, in either direction. So it
neither shows that the opening rhythm carries information beyond "a coda has started" nor shows
that it does not. Earlier content tests on other outcomes were also not supported ([T-131](../failed/matched-reply.md), [T-135](../failed/type-switch.md),
[T-189](../failed/identity-reply.md), [T-15](../failed/count-copy.md)). Unlike them, it uses
the wearer's own cycle and an unheard placebo.

## Limits

- **One date sets the interval.** Exploratory, reused recordings. On S19A, 2 March 2015 (tag
  sw061b) supplies 39% of starts. Leaving it out moves the ratio from 1.10 to 0.78; leaving out
  any other date gives 1.04–1.21. On May (2 dates, 3 tags), leaving out a tag gives 0.95, 1.27
  and 1.60 (sw140a, sw140b, sw143a; @siriusfreak's recount).
- **Grouping by wearer instead of date** (post hoc audit, [planned first](../../experiments/content-match-plan.md#audit-addendum-2026-12-22-written-before-running-it-post-hoc)).
  Some S19A whales wore tags on several dates (FORK on three, TBB on three). A
  leave-one-wearer-out jackknife over 15 wearers gives 1.10 (0.52–2.33), against 0.53–2.27 by
  date. The verdict does not change.
- **A 15% first-gap match only loosely tracks coda type.** A random other-voice coda on the same
  tag matches the wearer's opening 28% of the time. P(match | same type) is about 0.60 and
  P(match | different type) about 0.27 (@siriusfreak's recount). A true same-type effect of 1.5×
  would therefore appear as roughly 1.14× on this contrast. The power statement below is for the
  match contrast; detecting a same-type effect needs far more data.
- **The placebo is not lag-matched.** Heard matched and unmatched onsets are at least one gap old
  by t. The frozen placebo splits every onset in (t, t + 1] by its full first gap. A lag-mirrored
  guard gives 0.82 on S19A and 0.84 on May, against the frozen 1.06 and 0.97 (@siriusfreak's
  recount). The verdicts do not change.
- **The freeze proves no later edits, not the order of writing.** The plan commit (6661b601)
  shows the plan was not edited after scoring. The scorer first appears in the result commit,
  about 8.5 minutes later. So the commits cannot show that the plan was written before the code.
- The first gap is a coarse summary of content. Pulse spectra, click count and the full rhythm
  are not used, because they are not known when the onset begins.
- **Independence and attachment.** Matching is relative to the wearer's last coda, not its
  repertoire. May 2018 gives separate encounters from 2014–2016, but in the same population, so
  individuals may recur. Wearer credit rests on the source teams' `Focal` labels, and tag
  attachment over each interval was not screened separately.

## Next test

Detecting a match-contrast effect of 1.5× with about 80% power needs roughly six to seven times
the S19A data. That figure comes from the jackknife standard error of the log ratio (0.37) and is
approximate. Use a larger annotated tag collection with the same frozen model, a lag-mirrored
placebo and true coda types, and pool it only with an equal-weight date rule.

## Reproduce

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/content_match.py --test
python3 -I experiments/content_match.py "$D"     # S04 part needs xlrd==2.0.2
```

The inputs are the same as for [T-865](../../experiments/README.md#t-865-lead-placebo-for-wearer-joining).
The run takes about 7 minutes. [Sources](../../SOURCES.md#s19a-retagged-deployment) ·
[Log](../../LOG.md) · [Rules](../../AGENTS.md)
