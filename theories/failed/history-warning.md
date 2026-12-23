# T02 · What happens after an unusual opening?

**Retire the whole-history warning.** On seven previously studied days
the next returning voice departed from its usual opening 15/54 times
after an unusual opening (27.8%) and 38/139 after an ordinary one (27.3%).
Adding a warning made forecasts worse on average, even after dropping
any one date. Most apparent matches were underway before the cue.

@mansurkadimov with OpenAI Codex · 22 December 2026 · [#1305](https://github.com/DenisSergeevitch/whales2human/pull/1305)
· [Earlier tests](mismatch-risk.md) · [Plan before scoring](https://github.com/mansurkadimov/whales2human/blob/9881a8857a81feac2fb42dcb2bb38db3173daffd/experiments/mismatch-risk/history-plan.md)
· [Replay](../../experiments/README.md#opening-mismatch-risk).
Codex chose the rule, scored it and independently reconstructed S01.
All dates were previously examined. This is exploratory.

## Was the second voice already changing?

In the Dominica Sperm Whale Project dialogues annotated by
[Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues),
take the previous opening P of role B, then A's opening, then B again.
At A's third click compare the first two intervals to A's usual ones.
Compute a separate median and spread for each gap using every eligible
earlier opening of that role in this excerpt. Require three per role.
Flag either gap at least 1.25-fold off its median and at least two
median absolute deviations away, all on log scale. Use B's own history
to score its next opening. The largest qualifying log deviation sets
the sign, so a match need not involve the same interval or duration.

Of 15 joint departures, 13 had the same sign. **In 11 of those 13,
B's previous opening already had that sign** against its own older
history. All 11 were on March 2. Overall P was unusual in 16/52
warned and 34/130 ordinary cases with enough older history.

- A possible new match on March 19, sw078a001_688 lines 1298–1300.
  B opened at 116 and 132 ms. A then opened at 295 and 266 ms against
  typical gaps of 110 and 120. B followed with 295 and 296 against
  115 and 124. Only three prior A openings informed this forecast.
- An apparent match on March 2, sw061b003 lines 590–592. B was
  already fast at 287 and 280 ms. After A's 248 and 228, B opened
  at 287 and 266. Both flagged despite little change in B.
- A false alarm in sw061b001_124 lines 47–49. A shortened to 35 and
  45 ms. B stayed within its usual range at 282 and 313.

[After seeing the signs](https://github.com/mansurkadimov/whales2human/blob/5966aaa9257a6743c5d8f546e1f8fc9784d1b9be/experiments/mismatch-risk/history-control.md)
we kept only ordinary P with three older openings. B then departed
3/36 vs 11/96. Two signs matched, against 3.08 expected rotating
signed warnings within these excerpts and ordered roles. Only one
of those two matches could change under rotation. Without March 2
the rates were 2/13 vs 4/41 and two matched vs 1.83 expected.
These small groups cannot distinguish a reaction from a shared
change of call type or a local trend.

## Prediction error

Use the [frozen comparison](../../experiments/mismatch-risk/history-plan.md)
with 25 neighbors on other development days selected by both roles'
history, P's deviations, timing and recent activity. Move the probability
10% toward A's binary warning. Lower Brier loss is better. Shift uses
the preceding scored warning cyclically within excerpt and ordered roles.
Mean shift averages losses over all offsets including identity. Groups
of one stay fixed. Rows can share calls. Weight dates equally for losses,
pool turns for counts. A dash means no scored cases.

| Day | B unusual after warning | After ordinary A | History | With warning | Shift | Mean shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1/4 | 3/6 | .248011 | .259556 | .281556 | .267333 |
| Apr 24 | — | 0/8 | .006344 | .005139 | .005139 | .005139 |
| Apr 29 | — | 1/1 | .231824 | .284444 | .284444 | .284444 |
| 2015-03-02 | 13/39 | 24/82 | .240372 | .235142 | .236905 | .238807 |
| Mar 19 | 1/6 | 4/15 | .157685 | .165661 | .165344 | .164664 |
| Mar 26 | 0/2 | 4/18 | .131893 | .138833 | .138500 | .138667 |
| Mar 31 | 0/3 | 2/9 | .103109 | .110463 | .109907 | .109907 |
| **Development** | **15/54** | **38/139** | **.159891** | **.171320** | **.174542** | **.172709** |
| 2015-04-01 | 0/1 | 1/20 | .154484 | .134339 | .133069 | .133704 |
| Apr 10 | 2/4 | 0/15 | .134864 | .114854 | .115906 | .115380 |
| 2016-05-13 | 0/2 | — | .104938 | .145000 | .145000 | .145000 |
| **Later S01** | **2/7** | **1/35** | **.131429** | **.131397** | **.131325** | **.131361** |
| S19A 2016-04-12 | — | 0/2 | .061043 | .049444 | .049444 | .049444 |
| S04 2018-05-20 | 3/8 | 2/21 | .168346 | .154406 | .150038 | .158186 |
| May 23 | 1/3 | 2/18 | .145209 | .134762 | .144921 | .141190 |
| **May** | **4/11** | **4/39** | **.156777** | **.144584** | **.147479** | **.149688** |
| May focal B only | 2/7 | 1/17 | .155582 | .140754 | .150451 | .145352 |

Five development dates had both kinds of A. The gain was −.011429
against a +.005 target, −.013508 to −.004592 deleting each day
and refitting. April 29 gets full day weight with only one case.
Rotations preserve some bout differences and break local ordering.

Fit on all seven for the remaining panels. Later S01 had no scored
returns on 2015-04-07 or 2016-04-24 and 05-12. Both joint departures
were opposite in sign and shared a call (sw100b003 lines 3114–3117).
Ordinary P left 0/3 vs 0/30. [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
had no scored warnings. [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
favored the warning on two days. Ordinary P gave 3/8 vs 2/33 with
two matches vs 1.125 expected, focal B only 2/6 vs 1/16. Nonfocal
labels may pool animals even when B is focal. Eleven warnings across
two dates fall below the primary support requirements. Keep this
as a lead for independent data.

## Coverage

Use the [original tags](../../experiments/mismatch-risk/plan.md) and
[additional selections](../../experiments/mismatch-risk/transfer-plan.md)
with no duplicate views. For May omit the same ten sheets (359 rows).
Counts below use development, later S01, sw103a and May in that order.

| Panel | Marks | Starts | Excerpts scored / available | Groups / singletons | Issued | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 13969 | 2490 | 27/103 | 60/25 | 400 | 193 |
| Later | 2773 | 475 | 8/36 | 18/4 | 64 | 42 |
| sw103a | 659 | 134 | 1/14 | 1/0 | 8 | 2 |
| May | 2243 | 399 | 8/17 | 14/6 | 83 | 50 |

Exclusions in order of first start, roles, short prefix, spacing,
intervening start, competing mark and short history were
103/850/60/591/297/46/143, 36/159/17/95/44/14/46,
14/50/2/30/8/3/19 and 17/153/5/75/29/3/34.
Truncating every prefix at A3 exposed a bookkeeping error.
P3 after A3 now counts as short instead of bad spacing.
All issued forecasts, outcomes and losses were unchanged.

| Panel and A | End | Late | Early | Other role | Incomplete | Contested | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development warned | 1 | 7 | 8 | 45 | 0 | 4 | 54 |
| Ordinary | 10 | 28 | 14 | 86 | 1 | 3 | 139 |
| Later warned | 1 | 1 | 1 | 0 | 0 | 0 | 7 |
| Ordinary | 4 | 5 | 2 | 7 | 0 | 1 | 35 |
| sw103a warned | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| Ordinary | 1 | 2 | 0 | 2 | 0 | 0 | 2 |
| May warned | 2 | 0 | 0 | 6 | 0 | 0 | 11 |
| Ordinary | 0 | 7 | 1 | 17 | 0 | 0 | 39 |

Score only if B starts next, 100 ms or more after A3 and within
5 s of A1, with three clean marks in 1 s. This selection may hide
differences in who returns. Missing follow-up says nothing about
silence. Retrospective local labels and a 2 ms collision check cannot
exclude echoes, prove identity, establish arrival at B or date the
decision to start. Seek independently localized pairs with a stable
prior B, verified arrival before B begins, and similar recent activity
on new days. Track B's movement and the chance of returning separately.
