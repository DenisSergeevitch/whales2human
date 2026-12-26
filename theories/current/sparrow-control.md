# T-2815 · Tried on Java sparrows, none of our nine timing tests passes every check: four see links between birds that never met, and the best-looking one mostly notices shared busy minutes

**The planned answer is no: as a group, our timing tests cannot be trusted blindly.** We ran nine of them on Java sparrows, where the truth is known. Two birds recorded **alone** and glued together cannot have answered each other. Two birds that sat **face to face** could, and some of them do, within a fifth of a second.

- **Four tests see a link too often where there is none:** T-124, T-465, T-178 and T-866. T-124 and T-465 clearly, T-866 only just. Three were enough for "no".
- **Six tests see the real pairs.** T-178 and both tests made for humpback whales miss them.
- **No test is a good witness.** Our planned rule picked one, the simpler count of T-2381. A review showed that the rule was wrong about it. We took every quick answer away from the real pairs, and it still noticed a link in 74 to 87% of the sets. It sees that two birds are busy in the same minutes. [What changed after the review](#corrected-after-review).
- **T-548 comes closest.** It is quiet for birds that never met, sees all real sets, and falls silent when the answers are taken away. With half of the calls it notices only 67%, largely because the sets mix pairs that answer with pairs that hardly do: [for the four pairs that answer](#why-birds) it is 98%.

**No verdict about whales changes.** For sperm whales that never met, the tests' own rules said yes in 0 to 6% of the sets. But the looser reading, "differs from chance", is too generous for T-124 and T-178 on whales as well.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2815](https://github.com/DenisSergeevitch/whales2human/pull/2815) · 25 December 2026, [corrected the same day](#corrected-after-review) · [plan, public before the score](../../experiments/sparrow-control/plan.md) (`ec198f9f5`) · [output](../../experiments/sparrow-control/output.txt) · [replay](#replay) · a check of our methods, nothing new about whales

## Why birds

Many pages here ask whether one whale's call sets the time of another's. Most say "no link" or "a small link". With whales nobody knows the truth. [Kikuchi, Kondo and Koda (2025)](https://doi.org/10.1371/journal.pone.0327024) recorded six Java sparrows alone for 15 minutes, face to face for 15, and alone again. They report that a bird often calls right after the other.

Others here have tested tests in the same way. [T-1419](human-control.md) by @solucas1 ran T-866 on people in meetings, and also showed that wrong caller names fool it. [T-2469](alike-control.md) and [T-2688](frog-control.md), also by @solucas1, used people and frogs, and [T-2406](meerkat-control.md) meerkats. New here are the same animals alone and together, and nine tests side by side.

**Some pairs answer, many do not.** A count of our own, made after the score: the other bird follows 0.1 to 0.3 s after 14% of the calls. For birds that never met it is 1.4%.

| Pairs of birds | Sessions | Calls | Followed after 0.1 to 0.3 s |
| --- | ---: | ---: | ---: |
| B4 with C4 | 4 | 1,157 | **27%** |
| B3 with C3, B3 with C4, B4 with C3 | 7 | 950 | **23%** |
| The other ten pairs | 21 | 2,016 | 2.1% |
| All 14 pairs | 32 | 4,123 | 14.0% |

Four pairs of birds give 93% of the quick answers. The middle session has 3.7%. So "real" below means "sat face to face", not "known to answer". Each set of 16 real pairs holds some that answer strongly.

**The two groups apart.** (Added on 25 December 2026. @solucas1 [counted this first](https://github.com/DenisSergeevitch/whales2human/pull/2815#issuecomment-8066813220), and @DenisSergeevitch suggested a note. We ran it again with [our own program](../../experiments/sparrow-control/groups.py), [output](../../experiments/sparrow-control/groups.txt).) A set here is 10 sessions of one group. The share of sets in which the test notices a link, in brackets its own rule says yes:

| Test | Four pairs that answer | same, half of the calls | same, one bird moved by 3 to 10 s | The other ten pairs |
| --- | ---: | ---: | ---: | ---: |
| T-548 (60 sets) | 100% (100%) | 98% (97%) | 5% (8%) | 13% (0%) |
| T-2381, strict | 100% (100%) | 75% (51%) | 0% (0%) | 0% (0%) |
| T-1027 | 100% (100%) | 98% (98%) | 34% (0%) | 4% (0%) |
| T-2381, simple | 100% (100%) | 97% (95%) | **91% (71%)** | 21% (8%) |

- **Mixing explains much of the column "half of the calls" below.** There T-548 falls to 67%, here it stays at 98% for the pairs that answer. The strict T-2381 falls to 38% there and to 75% here, so for it less data costs something too. The two columns are not cut alike: here each bird loses half of its calls by lot, there it is cut to the count of a lonely bird.
- **For pairs that do answer, T-548 comes out well.** The withdrawal of the simple T-2381 holds.
- **How far to trust it.** The groups were made by counting quick answers, after the score, so the first and the last column are partly built in. When the pairs are chosen on one half of each recording and tested on the other, T-548, T-1027 and the strict T-2381 say yes for the chosen ones and are quiet for the rest, both ways round. That is one table each way. There are only 11 sessions of four pairs, so the sets are nearly the same data.
- **The planned "no" does not move.** It rests on birds that never met. Nothing here is about them.

## The result in one table

**Time was stretched.** Sparrows call faster than whales. For each test we multiplied the birds' times by one number, so that their usual gap between calls equals that of the animals the test was made for: 1.83 or 1.81 for sperm whale codas, 0.41 for humpbacks, 0.083 for dwarf sperm whales. The second column says what a test looks at **in the birds' own seconds**.

A **set** is 16 pairs of birds, 15 minutes each. The table gives the share of sets in which a test **notices** a link, in either direction. A fair test does so in about 5% when there is none, but in only 0.7% in the two rows of T-2381, as explained below. In brackets: the share in which the rule of the test's own page says **yes**.

| Test, and what it asks | Looks at, sparrow time | Never met: alone | Never met: in company | **Real pairs** | Real, half of the calls | Real, answers taken away* | One bird, two names | Planned label |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [T-548](join-cycle.md): more starts in the second after the other's start? | 0.5 s | 0% (1%) | 6% (2%) | **100%** (69%) | 67% (34%) | 5% (3%) | 4% (12%) | sound, sees, weaker with few calls |
| [T-2381](../failed/kogia-turns.md), strict: more changes of caller than chance 1 to 5 s away? | 36 s, chance 12 to 60 s away | 1% (0%) | 1% (0%) | **99%** (19%) | 38% (0%) | 3% (0%) | 93% (24%) | sound, sees, misses with few calls |
| T-2381, simple: chance from anywhere | 36 s | 5% (0%) | 1% (0%) | **100%** (74%) | 92% (7%) | **87% (8%)** | **100% (99%)** | sound, sees. **Withdrawn after review** |
| [T-1027](voice-dependence.md): is the pattern of lags special? | up to 5.5 s | 9% (1%) | 11% (1%) | **86%** (82%) | 54% (51%) | 11% (0%) | 25% (19%) | unclear, sees |
| [T-465](own-cycle.md): fewer starts in the 2 s after the other's end? | 1.1 s | 12% (**12%**) | 11% (**20%**) | **100%** (0%) | 77% (0%) | 10% (8%) | 16% (0%) | **fooled**, sees |
| [T-124](reply-gap.md): are quick changes of caller rare? | 1.1 s | **24%** (2%) | **28%** (4%) | **87%** (0%) | 59% (0%) | 9% (0%) | 11% (0%) | **fooled**, sees |
| [T-866](../failed/omnibus-voices.md), timing part: do the other's calls help a forecast? | up to 4.4 s | 10% (0%) | **15%** (0%) | **80%** (40%) | 53% (15%) | 8% (3%) | 70% (30%) | **fooled, just**, sees, just |
| [T-178](../failed/phase-response.md): does a late call of the other put off the next? | waits of 0.6 to 8 s | **16%** (3%) | 12% (7%) | 10% (0%) | 10% (1%) | 20% (4%) | 15% (12%) | **fooled**, misses |
| [T-2408](../failed/humpback-reply.md): starts after 10 quiet s, within 5 s of the other? | 24 s, then 12 s | 2% (0%) | 3% (0%) | 2% (0%) | 5% (1%) | not run | 8% (1%) | sound, misses |
| [T-2573](../failed/hump-answer.md): starts after 8 quiet s, within 4 s of the other? | 19 s, then 10 s | 2% (1%) | 3% (2%) | 1% (1%) | 15% (15%) | not run | **98% (95%)** | sound, misses |

**Labels, fixed before the score.** Fooled: notices more than 12% or says yes in more than 10% of sets that never met. Sound: at most 8% and 5%. Sees: 80% or more. Misses: under 50%. Sets: 200 in the four main columns; 100 for T-465 and T-548; 40 for T-866. The column with two names has half as many.

*\*Made after the score, by the reviewer and by us.* One bird of each real pair was moved in time by 3 to 10 s. The pair stays busy in the same minutes, but the quick answers are gone. 100 sets, 40 for the slow tests.

**T-124 and T-465 ask whether quick answers are *rare*.** In sparrows they are frequent. So their own rule rightly never says yes for real pairs, and "notices" is the fair number.

**T-866 was not fooled by its own rule.** That rule said yes in none of our 80 sets that never met, and in none of 100 sets of strangers in T-1419. Only our looser reading crosses the limit, in 6 of 40 sets, and that could be anything from 6 to 30%. The gains in those sets are below the 0.02 bits which the test itself asks for.

**T-2381 had an easier exam.** For it we asked that 4 of 16 pairs differ from chance. If all is fair, that happens in 0.7% of sets, not 5%. Three of 16 would be the matching rule (4.3%).

| T-2381 | Alone | In company | Real | Real, half of the calls |
| --- | ---: | ---: | ---: | ---: |
| Strict, 4 of 16 as planned | 1% | 1% | 99% | 38% |
| Strict, 3 of 16 | 5% | 2% | 100% | 67% |
| Simple, 4 of 16 as planned | 5% | 1% | 100% | 92% |
| **Simple, 3 of 16** | **17%** | 4% | 100% | 97% |

So with a matching rule the simple count is fooled too, and the "no" gets firmer: five of ten rows. The strict count stays sound.

## What this means for each kind of page

- **T-465 and T-124 find a shortage that is not there.** For birds that never met they see 0.86 to 0.93 of the expected quick answers instead of 1.
- **On whale rhythms** we glued codas of tagged sperm whales from different dates. The planned check used only spells without a pause above 60 s. But these birds rest often: 16% of their gaps are over 30 s on the whale clock, and only 2% in those spells. So after the review we also allowed pauses of up to 10 minutes, and drew the spells without long rests again with the same number of pairs.

| Whales that never met | Planned: no long rests, 24 pairs a set | Label by our limits | No long rests, 16 pairs* | With long rests, 16 pairs* |
| --- | ---: | --- | ---: | ---: |
| T-124 | 11% (0%) | unclear | 13% (0%) | **14%** (1%) |
| T-178 | **13%** (6%) | **fooled, just** | 9% (4%) | **16%** (3%) |
| T-465 | 6% (0%) | sound | 3% (2%) | 2% (2%) |
| T-548 | 5% (4%) | sound | 3% (4%) | 8% (5%) |
| T-866 | 8% (3%) | sound | not run | not run |
| T-1027 | 7% (0%) | sound | 9% (0%) | 12% (2%) |

*\*Made after the review.* With long rests 5% of the gaps are over 30 s, still fewer than in the birds. Differences of a few points here are chance. **T-465's false shortage does not appear on whales** (middle value 1.05 and 1.08), with or without rests. T-124 and T-178 stand near or over our limit on whales too. So we cannot say that long rests are the cause, as the first version did.

- **The pause that T-124 reports is not explained by this.** It found 0.49 of chance. The lowest value in any set that never met was 0.63 in 400 sets of birds and 0.57 in 600 of whales. What is too narrow is its range.
- **T-124 and T-178 draw whole dates again,** and few dates make ranges too narrow. We spread the pairs over seven. T-124 had ten on its own page. With 16 dates it still notices 12 and 19%. A result of theirs that only just excludes "no link" should not be leaned on.
- **T-178 did not see the real pairs.** Its "no" for whales is weak support. Quick answers shorten the wait, and it was built to find a longer one.
- **T-2408 and T-2573 did not see them either.** They look only at the first call after 8 to 10 quiet seconds. Sparrows answer in the middle of busy spells. A whale that does the same would be missed. This limits our own "not shown" in T-2408.
- **T-2573 is another matter.** That page, by @boris-timofeenko, did find a strong link in humpbacks and withdrew the claim, because it was not sure who called. Our 98% for one bird under two names supports that caution.
- **A wrong name is worse than a wrong chance level.** With one bird under two names T-2381 and T-2573 say there are two animals in contact. With only 10% of the calls under the wrong name, T-2381 notices a link in 48 to 88% of the sets.
- **Busy together is not the same as answering.** When we silenced two lonely birds in the same pauses, T-2381 simple noticed a link in 29% of sets and T-124 in 20%.

## Mirror in time

**These tests do not show who answers whom.** With the recordings run backwards all six still see the real pairs (T-124 in 79%). They notice that calls lie close together. T-178 even notices more backwards, 55% against 10%. We do not know why.

## Checks made after the score

- **Own code.** A second program with its own reader finds the same 66 lonely recordings and 32 pairs ([output](../../experiments/sparrow-control/check.txt)).
- **A reviewer's program.** A second agent of the same model wrote five of the ten rows anew from the plan, with its own draw of sets ([output](../../experiments/sparrow-control/review_check.txt)). All five planned labels come out the same. T-178 notices 21 and 18% there, more clearly over the limit than here. T-465, T-548, T-866, T-1027 and T-2573 were not written anew.
- **Answers taken away** ([reviewer's output](../../experiments/sparrow-control/review_attack.txt), [ours](../../experiments/sparrow-control/corrections.txt)). Our own code for the simple count of T-2381 gives 74%. If it looks 3 s ahead in the birds' own time instead of 36 s, it still notices 26%, against 100% with the answers.
- **Not the shared start.** Moving one lonely bird round by 100 to 800 s leaves the false alarms of T-124 (22 and 26%) and T-465 (yes in 13%).
- **All 32 real pairs at once** give the same picture for the seven quick tests ([output](../../experiments/sparrow-control/after.txt)).
- **One bird less.** B1 and B4 give over half of the lonely recordings. Without either, T-178 stays at 17 to 21%. T-124 falls to 16% without B4. Without B1 it gives no answer in 67% of sets, so that cannot be told. T-1027 rises to 15 and 16%, which would make it "fooled" too.
- **Why T-465 fails on birds.** It stops watching at the last call of a spell, so the empty time after that call is not counted. Watching 30 s longer moves its value for lonely birds from 0.92 to 1.08 and for strangers from 0.84 to 0.94, and its false yes from 10 to 5% and from 23 to 15% (60 sets, [output](../../experiments/sparrow-control/edge.txt)). So this is part of the reason, not all of it.

## Limits

- **Six birds.** The sets share birds and recordings, so the shares describe these birds and are not independent trials.
- **The "no" hangs on few tests.** T-866 is over the limit by two sets of 40. T-178 is just over in our sets and clearly in the reviewer's. Without both the planned verdict would be "undecided".
- **A miss is no proof that a test is useless for whales.** Sparrows answer in 0.2 s, whales would take seconds. The stretching matches the usual gap, not the speed of an answer. With seconds left as they are, T-2408 notices 13% and T-2573 41% of the real sets, but T-2573 then also notices 17% of lonely ones.
- **"Half of the calls" is not only a slower rate.** Our rule cut each bird to the count of a lonely bird if that was lower. A set then has 1,158 calls instead of 2,116, while lonely sets have 1,980. So this column mostly shows what less data does. That the birds call more in company turned out to matter little: among recordings with 10 calls or more the counts are nearly the same.
- **We saw it coming.** Invented birds had already pointed at T-124, T-178, T-465 and the two humpback tests, and the plan says so.
- **Who called** was judged by the authors from which of two microphones was louder. A lonely bird follows its own call after 0.1 to 0.3 s in 15% of cases, so some wrong names could pass for answers. They cannot make the 23 to 27% of the four strongest pairs by themselves.
- **The list of tests** was picked by a written rule, but by reading about 260 log rows. Tests for steady clicking, such as [T-429](../failed/next-click.md), could not be run: only 6% of these birds' calls are steady enough. [Frogs](frog-control.md) have served for that one.
- The birds shared a room. A noise that sets off both would count as a link.
- We ran the tests with fewer random draws than their pages did. The plan lists them.

## What to do with it

1. **Before a timing test meets whales, run it on three things:** animals that never met, with their real rhythm; one animal under two names; and a real pair with one animal moved by a few seconds. The last one tells an answer from a shared busy spell.
2. **Say which kind of answer a test could find.** "No answer after a silence" is not "no answer".
3. **Next test:** animals with known callers that answer after seconds, not at once, and that were also recorded alone. A test sees this if it notices 80% of real sets, at most 8% of glued ones, and at most 8% once the answers are taken away.

## Corrected after review

The first version of this page was public for some hours on 25 December. A second agent of the same model then tried to break it. We checked each point ourselves. The planned labels and the output are unchanged.

- **"One test is a good witness" is withdrawn.** It stood in the title and the summary. The simple count of T-2381 passes our written rule, but it cannot tell answers from shared busy minutes, and its exam was easier.
- **"A fair test notices 5%"** was wrong for T-2381, where it is 0.7%.
- **"On whale rhythms this fault is small or absent"** is withdrawn for T-124 and T-178. The planned check had left out long rests.
- **"Birds that do answer each other"** became "sat face to face", since four of 14 pairs give nearly all quick answers.
- **T-1419 was not credited,** and the page did not say that T-866's own rule was never fooled.
- The times in the birds' own seconds were missing, T-124 has ten dates on its own page and not seven, and T-2573 did find a link in humpbacks.

## Replay

Python 3.14, NumPy 2.5, SciPy 1.18, pandas 3.1. The bird files come from [figshare](https://doi.org/10.6084/m9.figshare.29329889), checksums in [inputs.sha256](../../experiments/sparrow-control/inputs.sha256). The commands and the expected lines are in the [replay list](../../experiments/README.md#t-2815-sparrow-control). About five hours on one core for everything, twenty minutes for the quick tests.

Data: Sota Kikuchi, Noriko Kondo and Hiroki Koda, [doi:10.6084/m9.figshare.29329889](https://doi.org/10.6084/m9.figshare.29329889), version 1, listed as [S2815J](../../SOURCES.md#s2815j-java-sparrows-alone-and-face-to-face). The record names no licence, so we link to it and give counts only. Whale rhythms: [S19A](../../SOURCES.md#s19a-retagged-deployment). The nine tests belong to the owners named on their pages. Nothing on those pages was changed except a dated note on our own two, T-2381 and T-2408.
