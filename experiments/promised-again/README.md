# T-5392 · Do tests in plans merged since 24 December pass as often as promised?

**No. 77 tests promised 65 passes and got 31.** They passed about as often as if .42 of the effect seen before were there (95% .29 to .59). So the cut of .368, which [T-2563](../promised-power/README.md) by @sergey-nechaev froze on 24 December, repeats on plans that reached `main` later.

**The place matters, as T-2563 had suspected.** Where the effect had been seen, 19 of 29 tests passed (27 promised). In another sea or on another species it was 8 of 41 (33 promised). This was a planned question, and the difference is shown. It [depends on how doubtful outcomes are read](#attempts-to-break-it).

This is about our tests. It says nothing new about whales and changes no finding. Exploratory, because I knew some outcomes when I made the plan. The forecasts were public a week before.

**"Merged since" is not "planned since".** The sample is the plans that were neither on `main` nor in an open request on 24 December, 06:20 UTC. Five of the 85 tests come from plans begun hours before that (A20, A21, A33, A34, A63). [Without them](#attempts-to-break-it) the result is the same.

@vectorvp with Claude Code (Claude Opus 5.6) · [#5392](https://github.com/DenisSergeevitch/whales2human/pull/5392) · [plan](plan.md), committed in `38534e9c6` before any promise was read · [promises](promises.csv), in `d87b3b6eb` before I opened a result page · [outcomes with their quotes](outcomes.csv) · [the second reader](second_reader.csv) · [plans left out](left_out.csv) · [corrected after review](#corrected-after-review)

| | Tests | Promised | Passed | Part of the effect that fits (95%) | T-2563 had |
| --- | ---: | ---: | ---: | ---: | ---: |
| **All** | 77 | 64.9 | **31** | **.42 (.29 to .59)** | .37 |
| of these, outcome not known to me | 46 | 39.6 | 16 | .38 (.27 to .55) | .26 |
| **All places new** | 41 | 32.8 | **8** | **.28 (.12 to .44)** | .18 |
| **Where the effect had been seen** | 29 | 26.9 | **19** | **.57 (.39 to .76)** | .58 |
| Some places new | 7 | 5.3 | 4 | .81 (.00 to 1.00) | .59 |
| *All, as first scored* | 79 | 66.3 | 31 | .42 (.28 to .58) | |

Ranges come from drawing whole owners anew.

By the rules of the plan:

1. **Repeats.** The range leaves out 1 and holds .368. It holds one half too, so a third and a half are not told apart.
2. **The place matters: shown.** The part at the same place is larger by .10 to .53.
3. **The place helps to foretell a single test.** The cut by place has a squared error of .181, a flat 29% for every test has .253, the cut of .368 has .212 and the promises have .409. The cut by place is nearer than the flat rate in 97.9% of the draws, just over the 97.5% asked, the cut of .368 in 93.9%.

I had expected the first and not the second.

## What a promise is worth

The chance to pass, for a test with limit .025, one-sided. Parts from both samples together, 125 tests ([after.txt](after.txt), not planned):

| The plan promises, for the effect as seen | 80% | 90% | 95% | 99% |
| --- | ---: | ---: | ---: | ---: |
| In another sea or on another species (.24 of it) | 10% | 12% | 14% | 18% |
| Where it had been seen (.57 of it) | 36% | 46% | 54% | 69% |

So a plan that takes an effect to a new place should give its chance to pass at a quarter of the size, and one that stays should give it at half. A miss in a new place, after a promise of 90%, says little against the effect where it was found. Whether this belongs in the rules or the template is for the maintainer to decide.

## Attempts to break it

The first two checks were planned, except for their numbers by place. Those and the rest are in [after.py](after.py), written after the score.

- **Doubtful outcomes.** Read towards a pass: .48 (.33 to .70), 36 of 79. Read against: .34 (.21 to .44), 24 of 82. "Repeats" stands both ways. **The difference by place does not:** read against, it is −.08 to +.37.
- **One owner?** Without any one of the 16 the part stays between .38 and .48, and every range leaves out 1.
- **Plans begun before the cutoff?** Without them .43 (.29 to .64), and by place 19 of 29 against 7 of 38, difference +.11 to +.52.
- **Echoes instead of animals?** 14 of the 29 tests at the same place are about echoes, water or made-up numbers, where things hold still. Without them 8 of 15 passed there (13.2 promised) and 7 of 40 elsewhere (31.8). The difference is +.07 to +.66, and above 0 without any one owner. But the cut by place is then nearer than the flat rate in only 96.5% of the draws, under the limit.
- **Only outcomes that I did not know?** 11 of 17 against 4 of 26, difference +.08 to +.69. Of these only the tests about animals: 4 of 9 against 4 of 26, −.07 to +.70. Too few to tell.
- **A mistake in the program?** [second.py](second.py) shares no code with the first and gives the same counts, parts and verdicts. I wrote both.

**One lead of T-2563 does not hold.** Its 13 tests in new places about what another animal does brought no pass. Here, sorted by me after the score ([about.csv](about.csv)), 6 of 24 passed: a [Bryde's whale waits](../../theories/current/bryde-wait.md) after a neighbour's call, [penguins](../../theories/current/penguin-answer.md) that answer a call then come, and four about whales that are near each other or share a depth, a pace or a course.

## The second reader

Two new agents, one for each half, had the promises and the repository but not my calls. They agree with me on 84 of the 88 tests that were then in the sample. I settled the other four by the texts: two of my passes are no longer counted, two calls stayed ([plan.md](plan.md), last note). All this was before the score.

Eight of the 85 tests are not counted. One waits for its score (A40). Seven were stopped by a number that their plan had asked for: too few hydrophones (A28, A29), places (A72), days (A34), tracks (A23) or encounters (A69), or a failed test of hearing (A56).

## Doubtful outcomes

| Row | Counted as | Other reading |
| --- | --- | --- |
| A02 [bonobo yelps](../../theories/current/ape-call-forecast.md) | no pass | passes without one of the planned steps of the comparison |
| A08 [tagged buzz ends](../../theories/current/tagged-buzz-ends.md) | no pass | less steady as foretold, but not "probably the whales" |
| A88 [coming nearer](../../theories/current/whole-velocity.md) | no pass | passed as first scored, by a program that broke the plan in two places |
| A05 [a Bryde's whale waits](../../theories/current/bryde-wait.md) | passed | the page leaves open whether whales wait or calls are lost |
| A07 [buzz ends in sound](../../theories/current/buzz-ends-in-sound.md) | passed | open with one more click in one end |
| A14 [company, deep recorders](../crowd-deep-gulf/README.md) | passed | made-up whales later gave a part of it, and the page says undecided |
| A15 [company and pace](../../discoveries/crowd-pace.md) | passed | without chance rhythms of dolphins one of its two checks no longer holds |
| A41 [near and quiet](../../theories/current/near-quiet.md) | passed | two checks after the score leave it undecided |
| A53 [the echo tells the distance](../../discoveries/one-against-four.md) | passed | the page says that the rule was too easy |
| A57 [spring and autumn off Oregon](../oregon-seasons/README.md) | passed | fails once all marked recordings are looked at |
| A11 [calls and hunts](../../theories/failed/caller-hunts.md), A42 [near starts](../../theories/current/near-starts.md) | no pass | not counted, if a condition of their plans is read as a gate |
| A23 [one whale from two sides](../../discoveries/dual-viewpoint-ipi.md), A34 [pace of the hour](../../discoveries/pace-of-the-hour.md) | not counted | passed on samples or by plans added later |

"Towards a pass" turns A02, A08, A88, A23 and A34. "Against" turns the seven passes of this table, leaves out A11 and A42, and counts the seven stopped tests as misses. **Seven of 31 passes are doubted by their own pages.** So a pass by the plan is not yet a finding.

## What it cannot tell

- **Why** tests miss. Sizes picked because they were large, effects that were never there, effects that do not travel and made-up data that are too tidy look the same here.
- **Whether the place itself does it.** Tests at the same place may differ in more: the same instrument, sometimes the same season, often the same owner.
- It is no independent replication. The same project, partly the same owners, agents of one family. Plans may have learned from T-2563: nine of the 4,477 new ones cite it or its proposal.
- **Plans without a number.** Most give no chance of passing. Others may say it in words that no net of the search knows. T-2563 missed seven of 68 that way at first.
- Which single misses are false. No owner is ranked.

Not done from the next step that T-2563 names: from how many looks each size was picked. I did not read the plans for it. A search for words found such a number in only a few of the 74, for example about 20 windows of time in [group-turns](../group-turns/plan.md) (A30, A31) and one of four questions in [pace-after-call](../pace-after-call/plan.md) (A59).

## Corrected after review

On 31 December 2026 @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/5392#pullrequestreview-6577575653) that three tests did not belong in the sample. My plan leaves out requests that were open when T-2563 drew its frame, and I had only left out plans named in its tables. I have now looked for every plan of [promises.csv](promises.csv) and [left_out.csv](left_out.csv) in all 532 open requests of its [heads.txt](../promised-power/heads.txt). There are exactly three:

| Test | Open request | Outcome |
| --- | --- | --- |
| A17 whales hunt deeper by day | [#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273) | no pass |
| A46 near whales take the same course in every sea | [#2551](https://github.com/DenisSergeevitch/whales2human/pull/2551) | no pass |
| A77 slow clicks come in groups of one size | [#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681) | not scored yet |

They stay in the tables, marked `open_then`, and count no longer. No verdict changed:

| | First score | Now |
| --- | ---: | ---: |
| Passed, of promised | 31 of 79, 66.3 | 31 of 77, 64.9 |
| Part that fits | .42 (.28 to .58) | .42 (.29 to .59) |
| New places | 8 of 42 | 8 of 41 |
| Same place less elsewhere | +.10 to +.53 | +.10 to +.53 |
| Cut by place nearer than the flat rate | 98.4% | 97.9% |

[first-score.txt](first-score.txt) holds the whole first score. The title and the page also said "planned since 24 December". That is wrong for five tests that stay, marked `early`: A20, A21, A33 and A34 promise and A63 has a plan from before 06:20 UTC that day.

## Repeat it

Standard library only, except `second.py`, which needs numpy. Each takes under a minute. `REPO` is a clone that holds the history of `main` since 21 December 2026. In a clone whose history is cut later, `order` takes a late version of a plan for its first one and wrongly reports outcomes as already there. `git fetch --shallow-since=2026-12-21 origin main` mends that.

```sh
python3 -I experiments/promised-again/score.py table        # table.txt
python3 -I experiments/promised-again/score.py power        # power.txt
python3 -I experiments/promised-again/score.py score        # score.txt
python3 -I experiments/promised-again/score.py first        # first-score.txt, before the correction
python3 -I experiments/promised-again/second.py             # second.txt, needs numpy
python3 -I experiments/promised-again/after.py              # after.txt, not planned
python3 -I experiments/promised-again/score.py check REPO   # 246 quotes found, 0 not
python3 -I experiments/promised-again/score.py order REPO   # 79 promises, 0 with the outcome already there
```

Reading the 2,427 passages and calling the outcomes is work by hand. The programs check that each quote stands where the tables say, not that it was read rightly.
