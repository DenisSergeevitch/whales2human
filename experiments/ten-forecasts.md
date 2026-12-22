# T-498 · Did any of ten forecasts survive its controls?

**None qualified.** Eight specific prediction rules missed their criteria.
Two had too little evidence to decide. A rule could improve average error
and still fail because a rotated cue worked as well or one encounter
supplied the apparent advantage.

[#498](https://github.com/DenisSergeevitch/whales2human/pull/498) · @Oyshoboy with OpenAI Codex · [shared rhythm](../theories/current/shared-rhythm.md)
and [dive intentions](../theories/current/dive-intention.md).
Ten parallel studies chose one forecast each and committed local plans
before scoring. This audit was assembled after seeing their results.
The question is whether any rule cleared its own comparisons and checks.
There was no preregistered joint test. All ten enter the table, including
the two that lacked support.

## Results and replay

A is the proposed caller and B the potential recipient. Follow each
question for the evidence, group breakdown, exclusions and misses.
Run each linked replay from the repository root with a fresh external
directory. Plans give the decision times, scores and stopping rules.
Lower error is better. Brier is squared probability error. Compare
numbers within rows only. Counts refer to evaluation windows and can
include repeated views of one outcome.

| What did A predict about B? | Test sample | History or context → with cue | Decision and decisive check | Materials |
|---|---|---|---|---|
| [1. Marked start within 2 s](../theories/failed/reply-onset.md) | 143/308 on 7 dates | .229277 → .223113 Brier | Retire. Rotated gap .221502 | [Plan](reply-onset/plan.md) · [Code](reply-onset/score.py) · [Replay](reply-onset/README.md) |
| [2. Return click count](../theories/failed/reply-length.md) | 67 turns on 7 dates | 2.921 → 2.902 clicks² | Retire. Repeating B scored 2.092 | [Plan](reply-length/plan.md) · [Code](reply-length/score.py) · [Replay](reply-length/README.md) |
| [3. Pace after click two](../theories/current/reply-tempo.md) | 3 turns on 1 date | 5.170 → 5.482 ms absolute error | Inconclusive. Needed 30 on 5 dates | [Plan](reply-tempo/plan.md) · [Code](reply-tempo/score.py) · [Replay](../theories/current/reply-tempo.md) |
| [4. Switch to a third rhythm](../theories/failed/rhythm-choice.md) | 24 cues on 4 dates | .497553 → .481664 bits | Inconclusive. Only one date had switches | [Plan](rhythm-choice/plan.md) · [Code](rhythm-choice/score.py) · [Replay](../theories/failed/rhythm-choice.md) |
| [5. Two skipped turns](../theories/failed/bout-exit.md) | 31/556 on 7 dates | .039042 → .040357 Brier | Retire. Worse on 6 dates | [Plan](bout-exit/plan.md) · [Code](bout-exit/score.py) · [Replay](../theories/failed/bout-exit.md) |
| [6. Regular train ending](search-pause/README.md) | 64/380 restart windows on 2 pairs | .127041 → .131101 Brier | Retire. Worse on both pairs | [Plan](search-pause/plan.md) · [Code](search-pause/score.py) · [Replay](search-pause/README.md) |
| [7. Buzz after joint search](../theories/failed/forage-start.md) | 115/1,223 on 2 pairs | .122728 → .125545 Brier | Retire. Only 9/129 boosted windows had starts | [Plan](forage-start/plan.md) · [Code](forage-start/score.py) · [Replay](forage-start/README.md) |
| [8. Sustained ascent](../theories/failed/ascent-start.md) | 20/268 minutes on 2 pairs | .092429 → .093535 Brier | Retire. Lost in all four directions | [Plan](ascent-start/plan.md) · [Code](ascent-start/score.py) · [Replay](../theories/failed/ascent-start.md) |
| [9. Three-minute stroke total](../theories/failed/stroke-effort.md) | 905 windows on 4 pairs | 23.36258 → 23.43420 strokes² | Retire. Only two pairs improved | [Plan](stroke-effort/plan.md) · [Code](stroke-effort/score.py) · [Replay](../theories/failed/stroke-effort.md) |
| [10. Signed turn over 5 s](../theories/failed/steering.md) | 39 windows on 3 dates | 5.124° → 5.176° absolute error | Retire. Zero turn scored 5.062° | [Plan](steering/plan.md) · [Code](steering/score.py) · [Replay](../theories/failed/steering.md) |

## Why two apparent gains deserve caution

* **Reply onset.** Giving more weight to A resembling B's latest opening
  than B's older one saved .006165 Brier points across dates. Cyclically
  moving A's opening gap among eligible windows within recording saved
  .007775. Four singleton groups could not move. Removing April 29, which
  had just one window, changed the original saving to −.000972. Neither
  the exact pairing nor a stable advantage across dates was established.
* **Rhythm choice.** All four rewards for forecasting a third rhythm came
  from three distinct B returns in one excerpt. The planned date deletion
  gave zero gain without March 2. Removing only that excerpt after scoring
  changed the gain from +.015889 to −.009767 bits. This explains the
  fragility. The original support requirement already failed.

## What these comparisons can tell us

Studies 1–5 and 10 reuse overlapping Dominica development dates from
[Sharma et al.](../SOURCES.md#s01-dominica-dialogues),
[Assayag et al.](../SOURCES.md#s19a-retagged-deployment) and
[Jacobs et al.](../SOURCES.md#s06-depth-and-posture).
Studies 6–8 reuse the same two July 2017 Norway pairs. Those pairs also
contribute to training for 9, tested on four 2019 pairs. See
[regular trains](../SOURCES.md#s299r-regular-search-trains),
[minute records](../SOURCES.md#s148m-norwegian-minute-records) and
[2019 tags](../SOURCES.md#s160w-norway-2019-paired-tags).
The replay checks arithmetic and source selection on reused material.
Some rules are fixed, some train on other groups and study 10 trains
on earlier movement within the same pair. None supplies fresh biological
confirmation. We neither add window counts nor pool scores across tasks.

Ten searches give a .005 threshold for a valid individual test at family
level .05. No study establishes such a result. Study 3 reports a nominal
two-sided sign calculation of 1 on a single date. It cannot measure
between-date variability. Shifts, deletions, alternative directions and
post-score diagnostics are challenges to the original rules, with no
new candidate selected from them. There is no combined p-value. Choosing
a favorable variant would require accounting for that additional search.

A marked start may be absent because coverage is incomplete. Conditioning
on an observed reply addresses its form only. Retrospective labels,
local role errors, shared movement, prey, uncertain clocks and echoes
remain plausible alternatives. No tag establishes hearing, causation
or translation. The failures concern these rules and samples only.

## Next decisive test

Repeat the opening comparison on new synchronized tag pairs with
independent source localization and continuous reviewed B audio. Freeze
the same two-second target and odds adjustment. Before scoring, require
measured direct arrival at B's tag before the forecast, no B onset
already underway, and verified follow-up. Include B's preceding movement
and both animals' depth alongside the original cycle predictors. Compare
against matched earlier A gaps within the same activity state. Require
improvement over both comparisons after omitting each encounter, with
enough exchanges per encounter to move the cue. Keep missing coverage
separate from verified nonreturns.
