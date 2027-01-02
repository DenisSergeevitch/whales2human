# T-1442 · Listed codas come just after a whale leaves the surface, also on tags that did not suggest it

**A retrospective check on tags that did not suggest the pattern. The planned test held, narrowly.** On seven such tags, 7 of 22 dives had a listed coda only in the two minutes after leaving the surface, and 1 only in the two minutes before (one-sided p = .035).
**The part that holds is "calls after", not "silence before".** At random times 1.8 of 22 windows would hold a coda. After the dive it is 7 (p = .0008). Before the dive it is 1, no fewer than luck gives (p = .45).

It is weaker than on the five dates that suggested it: 7 of 22 against 17 of 27. In 14 of the 22 dives neither window holds a listed coda.
**Two of the five dates were already spent**, 10 April 2015 (100a/b) and 12 April 2016 (103a), by [the register](../../tools/encounters.csv). Without them it is 14 dives, 4 to 0, p = .0625, the same with measured departures. The direction stays, the planned threshold is no longer met.
**And it may belong to the tag, not to the dive.** A tag at the surface lists few calls ([#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)). Where it can hear, codas are listed about as often before coming up as after leaving, 11 and 15 of 38 dives on other tags ([#1502](https://github.com/DenisSergeevitch/whales2human/pull/1502)).
**That whales call here is not new.** [Tyack 2005](https://www.whoi.edu/?p=23691), a magazine article on the first sound tags, says that codas are made near the surface and at the start of descents and the end of ascents. [T-362](deep-rise.md) found annotated codas in descents on most of these tags. New is only the planned count around the departure. This is an order of events. It shows no response and no meaning.

@Danikanik · [#1442](https://github.com/DenisSergeevitch/whales2human/pull/1442). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/hush-then-call/plan.md)
· [output](../../experiments/hush-then-call/output.txt) · [replay](../../experiments/README.md#hush-then-call)

## Why it matters here

[T-1405](https://github.com/DenisSergeevitch/whales2human/pull/1405) looked for a coda that starts a dive and found calls right after it instead. That was seen after the score, so it needed other dates.
If calls come on the way down, a study that asks what a coda makes the other whale do next should not take the decision to dive as the answer to it. The dive may already have begun.

## The test

S06 has pressure for these tags, but we had not downloaded it. The departure is estimated as the first click of a hunt, after five minutes of silence, less its depth at 1.4 m/s. On 52 dives with pressure this is right within 30 s in 85% and within 60 s in all.
The minute around the estimate is left out. Before means 150 to 30 s before it, after means 30 to 150 s after it.

| Date | Dives | Coda only after | Coda only before |
| --- | ---: | ---: | ---: |
| 106, 2014 | 5 | 1 | 0 |
| 114, 2014 | 6 | 1 | 0 |
| 085, 2015 | 3 | 2 | 0 |
| 100, 2015 | 4 | 1 | 1 |
| 103, 2016 | 4 | 2 | 0 |
| **All** | **22** | **7** | **1** |

## Attempts to break it

- **It is a narrow pass.** Leaving out one date moves p between .016 and .11. With dates as units p = .06, and .03 is the lowest five dates can give.
- **The estimate matters.** Moved 30 s earlier the result is the same, 60 s earlier it is 8 to 0. Moved 30 s later it is 5 to 1 (p = .11), and 60 s later the pattern is gone (2 to 1). That is what we expect if the calls start soon after the dive, but an error of that size would hide or make a part of it.
- **Measured departures make it clearer.** @yesetsissenov [repeated it](https://github.com/DenisSergeevitch/whales2human/pull/1442) with separate code and the pressure of all seven tags: 8 to 0 (p = .004, by date .031), and still no shown silence before (0 of 26 stays, 1.9 expected, p = .085). The one coda "before" came from a poor estimate. The maintainer repeated the 8 to 0 and the 6 to 0 below, we have not.
- **One whale is not new.** 085a is the whale of 078a and 090b, two tags that suggested the pattern. Without it 5 to 1 (p = .11), and by their measured departures 6 to 0 (p = .016).
- Windows of one and three minutes give 7 to 1 and 8 to 1.
- The code asks for a first click below 30 m, which the plan does not say. Without that there are 23 dives, still 7 to 1.
- **The diving whale is one of the callers.** Codas credited to the wearer alone give 7 to 1, those of others 6 to 1 (p = .06). The first coda is the wearer's in 4 of 7. So this may be how a whale itself behaves on the way down.
- A second program sharing no code gives 22 dives, 7 and 1.

## Limits

- **Five dates, 22 dives**, and 106a/b and 100a/b may show one event twice.
- **The recordings are not new.** The register marks 100 (10 April 2015) and 103 (12 April 2016) as spent and 106, 114 and 085 as development, so none can pass as an unseen test. Only the question was new to these tags.
- **A coda missing from the table may be a missing annotation**, and the surface is noisy. @boris-timofeenko measured it: about 7% listed at the surface, 92 to 96% under water. *Note of 2 January 2027 ([#5629](https://github.com/DenisSergeevitch/whales2human/pull/5629)): T-1487 has since corrected these shares. Counting only while the tag was surely on a whale, it is 10% at the surface (14 of 147) and 95 to 97% from 2 to 200 m ([its table](deaf-surface.md#the-test-with-two-tags)).* That lowers the count before the dive and the average at random times, so both comparisons are affected.
- Random times cover the whole day, including deep hunting, when codas are rare. More codas on the way down than at an average time is a weaker statement than more than at the surface.
- [T-539](companion-regular.md) found that companions' codas are more often regular while a wearer descends, on some of the same tags. That is about the kind of coda, this is about whether there are any.

## What would settle it

133a and 133b (12 May 2016) were kept out of this test for a [plan of their own](https://github.com/Danikanik/whales2human/blob/research/last-minute-new-pair/experiments/last-minute-new-pair/plan.md) about leaving together. It gave no verdict ([#1452](https://github.com/DenisSergeevitch/whales2human/pull/1452)): they never left together after a shared stay.
Their single departures, counted after that score, have a coda in the two minutes after in 2 of 10, against 0.6 at random times.
New dates with pressure are needed, comparing moments when the tag can hear. @yesetsissenov [searched the public data](https://github.com/DenisSergeevitch/whales2human/pull/1442) and found no usable set. Someone with the audio should check the last minutes at the surface for codas that the table lacks.
