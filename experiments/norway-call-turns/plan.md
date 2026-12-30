# Plan: after its own call, does a tagged male off Norway go down more than the moment foretells?

@sergekzhr with Claude Code (Claude Opus 5.6) · 28 December 2026 · public before anything that follows a call was read out

*Note of 29 December 2026: the data do not say who made these codas. Where this plan says "its own call" or "the caller", read it with the [note at the end](#note-of-29-december-2026-who-called-is-not-known). Everything between is unchanged.*

## The question

In the Gulf of Mexico more whales go down 6 to 18 minutes after a call than at other moments of the same hours ([T-4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) by @Tenischev). Three explanations are left. **The caller** itself dives, and its call marks that. **Another whale** that heard the call dives. Or **the moment** alone does it: whales call when they have come up, and whoever has come up soon goes down again.

This test separates the first from the third, on whales that had no part in the question so far: **tagged male sperm whales off Norway.** On a tag we see the depth of the whale all the time, call or no call.

| | |
| --- | --- |
| The sound | a coda marked on the tag, the first after half an hour without one |
| Moment of the forecast | the first full minute after its last click |
| Caller and whale that is forecast | the wearer is both, [as far as the marks tell](#what-it-cannot-show). No listener is tested |
| Behavior and time | the net way of the wearer from 6 to 18 minutes later |
| Compared with | moments without a call at which a tagged whale was at the same point of its dive |
| Unit | the day of tagging. Every day counts the same |
| Expected | the caller explanation asks for more sinking than after alike moments, the moment explanation for the same |
| Our bet | no difference |

**Closest result, shared encounters, and what would tell the explanations apart.** The closest is the plan [T-4413](https://github.com/DenisSergeevitch/whales2human/pull/4413) by @sergey-nechaev, which asks this of whales off Dominica and was not scored when we wrote this. We share no encounter with it or with T-4386: other whales, sea and years. The Norwegian tags have been used here for [many studies of hunting](../../theories/current/listener-summary.md), and their codas in [T-3863](../../theories/current/coda-resolution.md) for the clocks of one pair. We found no study of what these whales do after a coda. The caller explanation needs the wearer to sink more after its call than at alike moments without one.

**The rules are those of T-4413.** It says that a "yes" there would need other whales. So we did not choose windows, limits or matching for these data. What differs is listed under [changes](#what-differs-from-t-4413).

**What this can settle.** It passes no check of the progress bar for the listener. A "more" would be a first forecast of the caller from its call, by a rule fixed on other whales. A "no difference" takes away support from the caller explanation, within the [limits below](#what-could-this-study-detect).

## Data

One file: `Pipeline/experiment_clean.RData`, version 1, SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`, by Burslem, Miller and Isojunno, OSF, CC BY 4.0 ([S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)). Credit the 3S teams for tags and sound marks.

- **Calls:** the table of marked sounds, `label` = `CODA`: 324 marks on 20 tags. Left out: marks that the listeners first wrote down as `clang` or `trumpet` (`label_orig`, three marks). `coda?` stays in (three marks). Twelve marks lie after the last row of the minute table and cannot be used.
- **Depth:** the minute table: `depth_first`, `depth_min`, `depth_max`, one row a minute, 42 tags, 2005 to 2019. Two tags with codas (sw19_241b, sw19_250a) are not in it. sw19_255d is left out, its depth sensor failed ([known faults](../../tools/known-faults.md)).
- **Sonar:** in these studies a ship tested sonar, passed without it, or played sounds. A minute counts as a *ship's test* if `Session` is neither `Baseline` nor begins with `Post`, or `UPAS` names a sonar, or `SON` is above 0. Baseline minutes with a sonar in `UPAS` or `SON` are thus not taken for quiet, as the known faults ask.

## Rules

All times are full minutes of the minute table, counted from its first row on a tag. *p(t)* is `depth_first` of row *t*. "The minute before *t*" is row *t* − 1.

1. **Where a whale is in its dive** comes from the time up to *t* alone. The *surface* is 22.5 m or less. A whale was at the surface at *t* if *p(t)* ≤ 22.5 m or `depth_min` of the minute before is. A *deep dive* reaches 200 m, by *p(t)* or, if the whale is below 22.5 m at *t*, by `depth_max` of the minute before. It ends at the first *t* at the surface.
   - *Not yet deep since the last deep dive:* *at the surface* if *p(t)* ≤ 22.5 m, else *under water*. Its *age* is the time since that dive ended.
   - *In a deep dive:* *coming up* if *p(t)* is 13.5 m or more less than *p(t − 1)*, *going down* if as much more, else *level*. Its age is the time since the whale was last at the surface.
   - Before the first deep dive of a record, or after a hole in it, the point is unknown until a deep dive has ended. Such moments do not count.
   - A whale *leaves the surface* at the last full minute at the surface before a deep dive.
   - A *cycle* runs from the end of one deep dive to the end of the next. A hole begins a new one.
2. **Net way.** Of the twelve minutes from *t* + 6 to *t* + 18 (from *p(t + 6)* to *p(t + 18)*, step by step), the share that sinks by 13.5 m or more less the share that rises by as much. From −1 to +1. A moment needs a whole record from *t* to *t* + 18.
3. **Calls.** A coda counts if no coda on this tag ended in the 30 minutes before its start. The beginning of the record and the end of a hole count as the end of a coda. The end of a coda is its start plus `duration`. The moment is the first full minute not before its end.
4. **Alike moments.** From every cycle of every tag we take the moment whose age is nearest to the call's (of equal ones the first), if
   - it is on another day, or on the same tag in another cycle and at least 54 minutes away. The day is the tag's name up to the third figure of the day (`sw19_241`). Other tags of the same day are left out;
   - the whale is at the same point (rule 1), and no coda ended in the 30 minutes before, as in rule 3;
   - the ages differ by at most 1 minute at the surface, 5 under water, 10 in a deep dive;
   - not at the surface: the depths differ by at most 25 m or 15% of the call's, whichever is more;
   - calls at the surface or under water at an age of 20 minutes or more are compared only with such moments, whatever their age, and then all such moments of a cycle count, together as one. Younger calls only with younger moments;
   - **there was a ship's test in the 60 minutes before both, or before neither.**

   A call with fewer than 10 such cycles does not count.
5. **Foretold** is the mean net way over the cycles, each counted once. Seen less foretold is averaged over the calls of a day, then over the days.
6. **Chance.** For every call draw one of its cycles, and one of its moments, by lot, 100,000 times (numpy, `default_rng([4386, 0])`). *p* is the share of draws that reach what was seen, or stay as low, what was seen counted as one more draw. The 95% limits come from 10,000 sets of days drawn anew.
7. **The words,** the first that applies:

| | Reading |
| --- | --- |
| at most .025 of the draws reach it, and at most .05 without any one day | **more than the moment foretells** |
| at most .025 reach it, but not so without some day | **more, but it hangs on one day** |
| at most .025 stay as low | **less than the moment foretells** |
| else | **no difference shown** |

If the upper limit lies below +.17 we add that a call which sends its caller down every second time is unlikely. That is what such a call gives, see below.

**Without a vote,** all printed whatever they say: against the moments 15 to 54 minutes away, as T-4386 does first. The same twelve minutes *before* the call, 18 to 6 minutes earlier, which shows whether the match is good. Leaving the surface 6 to 12 minutes later. The net way from 0 to 6, 6 to 12 and 12 to 18 minutes. Calls at the surface or coming up only. No ship's test from an hour before to 18 minutes after, and only calls with one in the hour before. Without the match on tests. Alike moments of the same tag only (three or more). In a long rest only moments whose age is within a factor of 1.5. Without `coda?`. First calls after 10 minutes. Every call the same weight. Each day left out.

## What we have seen

The places and times of the calls, where the whale was at that moment, what sessions ran, and what whales do from alike moments when nobody has called ([output](blind.txt)). **Nothing that a wearer does after a real call has been printed or read.** [turns.py](turns.py) looks at it only under `score`.

- **29 calls count,** on 16 tags and 15 days: 19 at the surface, 6 while coming up, 2 under water, 2 while going down. Each has 12 to 386 alike cycles.
- **The moment alone foretells a turn.** From such moments without a call the net way is **+.294** on average. At any full minute it is −.001. Off Dominica T-4413 found +.33 and +.003.
- **A second tagged whale could be asked in 4 cases only.** So there is no listener question here.
- **16 of the 29 calls have a ship's test in the hour before.** That is why rule 4 asks for the same on both sides. We added it before any score.

## What could this study detect?

We put stand-ins in the place of the calls: alike moments of other days without a call. In some of them we made the whale leave the surface 6 to 12 minutes later. 400 studies each ([output](rehearse.txt)).

| The call makes its caller leave in | More by | "More" at .025 | "Less" at .025 |
| --- | ---: | ---: | ---: |
| none of the cases | −.02 | 1% | 4% |
| every fourth | +.08 | 18% | 0% |
| **every second** | +.17 | **65%** | 0% |
| all | +.38 | 100% | 0% |

These are without the further condition on single days, which can only lower them. T-4386 found about one more whale leaving for every fourth call. **If the caller did just that, we would miss it in four of five studies.** So "no difference" refutes only a strong tie between call and dive. We go on because no other tags with calls and depth are open that had no part in this question, because the rule is fixed already, and because our days can be added to those of T-4413.

**The same stand-ins, with no call among them, "go down more" than the moments 15 to 54 minutes away in 96% of the studies,** by +.32. A comparison of this kind cannot tell a call from its moment.

## What differs from T-4413

1. Minutes and not seconds, because the table has minutes. The forecast can come up to 60 s after the call.
2. The match on ship's tests in the hour before. Without a vote we print the count without it.
3. "More" must also stand without any one day.
4. Only the wearer's question. There are too few second tags.
5. No list of codas heard on two tags is needed. Only 1 July 2017 has calls that count on two tags (sw17_182a and b), and these are hours apart.

## What it cannot show

- **Whose coda it was.** The teams marked sounds by ear and eye on the wearer's tag. The table does not say which codas are the wearer's own. [Notes on three marks of sw19_241a](https://github.com/DenisSergeevitch/whales2human/issues/1062) name possible other callers. If many are of others, our answer is about "a call that the tag heard".
- **That the call does anything.** A whale about to leave may call for that reason.
- **Females and calves,** which make most codas elsewhere. These are males at high latitude, and a coda is rare here: 17 of 41 tags have one.
- Codas nobody marked look like silence.

## A second program

[second.py](second.py) is written from the text of rules 1 to 5, in plain loops, by the same agent. Before the score it has to find the same calls and the same alike cycles, and to foretell the same. It is run beside the score.

## Note of 29 December 2026: who called is not known

Added after the score, on a [request of @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/4430#pullrequestreview-6532490209) in review. No rule, count or number changed.

This plan speaks of the wearer's "own call" and of "the caller". The table gives the tag on which a coda was recorded, not the whale that made it. [What it cannot show](#what-it-cannot-show) said so, but the title, the question and the rules did not hold to it. Please read:

- **"call"** as a coda recorded on the wearer's tag,
- **"the caller"**, where it is forecast or counted, as the wearer.

So the test asks whether **the wearer goes down more after a recorded coda than from alike moments without one.** It speaks on the caller explanation only if the wearers made these codas, and nothing here establishes that.

Point 5 of [what differs from T-4413](#what-differs-from-t-4413) was too quick. One of the 29 codas, on sw19_241a at minute 378, is marked on sw19_241b, too. That tag is not in the minute table, so we had not compared its marks. Leaving this one out says nothing about who made the others.

The words that turns.py and second.py print, and their saved output, are as they were when the plan was public.
