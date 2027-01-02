# Plan: what do animals that take turns, and animals that call together, look like in our own timing measures?

Written on 24 December 2026, before the score. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

Sperm whales talk in *codas*, short patterns of clicks. Off Dominica a tagged whale starts a coda about **2.5 times** as often in the second after another whale starts one ([T-737](../../theories/current/wearer-join.md)). Starts within 0.15 s of each other are **2.4 times** as common as chance ([T-2357](../../theories/failed/answering-alone.md)). After another whale's coda *ends*, it starts fewer codas for two seconds, **0.78** of the usual ([T-1402](../../theories/current/pause-summary.md)).

**Do such numbers look like animals that answer each other, or like animals that call together?** Nobody can say, because these measures have never been run on callers whose way of calling is known. We run them on six such sets, and only then put the published whale numbers beside them.

- **In turn:** one calls, the other waits and then answers.
- **Together:** all call at once, set off by each other or by the same thing.

## Closest results, and what is new

- [T-1419](../../theories/current/human-control.md): our test of *when* a listener calls next notices people in meetings. It says that calls depend on each other, not in which way. [T-2374](https://github.com/DenisSergeevitch/whales2human/pull/2374) and [T-2406](https://github.com/DenisSergeevitch/whales2human/pull/2406) ran movement tests on people and meerkats. [T-1288](../../theories/failed/turn-speed.md) and [#2385](https://github.com/DenisSergeevitch/whales2human/pull/2385) concern another measure, the speed of a change of voice.
- T-2357 and [T-865](../../theories/current/lead-placebo.md) compared whales with *made-up* whales only.
- **New:** real callers of both kinds, one of them the same people in the same rooms: they *talk* in turns and *laugh* together.

No new whale score is made. The whale numbers are the published ones.

## Data

All open, none copied here. SHA-256 in [input.sha256](input.sha256). Only times and a number for the caller are used.

| Set | Known to call | Independent groups | Source |
| --- | --- | ---: | --- |
| **Marmosets apart**: two monkeys that hear but do not see each other | in turn | 16 pairs, no monkey twice | Dryad [10.5061/dryad.9ghx3ffpx](https://doi.org/10.5061/dryad.9ghx3ffpx), Zenodo 11505713, CC0, with [the paper of 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11334984) |
| **Marmosets in one cage**, a recorder on each | in turn | 10 pairs | Landman et al. 2020, [10.17605/OSF.IO/PSWQD](https://doi.org/10.17605/OSF.IO/PSWQD), MIT |
| **People talking** in meetings of four | in turn | 35 groups, nobody twice | [AMI Meeting Corpus](../../SOURCES.md#sami-human-meetings) 1.6.2, CC BY 4.0 |
| **People laughing**, the same 35 groups | together | 35 groups | the same |
| **Bushcrickets** (*Mecopoda elongata*), four males | together | 13 choruses, some males in two | Dryad [10.5061/dryad.q824f](https://doi.org/10.5061/dryad.q824f), Zenodo 4986196, CC0 |
| **Tree frogs** (*Hyla japonica*), three males | a chorus in which each calls *between* the others | 4 trios | [10.6084/m9.figshare.c.4886823](https://doi.org/10.6084/m9.figshare.c.4886823), CC BY 4.0 |

Details needed to reach the same counts ([readers.py](readers.py), [counts.txt](counts.txt)):

- *Marmosets apart:* version 2 of the call lists (11,450 calls in 107 sessions, the size of the authors' own table), frames divided by 41.3302. A session needs 10 calls from both. Sessions are taken in the order of the smaller call number, largest first, skipping any with a monkey already used.
- *Marmosets in one cage:* condition "together", all call types, calls of other cages ignored. The recordings were joined end to end by the authors, at places not marked.
- *People:* groups ES, IS and TS. Words less than 0.5 s apart are one call, as in T-1419. Laughs: the entries of type "laugh", joined in the same way. 4,556 laughs carry no length and usually no time of their own. They are left out.
- *Bushcrickets:* the archive lists each male's chirp periods and his delay behind the first male of each joint chirp. Together they give every start. A chorus counts if the two tables agree within 5 ms on every chirp: 13 of 18. In the one chorus with listed positions the rebuilt starts are right to 0.4 ms. The authors list only stretches in which all four males chirp. Chirp length: their median, 0.262 s.
- *Tree frogs:* the archive lists starts only. We assume a length of 0.1 s.

**Seen before this plan:** counts, call lengths and the gaps between one animal's own calls. Published and known to us: 35% of laughs in this corpus overlap another laugh, against about 8% of speech in a similar one; the bushcrickets' delays (about 70 ms); frogs calling in alternation; T-1419 on the same meetings. So the kinds are not a guess. **Not seen:** any of the three measures on any set.

## From their seconds to whale seconds

Whales' windows are 0.15, 1 and 2 s. A bushcricket is faster and a marmoset slower. **All times of a set are multiplied by one number, so that its median call lasts as long as the median coda, 1.008 s.** Nothing else in the programs changes. By this rule two marmosets apart start a call every 5.7 whale seconds, people talking every 5.7, bushcrickets every 7.2, whales every 4.5. Laughs are rarer, every 57.

## Measures, unchanged

The programs are imported, not rewritten. The animal with most calls in a group plays the *wearer*, the others are the *other whales*. A group is cut at its 200th call by that animal (whales: 2 to 378 per date).

1. **Join:** T-737's hazard ratio, a start in the second after another animal's start, at equal time since the animal's own last call.
2. **Near, before, after:** T-2357's counts against slides of 2 to 10 s: another's start within 0.15 s, 0.15 to 1 s before, 0.15 to 1 s after.
3. **Pause:** the hazard ratio of [T-465](../../theories/current/own-cycle.md), the first row of T-1402's own rhythm: a start in the two seconds after another's end.

Ranges: groups drawn 1,000 times with replacement (for the two models with one Newton step each).

## The rule

A set is named by three 98% ranges:

| Name | join | before | near |
| --- | --- | --- | --- |
| **together** | above 1 | above 1 | above 1 |
| **quick answers** | above 1 | above 1 | not above 1 |
| **in turn** | below 1 | below 1 | not above 1 |
| **no sign** | anything else | | |

*Before* is there because *join* alone is fooled by busy minutes (below). The pause does not vote. Whether it can is a question of its own.

**What we expect**

| Set | join and before | near | pause |
| --- | --- | --- | --- |
| Marmosets apart, people talking | below 1 | below 1 | above 1: the answer comes after the end |
| Marmosets in one cage | below 1 | below 1 or 1 | above 1 |
| People laughing | above 1 | above 1 | no opinion |
| Bushcrickets | above 1 | far above 1 | below 1 |
| Tree frogs | below 1 | below 1 | above 1 |

**Can the measures tell the kinds apart?**

- **Yes** if both together sets are named *together*, at least two of the three turn-taking sets *in turn* and none *together*, and at most 5% of the stranger runs (below) get any name.
- **No** if a turn-taking set is named *together* or a together set *in turn*.
- **Partly** otherwise.

Only with *yes* do we say what the whales' timing resembles. With *no* the page says that the measures cannot tell.

**Is the pause a sign of taking turns?** Yes if it is below 1 (95%) in all three turn-taking sets and in no together set. **No if it is above 1 in any turn-taking set, or below 1 in any together set.** Otherwise undecided.

The four frog trios are too few for a range. They are shown one by one and do not vote.

## Can the rule work? Made-up whales

Made-up whales with the real clusters, active times, gaps and coda lengths of S19A ([worlds.txt](worlds.txt), fresh seeds, after the rule was set on 60 other worlds of each kind). p is the chance that a call draws a reaction.

| Made-up whales | Worlds | Named right | Named wrong | join | near | pause |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| no link | 200 | 97.5% (no sign) | 2.5% | 0.98 | 1.02 | 1.00 |
| no link, but shared busy minutes | 200 | 98% (no sign) | 2% | 1.20 | 1.03 | 1.25 |
| answers after an end, 7 of 10 wait, p 0.1 | 100 | 96% | 0 | 0.41 | 0.35 | 1.47 |
| the same, p 0.2 | 100 | 92% | 0 | 0.43 | 0.35 | 1.70 |
| quick answers to a start, not under 0.15 s, p 0.1 | 100 | 98% | 0 | 1.57 | 1.00 | 0.93 |
| the same, p 0.2 | 100 | 96% | 4% | 2.18 | 1.05 | 0.90 |
| starts drawn together, p 0.1 | 100 | **59%** | 0 | 1.56 | 1.78 | 0.93 |
| the same, p 0.2 | 100 | 94% | 0 | 2.24 | 2.32 | 0.87 |

The rule is safe and mostly sensitive. A weak pull to call together (p 0.1) goes unnamed in 41 of 100. A near ratio as high as the whales' 2.40 belongs to about p 0.2, where the rule works.

A first rule without *before*, with 95% ranges, named 22 of 60 busy worlds and was dropped. With busy minutes the *pause* is above 1 without any link, so that number needs care.

**Real strangers:** the animal of one group beside the others of another group, 40 random pairings for each set except the frogs. Every animal keeps its own rhythm and nothing links them.

## Planned side checks, no vote

- All times halved and doubled once more, and scaled by the median gap between own starts instead of the call length.
- *After*, the mirror in time: starts of others after the animal's own. If animals join or answer both ways it should look like *before*.

## What this cannot show

- A name describes timing. Frogs that call between each other and people who talk can get the same name. *Together* does not say whether animals copy, share a cue or keep a beat, and *in turn* is not a conversation.
- One rule for time cannot be right for every animal. The side checks show how much hangs on it.
- Whales miss codas and callers that these sets do not miss. T-2357 found the near starts on the tags of 2014 to 2016 only.
- Nothing here is new evidence about whales. No progress check moves.

## Replay

```sh
python3 -I experiments/known-callers/score.py INPUTS --test
python3 -I experiments/known-callers/score.py INPUTS --counts
python3 -I experiments/known-callers/score.py INPUTS --worlds together:0.1 --n 100 --first 1000
python3 -I experiments/known-callers/score.py INPUTS --score
```

## Notes added after scoring

- **2026-12-24.** Two commands were added after the score: `posthoc.py INPUTS` (checks chosen after the score) and `check.py INPUTS` (a second count). The plan's rules are unchanged. `counts.txt` and `worlds.txt` were made before the score.
- **2026-12-24, a fault of the plan.** The strangers limit was set over all sets together. Pairings with a name gather in the two sets whose animals call rarely (6 of 40 for laughing, 2 of 40 for one cage). A limit for each set would have failed for laughing. The [result page](../../theories/current/known-callers.md) says what that changes.
- **2026-12-24, a goal that was missed and not stated.** While setting the rule we wanted at least 70% of worlds with a weak pull to call together (p 0.1) to be named. It was 59%, and we went on. The table above gives the 59% but did not say that a goal had been missed.
- **2026-12-24, after review.** `review-check.py` and `review-planted.py` come from the reviewing agent. `after-review.py` adds wrong labels to made-up whales that answer. The whales' *join* range 2.06 to 3.13 is a sensitivity range, not a 98% range, so the rule could not be applied to them in full. Of the 4,556 laughs left out, 4,384 have no length and 172 no time.
- **2026-12-24, a lucky draw.** The table gives quick answers at p 0.1 the right name in 98% of 100 worlds. That repeats exactly with the same seeds. With 160 fresh ones (`--worlds quick:0.1 --n 160 --first 5000`) it is 88%, with 3% named *together* and 9% unnamed. The other kinds were drawn again too, 100 worlds each: [worlds-fresh.txt](worlds-fresh.txt).
