# Plan: which of our timing tests notice two birds that answer each other, and which are fooled by two birds that were alone?

Written before any test was run on two real birds together. Owner: @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. New track, a check of our own methods. It says nothing new about whales by itself.

## Question

Many pages here ask whether one whale's call sets the time of another's. Most say "no link" or "a small link". Nobody knows the truth for whales, so nobody knows how far to trust these answers. In an experiment with Java sparrows the truth is set by the cage: a bird that was **alone** cannot have answered anybody.

Each test gets two numbers.

1. **Fooled:** how often does it report a link between two birds recorded alone, at different times, and glued together?
2. **Sees:** how often does it report a link between two birds that sat face to face?

**What the owners of the data found.** [Kikuchi, Kondo and Koda (2025)](https://doi.org/10.1371/journal.pone.0327024) report calls that follow the other bird's call within about 0.2 s, which pseudo pairs do not show, and more calls in company. They saw no waiting for an answer. So a link is known to be there. Whether *our* tests see it is not known.

**Closest results here:** [T-2688](../../theories/current/frog-control.md) (one test, on frogs that always had company), [T-1419](../../theories/current/human-control.md) and [T-2469](../../theories/current/alike-control.md) (other tests, on people), [T-2406](../../theories/current/meerkat-control.md), [T-2374](../../theories/current/nod-control.md). None has the same animals alone and together. No whale encounter is shared with them, except the tags named in step 6 below, all used before.

## Rivals

| If this is true | Glued lonely birds | Strangers in company | Real pairs | Real pairs, thinned |
| --- | --- | --- | --- | --- |
| The test notices answers and has a fair chance level | about 5% | about 5% | often | often |
| Its chance level is wrong | clearly more | clearly more | often | often |
| It reacts to how much birds call, not to each other | about 5% | clearly more | often | seldom |
| It is too weak, or made for slower animals | about 5% | about 5% | seldom | seldom |

## Data

- **Birds.** [figshare 29329889](https://doi.org/10.6084/m9.figshare.29329889), version 1, 16 June 2025. The record names **no licence**, so nothing is copied here: link and counts only. Files and checksums in [inputs.sha256](inputs.sha256). Six birds, 60 sessions: 15 min one bird alone, 15 min face to face with a second, 15 min the first alone again. 10,676 sounds with start, end, bird and kind.
- **We use calls only** (9,608; short sounds of about 25 ms). Songs (899, up to many seconds) and trills (169) are left out, as in the authors' count of exchanges. A bird that sings looks silent to us.
- **Lonely recordings:** one bird, before or after, 10 calls or more: 66 recordings, 3,986 calls, middle 47.5. By bird: B1 20, B4 16, B3 11, B2 9, C3 6, C4 4.
- **Real pairs:** both birds give 10 calls or more face to face: 32 sessions, 14 pairs of birds, 4,123 calls, middle 47 a bird. The other 28 sessions are left out.
- So among recordings with 10 calls or more, company does **not** mean many more calls. The rival "more calls" is weaker here than we expected.
- **Whales for step 6:** [S19A](../../SOURCES.md#s19a-retagged-deployment).

**Seen before this plan:** the paper, the files' columns, counts per bird and session, and the gaps between calls of *one* bird. No time between two birds has been computed.

## Which tests

**Rule.** A test is taken if (a) its page is on `main` with a verdict in LOG.md, (b) it asks whether the time of one animal's sound depends on the time of another's, (c) starts, ends and the caller are all it needs, (d) its own program can be run on two such lists and has its own chance comparison, (e) no other test here uses the same model. We read the rows of LOG.md that name answers, turns, overlaps or two voices, about 260. Another reader could draw the edge a little differently.

| Test | Asks | Program | "Yes" on its own page |
| --- | --- | --- | --- |
| [T-124](../../theories/current/reply-gap.md) | Are changes of caller within 2 s rarer than chance? | [reply_direction.py](../reply_direction.py) | both directions under 0.8 of chance, ranges under 1 |
| [T-178](../../theories/failed/phase-response.md) | Does a late call of the other put off the next call? | [phase_response.py](../phase_response.py) | wait longer, range above 0 |
| [T-465](../../theories/current/own-cycle.md) | Fewer starts in the 2 s after the other's end, given the caller's own rhythm? | [own_cycle.py](../own_cycle.py) | its five conditions |
| [T-548](../../theories/current/join-cycle.md) | More starts in the 1 s after the other's start, given the own rhythm? | [join_cycle.py](../join_cycle.py) | its five conditions |
| [T-866](../../theories/failed/omnibus-voices.md), timing part | Do the other's calls improve a forecast of the next call? | [omnibus_granger.py](../omnibus_granger.py) | gain of 0.02 bits, above 95% of chance, 5 of 7 dates |
| [T-1027](../../theories/current/voice-dependence.md) | Do the lags between two callers differ from displaced copies? | [voice_dependence.py](../voice_dependence.py) | p < .05, 5 of 7 dates, close starts too |
| [T-2381](../../theories/failed/kogia-turns.md), two versions | More changes of caller within 3 s than chance? | [score.py](../kogia-alternation/score.py) | p ≤ .05 in at least half of the pairs |
| [T-2408](../../theories/failed/humpback-reply.md) | After 10 quiet s, more starts within 5 s of the other's call? | [reply.py](../humpback-reply/reply.py) | p ≤ .01 and 1.25 times chance |
| [T-2573](../../theories/failed/hump-answer.md) | After 8 quiet s, more starts within 4 s after the other's end? | [score.py](../hump-answer/score.py) | p < .05, 4 of 5 groups |

**Left out, and why:**

- [T-429](../../theories/failed/next-click.md) and [T-2655](../../theories/failed/near-collision.md) need steady clicking. Only 6% of the lonely birds' moments (246 of 4,373, all sounds) pass their filter of three even gaps. T-2688 has run T-429 on frogs.
- [T-2357](../../theories/failed/answering-alone.md) asks which kind of link makes joint starts, not whether there is one.
- [T-2687](../../theories/current/boing-answer.md) needs the distance between the animals. [T-1090](../../theories/failed/distant-groups.md) too.
- T-1056, T-738, T-1083 use the model of T-465, and T-737, T-1068 that of T-548.
- [T-451](../../theories/current/click-avoidance.md), T-42, T-2506 look inside a coda. T-131 and T-250 to T-274 need the kind or shape of a coda.
- [T-255](../../theories/failed/floor-holding.md) and [T-1317](../../theories/failed/unanswered.md) ask when a whale falls silent for long.
- [T-2751](https://github.com/DenisSergeevitch/whales2human/pull/2751), [T-2754](https://github.com/DenisSergeevitch/whales2human/pull/2754) and other drafts are not on `main`.

## Method

Program: [score.py](score.py). It imports the committed programs and does not change them.

1. **One clock.** All bird times are multiplied by one number per test, so that the birds' usual gap equals the usual gap of the animals the test was made for. Usual gap = median time from call to call of one caller, gaps under 30 s. Lonely birds 2.428 s; tag wearers of S19A 4.444 s (T-124, T-465, T-548, T-866: times 1.83); voices of S01 4.393 s (T-178, T-1027: 1.81); humpbacks 1.0 s (T-2408, T-2573: 0.41); dwarf sperm whales 0.202 s (T-2381: 0.083). All constants of the tests stay. As a second look, seconds are kept as they are.
2. **A set** is 16 pairs of birds, 15 minutes each, both clocks from the start of the recording. Which bird of a pair is the listener is drawn by lot. Where a test works by date, the 16 pairs are spread over 7 dates (pair number modulo 7). T-465 and T-548 get one date per pair, because their check for calls listed twice would otherwise strike out short calls of equal length.
3. **Kinds of sets.** Every kind but the first four is a side row.

   | Kind | What it is |
   | --- | --- |
   | **lonely** | two different birds, each alone, from different sessions, both before or both after |
   | **strangers** | two different birds, each face to face with somebody else, from different sessions |
   | **real** | 16 of the 32 real pairs |
   | **real thinned** | the same, each bird's calls cut by lot to the number of a lonely bird |
   | split | one lonely bird (20 calls or more), each call given to one of two names by a coin |
   | wrong names | lonely, 10% of the calls given to the other bird |
   | shared pauses | lonely, both silenced in the same pauses of 10 to 30 s, a third of the time |
   | planted 10%, 30% | lonely, that share of each bird's calls is answered: the other's next call within 30 s moves to 0.15 to 0.35 s after its end |
   | real backwards | time reversed |
   | seconds kept | real and lonely without step 1 |

4. **Notices** = the test's own statistic differs from its own chance at the 5% level, **in either direction**. T-465, T-548, T-2408: twice the smaller of the two one-sided p. T-124 (the first bird answers), T-178: the 95% range by dates leaves out 1 or 0. T-2573: its two-sided p. T-866, T-1027: one-sided, as they have no other side. T-2381: p ≤ .05 in four or more of 16 pairs. **Says yes** = the rule of its own page, in the table above. No answer (too few data for the program) counts as not noticed and is listed.
5. **Fewer random draws, to spare the computer:** T-124 100 (1,000), T-465 and T-548 99 rotations (499), T-866 39 shifts (200), T-1027 49 copies and 2,000 flips (99 and 10,000), T-2381 100 (500), T-2408 1,000 (2,000), T-2573 1,000 (4,000). T-866's third model, on the form of calls, is skipped. Two slow steps of T-465 and T-548 are written again in NumPy ([fast.py](fast.py)); `score.py same` gives the same result as the committed code in six of six trials.
   T-2573 moves calls by up to 2 min, too much for a short recording. So its pairs are laid end to end in five groups. T-1027's own floor of 20 exchanges is not applied.
6. **Back to whales.** Every test for codas (T-124, T-178, T-465, T-548, T-866, T-1027) is also run on **whales that never met**: spells of 10 or more codas of one tag wearer (no pause above 60 s; 62 spells, 19 tags, 13 dates), 24 pairs a set, two tags of different dates, the second starting 0 to 10 s after the first. This tells whether a fault found on birds also exists at the rhythm of whales.

**Sets:** 200 of each of the four main kinds and 100 of the others for the quick tests; 100 and 50 for T-465 and T-548; 40 and 20 for T-866. Whales: 200, 100 and 40. The same sets for every test. Sets share birds and recordings, so the shares below describe these six birds and are not independent trials.

## What the trials on invented birds said

Six invented birds call in quick rows between slow gaps, about 72 calls in 15 minutes, with no partner. All numbers are in [made-up.txt](made-up.txt) (100 sets; 25 for T-465 and T-548, 15 for T-866). Share of sets in which the test **notices** a link, and in brackets its own yes:

| Test | Lonely | Shared pauses | One bird, two names | 10% answered | 30% answered |
| --- | ---: | ---: | ---: | ---: | ---: |
| T-124 | **23%** (5%) | 11% (0%) | 98% (0%) | 96% (0%) | 100% (0%) |
| T-178 | **17%** (4%) | 29% (8%) | 20% (6%) | 28% (2%) | 52% (0%) |
| T-465 | **28% (32%)** | 0% (0%) | 88% (0%) | 0% (0%) | 64% (0%) |
| T-548 | 4% (0%) | 8% (0%) | 44% (68%) | 84% (84%) | 92% (100%) |
| T-866 | 7% (0%) | 7% (0%) | 100% (93%) | 73% (20%) | 100% (93%) |
| T-1027 | 8% (0%) | 13% (2%) | 94% (94%) | 100% (100%) | 100% (100%) |
| T-2381 near | 2% (0%) | 16% (0%) | 99% (74%) | 97% (52%) | 100% (100%) |
| T-2381 whole | 4% (0%) | 29% (0%) | 100% (94%) | 96% (41%) | 100% (100%) |
| T-2408 | 3% (0%) | 45% (12%) | 39% (19%) | 3% (0%) | 3% (0%) |
| T-2573 | 1% (1%) | 60% (60%) | 72% (67%) | 1% (0%) | 3% (2%) |

So we already suspect three tests of a wrong chance level (T-124, T-178, T-465) and expect the two humpback tests to miss quick answers, because after step 1 their 5 s window lasts 12 s for a sparrow. **We expect the answer "no" for the whole.** The chance levels belong to the committed programs, so we measure them and do not repair them. The limits below were set with these numbers in view. Invented birds are not sparrows: their pauses are simpler, so real birds can still overturn each row. T-1027 passes for one bird under two names and nearly every other test does too: this is the known danger of wrong caller names.

T-465's trouble may come from where it stops looking: at the end of a spell of calls, which is by definition the last call of anybody. That is a guess to be checked after the score.

## What counts

For each test, on lonely and on strangers:

- **Fooled:** it notices a link in more than 12% of the sets, or its own rule says yes in more than 10%, in either kind.
- **Sound:** at most 8% and at most 5%, in both kinds. **Unclear:** between.

On real pairs, and again on thinned ones: **sees** if it notices a link in 80% of the sets or more, **misses** under 50%, **sometimes** between.

**A test is a good witness** if it is sound and sees the thinned pairs. A fooled test cannot be a good witness, however many real pairs it sees.

**The question as a whole** (ten rows: nine tests, one in two versions):

- **Yes, our tests can be trusted on the whole:** at least 7 are sound and at least 5 are good witnesses.
- **No:** at least 3 are fooled, or at least 5 miss the real pairs.
- **Undecided:** anything else.

**One more reading per test.** If it notices a link in more than 12% of the sets with *shared pauses*, its yes cannot tell an answer from two animals that are busy in the same minutes.

**What a miss would mean.** The answers planted above show what each test could find: a tenth of calls answered is enough for five of the ten rows. A test that misses the real pairs either needs a stronger link than these birds have or is made for slower animals. It is **not** proof that the test is useless for whales.

**Mirror in time.** Birds that answer within 0.2 s leave a mark that is not the same backwards. A test that claims an *answer* should notice real pairs less when time is reversed. Both birds answer, so this is described and decides nothing.


## What this cannot show

- Six birds, two of which (B1, B4) give over half of the lonely recordings. A yes or no is about these birds.
- Sparrows answer in a fifth of a second. Whales, if they answer, take seconds and may do so rarely.
- One number cannot match two kinds of animals: step 1 matches the usual gap, not the length of pauses or the speed of an answer.
- A sound test can still fail on whales for reasons that birds in a cage do not have: wrong names, lost calls, echoes.
- The birds sat in one room, so a noise in the room could set off both. "Link" here means that or an answer.
- Outcomes on other pages stay as they are. A fooled test does not make a result wrong. It takes away the support that its chance level gave.

## Commands

```sh
S=experiments/sparrow-control/score.py
python3 -I $S made-up 100 T-124
python3 -I $S same
python3 -I $S counts BIRDS
python3 -I $S score BIRDS OUT T-124 200
python3 -I $S whales S19A.csv OUT T-124 200
python3 -I $S table OUT
```

Python 3.14, NumPy 2.5, SciPy 1.18, pandas 3.1. One process, under 0.5 GB.
