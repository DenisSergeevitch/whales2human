# Plan: does a partner's coda duration pull the listener's next coda?

Owner: @fatalbazuka, with Claude (Anthropic) running the bundled
`$autoresearch` loop. Frozen before any listener outcome (the duration
change of a listener's next coda) was computed. All recordings below have
been analysed by Sharma et al. ([S01](../SOURCES.md#s01-dominica-dialogues)),
Assayag et al. ([S19A](../SOURCES.md#s19a-retagged-deployment)) and many
earlier PRs, so the whole test is **exploratory**: a new comparison on
reused data, not a biological replication. Before freezing we looked only
at row counts per tag and role, coda-type frequencies, recording spans and
whether `Duration` matches the summed gaps (10 of 3,933 rows differ by
more than 0.1 ms). No duration of one whale was compared with another's.

## Why this question

Sharma et al. (2024) report that **rubato**, the gradual drift of coda
duration within a coda type, is "imitated across whales": codas from
different whales that overlap differ in duration by 0.099 s on average,
against 0.129 s for non-overlapping pairs of the same type (one-sided
permutation p = 0.0001, n = 908). Their null matches only the discrete
type. It does not hold the time in the bout fixed, and it does not ask
what the listener was already doing. Two whales that both follow a slow
common drift (time in the bout, depth, arousal, group tempo) would also
produce similar durations at the same moment. This repository has not
tested rubato copying (no page mentions rubato; [T-151](../theories/failed/duration-before-entry.md)
asked a different question, the length of a coda already starting, from
the partner's opening gaps).

## Prediction

- **Acoustic distinction.** Duration of the caller's last completed coda
  of the same type, relative to the listener's own previous coda of that
  type.
- **Caller A / listener B.** Two different local roles (`Whale`) in the same
  recording file (`REC`) of one tag view. Roles are local, so every pair
  stays inside one `REC`. We never use names.
- **Behaviour and horizon.** The duration of B's very next coda b1, when it
  has the same type as B's immediately preceding coda b0, started at most
  15 s after b0's start. Outcome y = d(b1) − d(b0) (seconds).
- **Prediction time.** The onset of b1 (TsTo). Every predictor must have
  finished at least 0.5 s earlier on the tag clock.
- **Cue.** a1 = the latest-ending coda of type T by any other role that
  starts at or after b0's start and ends ≤ start(b1) − 0.5 s. A is its role.
  xP = d(a1) − d(b0).
- **Expected direction.** Positive: B's next coda moves toward A's last one.
- **Strongest competing explanation: shared drift plus regression to the
  type mean.** Control cue a2 = the first coda of type T by the same role A
  that starts at or after end(b1) and no later than end(b1) + 15 s. B could
  not have heard it before starting b1. xF = d(a2) − d(b0). Shared drift
  predicts xF is at least as informative as xP (under a monotone common
  trend a2 lies further along it). Regression to the mean and stable
  individual differences between A and B affect xP and xF equally. A
  response predicts xP beats xF.
- **Eligibility.** Opportunities need b0, b1, a1 and a2. Abstain otherwise
  and count the reason. Type = `guy_coda_type` (blank or `noise`-like
  labels abstain). Duration d = sum of the first nClicks−1 stored gaps
  (at most 40). Exclude a1 if it has the same click count as b0 and every
  gap within 2 ms (a possible duplicate or echo), and likewise a2 versus
  b1; count these.
- **Listener history.** m = d(b0) minus the mean duration of B's up to three
  earlier type-T codas starting within 60 s before b0 in the same `REC`
  (0 if none), and z = d(b0) − μ_T, with μ_T the training-fold mean of type T.

## Views and split

One primary view per date, the same set used in
[T-189](../theories/failed/identity-reply.md):

- Development (7 dates): 106a (2014-04-16), 114b (04-24), 119b (04-29),
  061b (2015-03-02), 078a (03-19), 085a (03-26), 090b (03-31).
- Later (scored once after freezing the rule; these dates are spent for
  other questions per [the date rules](README.md#which-recordings-count),
  and Sharma et al. saw all of them, so this is a held-out check of the
  rule, not unseen biology): 091b, 097a, 100b (2015), 115b, 133b, 134a
  (2016), plus sw103a (2016-04-12) from S19A only.

Alternate views (106b, 119a, 078c, 090a, 091a, 100a, 133a) only for the
sensitivity listed below. They hear the same encounters and are never
added as extra evidence.

## Scores

1. **Joint slope contrast (primary).** Pooled ordinary least squares on
   development opportunities: y ~ 1 + m + z + xP + xF. Primary statistic
   Δβ = βP − βF. Uncertainty: date-cluster bootstrap (resample the seven
   dates with replacement, 4,000 draws, seed 20261221), 95% percentile
   interval. Report the per-date Δβ for dates with ≥ 15 opportunities.
2. **Forecast gain (secondary).** Leave-one-date-out on development.
   History: y ~ 1 + m + z. Cue: History + xP. Control: History + xF.
   Mean squared error averaged first within each date, then over dates.
   GainP = MSE(History) − MSE(Cue), GainF = MSE(History) − MSE(Control).
   The control is not a legal forecast; it measures how much of any gain
   the shared situation can explain.
3. **Reproduction of the published contrast.** Mean |d(b1) − d(a1)| versus
   mean |d(b1) − d(a2)| on the same opportunities, and βP alone in
   y ~ 1 + m + z + xP.

## Decision rule

- **Candidate response:** βP > 0 and Δβ > 0 with both bootstrap lower bounds
  above 0, Δβ > 0 on at least two thirds of dates with ≥ 15 opportunities,
  and GainP > max(0, GainF).
- **Retire (shared situation suffices):** Δβ ≤ 0, or GainP ≤ GainF.
- **Inconclusive:** anything else, including fewer than 60 development
  opportunities.

The same rule, unchanged, is then applied once to the later dates
(fitting the forecast on all development dates and scoring each later
date). A candidate needs the later check to pass as well.

## Pre-listed sensitivity (reported, never used to rescue a verdict)

Buffer 1.5 s instead of 0.5 s (allows ~1 km two-way propagation); window
8 s instead of 15 s; type 1+1+3 only; development without 061b (the
largest date); alternate views; wearer as listener only (B = role 1);
non-wearer listeners only.

## Revision 1 · control changed before any real outcome

Written after the synthetic self-check (`--self-check`) and before any
listener outcome on the real table was computed. With the control above
(A's first type-T coda *after* b1 ends), a simulation in which both
whales copy each other's last completed coda gave Δβ = −0.036: A's later
coda was itself a reply to b1, so the control absorbed the copying. A
time-reversed control is not neutral under mutual imitation.

New control: **a2 = the first type-T coda by role A that starts at or
after start(b1) and before end(b1)**, i.e. it overlaps b1. B cannot have
heard a2 before starting b1, and A cannot have heard b1's full duration
before starting a2. Everything else is unchanged. Under shared drift a2 is
*closer* in time to b1 than a1 (which ended ≥ 0.5 s before b1), so drift
still favours the control. On the synthetic check the revised contrast
gives Δβ = −0.168 for drift only, +0.429 for mutual copying and +0.375
for copying on top of drift (six fake tags each).

Known bias of the revised control: if a whale adjusts the rest of its coda
after hearing the other's first clicks, overlapping codas can converge
within the overlap. That would raise βF and bias the test **against** a
copying verdict. The overlap requirement also shrinks the sample and
selects dense chorusing, the very situation Sharma et al. used.

## Limits we know now

Role labels can be wrong and simultaneous tags can credit the same coda to
different roles. A recorder hearing a coda does not show that B heard it.
The tag clock is the wearer's; a non-wearer's true emission and hearing
times are unknown. Missing annotation is not silence: a2 may be absent
because a coda was not marked. None of this can show causation or meaning.

## Note added 2026-12-22, after maintainer review (frozen text above unchanged)

The sentence "This repository has not tested rubato copying" in *Why this
question* was wrong. [T-34](../theories/failed/rubato-following.md)
([PR #34](https://github.com/DenisSergeevitch/whales2human/pull/34)), opened
a day earlier, asks the same question on the same seven development dates:
does a listener's next same-length coda move toward a heard coda more than
toward an unheard coda of the same other role? T-34 was not yet on `main` when
this plan was frozen, and we missed it among the open pull requests. T-34 is based on S01, this test on S19A, which covers the
same tags and recordings, so the two are **not independent evidence**. The
plan, the code and the results are unchanged. What this test adds is stated
on the [result page](../theories/failed/rubato-pull.md#relation-to-t-34).

