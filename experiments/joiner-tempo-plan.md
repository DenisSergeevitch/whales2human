# Plan: does a whale that joins after a pause match the coda it just heard?

Owner: @fatalbazuka, with Claude (Anthropic, Opus 5.6) running the bundled
`$autoresearch` loop. Frozen before any joining coda's duration was compared
with anything. **Exploratory**: the recordings are reused, including by our
own [T-473](https://github.com/DenisSergeevitch/whales2human/pull/473). Seen
before freezing: only the number of joining events per tag for pauses of 20,
30 and 60 s (79, 65 and 52 on development tags; 17, 17 and 13 on later tags).

## Question and closest work

[T-34](../theories/failed/rubato-following.md) and T-473 asked whether a
caller moves its *next* coda toward the one it just heard, and both required
a recent coda of its own. They therefore excluded whales that were just
starting. Those are the cases where a heard tempo has least competition from
the caller's own. [T-552](../theories/failed/before-joining.md) compared pulse
spacing before joining; T-737 and T-1068 asked how *often* whales join. We
found no test of the joining coda's duration in LOG.md or by searching pull
requests for "joiner", "reply" and "duration silence tempo".

## Definitions

- **Source.** Assayag et al. ([S19A](../SOURCES.md#s19a-retagged-deployment)),
  pinned checksum. Tags, `TsTo`, gaps, local role `Whale`, `guy_coda_type`.
- **Target b.** A coda of role B, type T (blank and `NOISE` types abstain).
- **Heard coda a.** The latest-ending type-T coda by any other role on the
  same tag, ending 0.5 to 10 s before b starts. Role A.
- **Joining.** No coda of role B ends in the 20 s before b starts.
  **Continuing.** At least one does.
- **Values.** L = log duration. y = L(b) − m, x = L(a) − m, where m is the mean
  L of all type-T codas on that tag that start more than 60 s from b (at least
  5 needed, else abstain). m uses later codas, so y ~ x is a retrospective
  contrast, not a forecast; score 3 is the forecast.
- **Duplicates.** Abstain if a and b have the same click count and every gap
  within 2 ms.

Prediction time is the start of b; a ended at least 0.5 s earlier on the tag
clock. Expected direction: positive slope, larger when joining.

## Strongest rival

A tempo shared by the group (depth, arousal, time in the bout) makes any two
nearby codas similar without anyone listening. It acts on joining and
continuing callers alike, so it predicts **equal** slopes. Copying by a caller
with no recent tempo of its own predicts a **larger** slope when joining.

## Scores

Slopes are ordinary least squares with an intercept, fitted separately.

1. **Primary: D = slope(joining) − slope(continuing).** 95% percentile
   interval from 4,000 date-cluster bootstrap draws, seed 20261222.
2. Slope(joining), same bootstrap.
3. **Forecast, joining only, leave one date out.** Baseline: training-date mean
   L for the type (all codas). Cue: baseline + c0 + c1 · (L(a) − baseline), with
   c0 and c1 fitted on the other dates' joining events; the baseline model also
   receives a fitted c0. Mean squared error averaged within date, then over dates.
4. **Unheard mirror, descriptive.** Among joining events where role A also makes
   a type-T coda starting between the start of b and 10 s after its end: mean
   |L(b) − L(a)| against mean |L(b) − L(a')|.

## Decision

- **Candidate:** lower bounds of scores 1 and 2 above 0, and forecast gain > 0.
- **Retire:** D ≤ 0.
- **Inconclusive:** anything else, or fewer than 60 joining events.

Development tags: 106a, 114b, 119b, 061b, 078a, 085a, 090b, one per date.
The same rule is then run once on 091b, 097a, 100b, 115b, 133b, 134a, 103a
(all previously used by others). With at most 17 events it can only be
inconclusive; it is reported for direction.

## Sensitivity, listed now, never used to rescue a verdict

Pause 30 s and 60 s; heard coda within 5 s; type 1+1+3 only; without 061b;
wearer only (B = 1) and others only.

## Known limits

Missing annotation is not silence: a "joining" whale may have called unmarked,
which blurs the two groups and biases D toward 0. Role labels are local and can
change animal between recording files. A tag hearing a coda does not show that
B heard it. If continuing callers also copy, their slope rises and D is
conservative. Nothing here can show causation or meaning.

## Synthetic check, run before scoring

Simulated copying replaces a joining caller's tempo with 70% of the heard one.
With shared drift alone D stays near 0. Copying raises it, but only slightly
when the shared drift is strong, because the drift already makes neighbours
alike. **The test can miss copying inside a strongly shared tempo.**

```text
shared drift 0.020 drift mean D -0.003, sd over panels 0.061, joining per panel 90
shared drift 0.020 copy  mean D +0.093, sd over panels 0.043, joining per panel 82
shared drift 0.005 drift mean D -0.005, sd over panels 0.078, joining per panel 90
shared drift 0.005 copy  mean D +0.468, sd over panels 0.077, joining per panel 83
```
