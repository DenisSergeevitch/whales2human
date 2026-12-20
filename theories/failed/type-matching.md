# T-317 · Does B copy the coda type it has just heard from A?

[T-317 · #317](https://github.com/DenisSergeevitch/whales2human/pull/317) · @hege17 with Claude (Anthropic) · 2026-12-20 · exploratory on development, one transfer date

**No. Once B's own previous coda and the recent mix of everyone's codas are
known, the type of the coda A has just finished adds nothing.** On 582
development cases the held-out forecast of B's next expert coda type got
*worse* by 0.0086 bits per case (date mean), and worse on all four dates with
at least 20 cases. When B changed away from its own previous type (248 cases)
it landed on A's latest type 31 times. The baseline, which never sees A's latest
coda as such, expected 31.45. The fastest replies, where copying should be
strongest, matched slightly *less* than expected.

[Plan, frozen before outcomes](../../experiments/type-matching-plan.md) ·
[analysis](../../experiments/type_matching.py) ·
[separate recount](../../experiments/type_matching_check.py) ·
[how to repeat](../../experiments/README.md#t-317-type-matching) ·
source [S19A](../../SOURCES.md#s19a-retagged-deployment)

## Why this test

Sperm whales in a group often produce the same coda type in quick succession.
Two explanations predict that:

- **Copying.** B answers with the type it has just heard.
- **Shared state.** Both animals are using the same part of the repertoire at
  that moment, and each tends to repeat itself. A's latest coda is then just
  one sample of a state that B's own previous coda and the recent mix already
  reveal.

Only copying predicts that A's *latest* coda carries information beyond B's own
previous coda and the recent mix (which includes A's latest coda), that it beats
A's previous coda, and that it beats a random A coda taken from a minute or more
away. The related open [#252](https://github.com/DenisSergeevitch/whales2human/pull/252)
asked a similar question with click-count classes. This test uses the expert
rhythm labels of Assayag et al. (`1+1+3`, `5R1`, `4R2`, …), adds the recent-mix
baseline and decoy and older-cue controls, and scores a date outside S01. It is
an independent check on the same Dominica recordings, not new encounters.

## The test

- **Sequence.** B calls (`P_B`), another role A finishes a coda (`C_A`), then B
  starts `X_B`. `C_A` is the latest-ending other-role coda that ends at least
  0.5 s before `X_B` and at most 10 s before. It starts after `P_B` starts.
  `X_B − P_B` ≤ 30 s. A's previous coda `P_A` must exist.
- **Abstain** if any coda starts in the 0.5 s before `X_B`, on a possible duplicate
  view, on a disputed role-1 credit across tags (109 flagged rows), or when a coda
  is outside 3–12 clicks or gaps 0.02–1.5 s.
- **Forecast.** Conditional logit over the type labels: training-date
  frequency, `[k = type(P_B)]`, log share of `k` among all roles' codas in the
  previous 120 s, and the same over B's codas. The cue model adds
  `[k = type(C_A)]`. Leave one development date out; log loss in bits; dates
  weighted equally.
- **Roles** are local annotation labels in one recording segment. They are not
  identified animals.

## Results on the development dates

All 2,423 codas on the seven development tags are accounted for: 582 retained;
excluded at the first failing rule 137 (ineligible), 305 (no `P_B` within 30 s),
1,169 (no qualifying cue after `P_B`), 157 (a start inside the margin),
1 (duplicate view), 69 (no `P_A`), 3 (disputed credit).

| Date | Cases | B matched A | Baseline expected | Gain, bits |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 12 | 0 | 0.58 | +0.00055 |
| 2014-04-24 | 11 | 11 | 10.02 | −0.00264 |
| 2014-04-29 | 7 | 3 | 1.41 | −0.01520 |
| 2015-03-02 | 358 | 172 | 191.51 | −0.02432 |
| 2015-03-19 | 44 | 29 | 28.25 | −0.00061 |
| 2015-03-26 | 98 | 78 | 72.60 | −0.00784 |
| 2015-03-31 | 52 | 41 | 36.71 | −0.00999 |
| **All** | **582** | **334** | **341.09** | date mean **−0.00858** |

| Check (planned) | Requirement | Observed |
| --- | --- | --- |
| Date-mean gain | ≥ +0.01 bits (≤ 0 refutes) | **−0.00858** |
| Positive dates with ≥ 20 cases | ≥ 3 | 0 of 4 |
| Real cue vs 200 decoy A codas ≥ 60 s away (446 cases) | above 95% | −0.05576 vs median +0.02284; above 3.0% |
| Real cue vs A's previous coda | real > older | −0.00858 vs −0.00286 |
| Sign-flip p over 7 dates (one-sided) | — | 0.992 |
| Bootstrap over dates, 95% | — | −0.01498 to −0.00291 |
| Without 2015-03-02 | — | −0.00596 |
| Future placebo, 529 cases (secondary) | — | placebo −0.00713, real −0.01698 |

**Verdict: refuted on development** by the planned first condition. Fitted on
all development cases, the weight on A's latest type is −0.025, against +1.96
on B's own previous type and +0.59 on B's recent mix.

**Where the matching comes from.** B matched A in 303 of the 334 cases where B's
previous coda already had A's type, and in 31 of 248 where it did not. Most
apparent matching is B repeating itself while A uses the same type.

**Reply latency.** Copying predicts the strongest effect for quick replies.

| `X_B` start − `C_A` end | Matched / cases | Baseline expected | Gain |
| --- | ---: | ---: | ---: |
| 0.5–2 s | 110 / 186 | 116.68 | −0.03676 |
| 2–5 s | 211 / 371 | 211.97 | −0.00804 |
| 5–10 s | 13 / 25 | 12.45 | −0.01320 |

**Counterexamples** (2015-03-02, rows `P_B`, `P_A`, `C_A`, `X_B`, header is row 1).
In `sw061b00` rows 1124, 1122, 1125, 1126, B gave `4R2`, A gave `1+1+3`, and
2.96 s later B gave `4R2` again. The cue model lowered the probability of what
happened by 0.24. The same pattern recurs at rows 1128/1125/1129/1131 and
676/675/677/678 (0.82 s reply). The cue helped most at 659/658/660/662, where B
switched from `4R2` to A's `1+1+3` (+0.18). `--details` prints these.

**Secondary type, click count.** Also refuted: date mean −0.00938 bits,
0 of 4 large dates positive, decoy rank 22.5%, older cue −0.00536. This agrees
in sign with #252.

## Transfer and sensitivity (model frozen on development)

- **sw103a, 12 April 2016** (not in S01). 134 codas, 23 retained. B matched A 8
  times. Gain −0.00362 bits (expert types) and −0.04264 (click count). Only five
  cases had a decoy. One date, one encounter.
- **Six spent S01 dates** (sensitivity only, F04): 144 cases, gain −0.00061 bits;
  positive on 100, 133 and 134 by at most +0.0016, negative on 091, 097 and 115.
  Click count −0.00988.

## Checks

- A separately written recount (`type_matching_check.py`, no shared code) rebuilt
  the same 582 development and 23 transfer cases with identical per-date matched
  counts and the 303/334 and 31/248 split.
- The 838 `sw061b` rows whose `REC` is `sw061b00` share one monotone clock
  (14,572–25,087 s). None of the other 432 `sw061b` rows has an identical twin in
  that group, so the grouping neither mixes clocks nor double counts.
- The first run stopped on a row with more than 40 gap columns before printing
  any score. The fix only reads the available columns.

## Limits

- Roles are labels, not animals; a role may pool whales. The 0.5 s margin does not
  show that B heard A. Annotation is partial, so `P_B` may not be B's true
  previous coda.
- One date (2015-03-02) supplies 62% of the cases, and the clan's dominant
  `1+1+3` makes many types predictable from repetition alone.
- The expert labels were assigned by the source team. If their classification
  used neighbouring codas, the test would be biased toward matching, which was
  not seen.
- A small copying effect on switches is not excluded: when B left its own type,
  the cue model's expected matches rose from 31.45 to 37.39 while 31 happened,
  and the held-out gain on those 248 cases was +0.00446 bits. That is below the
  planned threshold and comes after the main verdict.
- The [S05](../../SOURCES.md#s05-birth-encounter) birth encounter could not be
  downloaded from this workspace, so the second planned transfer is missing.

## Next decisive test

Score the frozen rule on new encounters with independently localized callers
(for example other CETI 2023 days), restricted to cases where B's previous type
differs from A's latest type, since only there can copying and self-repetition
disagree.
