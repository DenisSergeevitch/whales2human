# T-2627 · On the tags of 2014 to 2016 the timing of sperm whale codas is on the side of animals that call together, not of animals that take turns

**We ran our own timing measures on six sets of callers whose way of calling is known. Laughing people and bushcrickets, which call together, came out as "together". None of the three sets of turn takers did. The published whale numbers of 2014 to 2016 fall on the "together" side.**

**Two things keep this from being an answer about whales.** If about 1 coda in 25 had been written down for two whales, whales that answer *quickly* would get the same name ([below](#could-wrong-labels-do-it)). And the tags of May 2018 do not show the pattern in full.

**The pause is no sign of good manners.** After another whale's call ends, a tagged whale seems to start *fewer* calls for two seconds (0.78 of the usual). This shortage is not established: the widened range is 0.60 to 1.02 and includes 1 ([audit](one-whale-ranges.md)). It could be read as letting the other finish. No set of turn takers shows a clear pause. In two of the three, people talking and caged marmosets, starts are *more* common just then.

This compares timing only. It does not say why whales start close together.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2627](https://github.com/DenisSergeevitch/whales2human/pull/2627) · 24 December 2026 · check of our own measures, follows [T-737](wearer-join.md), [T-2357](../failed/answering-alone.md) and [T-1402](pause-summary.md) · [plan, public before the score](../../experiments/known-callers/plan.md) (`6deb2d7d9`) · [output](../../experiments/known-callers/output.txt) · [checks after the score](../../experiments/known-callers/posthoc.txt) · [review](../../experiments/known-callers/review-check.txt) and [checks after it](../../experiments/known-callers/after-review.txt) · [replay](../../experiments/README.md#known-callers) · [what changed after review](#review)

## Why

A tagged sperm whale starts a *coda*, a short pattern of clicks, about 2.5 times as often in the second after another whale starts one. Is that an exchange, or a chorus? The same measures had never been tried on animals where we know.

All times of a set were multiplied by one number, so that its median call lasts as long as a median coda (1.008 s). The programs were not changed.

## Result

Each number compares starts with what is usual. Below 1 is fewer, above 1 is more. Brackets give the 95% range from redrawing the groups. **The last column is the right zero:** the same measure when the animal of one group is put beside the others of *another* group, so that nothing links them.

| | Groups | Starts in the second after another's start | Starts within 0.15 s of another's | Starts in the 2 s after another's end | Name by the planned rule | Strangers: second after a start / 2 s after an end |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| **Known to take turns** | | | | | | |
| Marmoset monkeys, apart | 16 pairs | **0.20** (0.13–0.35) | 0.78 (0.48–1.15) | 1.26 (1.00–1.61) | in turn | 1.13 / 1.13 |
| Marmosets in one cage | 10 pairs | **0.42** (0.23–0.62) | 0.72 (0.00–0.98) | 1.42 (1.04–2.01) | in turn | **0.69 / 0.76** |
| People talking | 35 groups | **0.85** (0.77–0.94) | 1.30 (1.16–1.44) | 1.56 (1.44–1.70) | no sign | 1.00 / 1.00 |
| **Known to call together** | | | | | | |
| The same people laughing | 35 groups | **2.53** (2.06–3.07) | **2.47** (1.85–2.98) | 1.28 (1.07–1.55) | **together** | **0.49 / 0.62** |
| Bushcrickets | 13 choruses | **3.33** (2.58–4.20) | **8.85** (6.87–10.50) | 7.53 (1.00–11.02) | **together** | 1.00 / 0.98 |
| **Sperm whales 2014–2016**, published | 14 dates | **2.54** (2.06–3.13, see below) | **2.40** (2.04–3.52) | 0.78 (0.60–1.02, see below) | **together**, on published ranges | not run |

- **Strangers who call rarely do not give 1.** In the caged marmosets and the laughter, animals with no link give well below 1, also after an end. So a "pause" of 0.78 can come from the measure alone when calls are rare. Whales call often (every 4.5 s), so this is unlikely to be the reason for theirs, but it was not tested on whales.
- **The whale range 2.06–3.13 is of another kind.** It comes from leaving out one whale at a time and is [not a calibrated 95% range](wearer-join-interval.md). A range built for the worst case is 1.85–3.49. The names use 98% ranges, and none was published for this number. So the whales' name rests on the published ranges, all above 1, and not on the full rule.
- **The whales' pause is not established.** T-465 first gave 0.78 with a range of 0.63 to 0.96. An [audit](one-whale-ranges.md) by whale widened it to 0.60 to 1.02, which includes 1. That wider range is used here.
- The whale range for starts within 0.15 s comes from redrawing T-2357's published counts by date. No whale was scored again.

**Planned verdict: yes, the measures tell the kinds apart.** Both choruses were named *together*, two of three sets of turn takers *in turn*, none the wrong way round, and 8 of 200 runs with strangers (4%, limit 5%) got a name. **This yes is narrow:** it needs the caged marmosets, whose name strangers also get in 9 of 100 runs ([below](#trying-to-break-it)).

**Planned verdict on the pause: not a sign of taking turns.** We had said it would fall if starts were more common after an end in any set of turn takers. They are in people and in caged marmosets, and marmosets apart sit at the edge (1.00). One caution: made-up whales with shared busy minutes and no other link reach 1.25, so part of this rise may be busy minutes. A pause it is not.

**Where our predictions missed.** People talking were expected to have *fewer* near starts than chance and have more (1.30). They also start more often than chance 0.15 to 1 s after another's start (1.12, 1.05–1.18), where the plan expected fewer, and this cost them the name *in turn*. Bushcrickets were expected to have a pause and have none.

**Frogs that call between each other** (four trios, shown only, they do not vote) come out *in turn* when pooled, and one by one they differ. The name does not mean a conversation.

## How far the likeness goes

- **Only the side means something, not the digits.** At our time scale laughter gives 2.53 and 2.47 beside the whales' 2.54 and 2.40. With other scales laughter runs from 1.7 to 4.6 and from 1.6 to 4.4. No set of turn takers comes near the whales on either measure at any scale.
- **A third number is weaker.** Another's start 0.15 to 1 s before one's own: whales 1.34 (1.12–1.54), laughter 1.93 (1.60–2.23), people talking 1.12 (1.05–1.18).
- **If the whales' pause is real, it is unlike laughter too.** None of the five voting sets has a pause at our time scale.
- **Laughing "together" includes setting each other off.** In conversations of two, in two other collections, people join a laugh [about half a second](https://isca-archive.org/interspeech_2012/truong12b_interspeech.pdf) after it starts. It was not measured in these meetings. So the name does not rule out that whales react to each other's codas. It rules against waiting for one's turn.

## Other whale recordings

Published numbers, not scored here and not named:

| | Second after a start | Starts within 0.15 s, by another count | 2 s after an end |
| --- | ---: | ---: | ---: |
| Tags of 2014–2016 | 2.54 | 1.32 (1.04–2.02) | 0.78 (0.60–1.02, [audit](one-whale-ranges.md)) |
| Tags of May 2018, two dates | [2.10](may-wearer-join.md) (1.51–2.89) | 0.74 (0.34–1.07) | [0.68](pause-summary.md) (0.43–1.06) |
| Remote recordings 2022–23 | [1.11](remote-join.md) (0.69–1.76) | 1.03 (0.62–1.42) | [0.44](remote-shortage.md) (0.23–0.83), fragile |

The middle column compares pairs within 0.15 s with pairs 0.15 to 0.5 s apart ([T-2357](../failed/answering-alone.md#other-years)), so it is not the 2.40 above. **In May 2018 whales start soon after each other, but nothing shows that they start at the same moment.** In our rule that is closer to *quick answers* than to *together*. With two dates it is undecided.

## Could wrong labels do it?

**In part, and this is the strongest rival.** Suppose one whale's coda is sometimes written down for two whales. Then two "whales" seem to start together. We planted this error in made-up whales with the real calling pattern (30 worlds each, chosen after the review).

| Made-up whales | Codas listed twice | Named *together* | Second after a start | Within 0.15 s | 2 s after an end |
| --- | ---: | ---: | ---: | ---: | ---: |
| no link | 4% | 2 of 30 | 1.26 | 1.63 | 0.98 |
| | 8% | 6 of 30 | 1.49 | 2.09 | 0.98 |
| quick answers to 1 coda in 10 | none | 3 of 30 | 1.55 | 1.02 | 0.92 |
| | 4% | **28 of 30** | 1.74 | 1.49 | 0.93 |
| | 8% | **28 of 30** | 2.01 | 1.91 | 0.93 |
| quick answers to 2 in 10 | none | 2 of 30 | 2.22 | 1.04 | 0.90 |
| | 4% | **27 of 30** | 2.42 | 1.46 | 0.90 |
| | 8% | **30 of 30** | 2.72 | 1.82 | 0.88 |
| turn takers, 2 in 10 | 4% | 0 of 30 | 0.60 | 0.92 | 1.66 |
| | 8% | 0 of 30 | 0.81 | 1.40 | 1.64 |
| *whales 2014–2016* | *unknown* | | *2.54* | *2.40* | *0.78* |

- **Without any link** such errors sometimes earn the name, but the starts in the second after another's reach 1.49 at most, not 2.54.
- **Quick answers plus such errors** earn the name nearly always from 4% on. At 8% they come near the whales, though not all the way: in none of these worlds were the first two numbers both as high as theirs.
- **Turn takers never got the name,** whatever the error. So wrong labels of this kind do not hide taking turns.
- Cutting one coda in two, instead of listing it twice, does the same more weakly.
- Among real strangers the bushcrickets get the name in 10 of 10 runs with 6% of calls doubled, the marmosets apart in 1 of 10.

Against this rival stands weak evidence from [T-2357](../failed/answering-alone.md#trying-to-break-it): 98 of the 116 close pairs are two voices in an older table too, but the two tables share an origin. On one tag all 13 pairs that could be measured came from two directions. So the 2014 to 2016 numbers speak against waiting for one's turn. They do **not** decide between starting together and answering quickly.

## Trying to break it

**Planned:** another scale for time.

| Name when | Marmosets apart | One cage | Talking | Laughing | Bushcrickets |
| --- | --- | --- | --- | --- | --- |
| all times halved | in turn | no sign | no sign | together | no sign |
| all times doubled | in turn | in turn | no sign | quick answers | too few |
| matched by the gap between calls | in turn | no sign | no sign | together | no sign |

The names come and go with the scale. **None of the five voting sets changes sides:** in every version starts after another's start stay above 1 for both choruses, and never go clearly above 1 for the turn takers. **The tree frogs, which have no vote, do:** 0.71 (0.35–0.95) at our scale, 1.46 (1.07–1.65) with times doubled, 0.37 with times halved. At the doubled scale they get no name. **The pause is less stable:** with times doubled the starts after an end fall to 0.85 (0.60–1.28) for marmosets apart and 0.83 (0.47–1.12) for one cage. Neither is clearly below 1.

**Chosen after the score:**

- **Strangers show a fault.** The plan ran 40 pairings with strangers per set. We raised that to 100 for the two sets that got names there. Animals that call rarely then look as if they take turns: caged marmosets in 9 runs, laughing people in 17. T-737's model ends a silence when everybody has been quiet for 30 s, so a long silence is only seen while others call. **This weakens the name *in turn* for the caged marmosets** (0.42, strangers 0.29 to 1.15), and with it our *yes*, which needed two such names. With so many pairings the 5% limit would not have been met. Marmosets apart are safe (0.20, strangers 0.84 to 1.40). **It works against *together*:** no run with strangers got that name, here or in the plan, as long as calls were not doubled ([above](#could-wrong-labels-do-it)), and laughter reaches 2.53 where strangers have 0.30 to 0.89.
- **Missed calls.** With 30% of the others' calls removed both choruses keep their name in all runs, with 60% in 35 of 40. No turn taker becomes *together*.
- **Wrong callers.** With 10% or 25% of calls given to the wrong animal, again no turn taker becomes *together*. But the pause can appear from nothing: marmosets apart fall from 1.26 to 0.85 and 0.61, bushcrickets from 7.53 to 0.19. [T-1232](wrong-labels.md) already asked whether wrong labels make the whales' pause.
- **The animal with the second most calls instead of the most:** the same five names. But for marmosets apart the rise after an end is gone (0.96 instead of 1.26).
- **As few calls as the whales had.** Marmosets apart and bushcrickets keep their names in 20 of 20 runs. Laughter is too rare and keeps it in 3 of 20, though its numbers stay (2.50 and 2.01).
- **A second program** with its own readers counts near starts of 2.42, 1.31 and 0.78 for laughing, talking and marmosets apart (above: 2.47, 1.30, 0.78) ([output](../../experiments/known-callers/check.txt)). The same agent wrote both.
- **A separate recount** by another agent of the same model, with its own readers and models, written from the plan: the same five names and the same numbers, except 7.37 instead of 7.53 for bushcrickets after an end ([output](../../experiments/known-callers/review-check.txt)). It did not cover the frogs.

- **Recounts by others.** @DenisSergeevitch rebuilt both sets of people, the marmosets apart, the bushcrickets and the frogs from the original files with separate code and gets the same numbers. The caged marmosets are left, because he could not download that file. Their calls are now [in the folder](../../experiments/known-callers/cage-calls.csv). @siriusfreak [rebuilt](https://github.com/DenisSergeevitch/whales2human/pull/2627#issuecomment-8035517567) the marmosets apart, the near starts of people and all five names. There, from the text of the plan, people came out slightly different: talking 0.89 and 1.48, laughing 2.50 and 1.30. The plan leaves some rules for the meetings unsaid. They are now [written down](../../experiments/README.md#known-callers).

## Limits

- **2014 to 2016 only.** T-2357 did not find the near starts again in May 2018, in the recordings of 2022–23 or at the birth of 2023. See [other whale recordings](#other-whale-recordings).
- **A weak pull can go unnamed.** Made-up whales that start together after 1 call in 10 were named in 59 of 100 worlds (51 of 100 fresh ones), after 2 in 10 in 94 (98). None was named *in turn*.
- **The rule is a little less clean than the plan says.** There quick answers to 1 coda in 10 got the right name in 98 of 100 worlds and *together* in none. With 160 fresh worlds it is 141 and 5 ([output](../../experiments/known-callers/worlds-fresh.txt)). The first 100 were a lucky draw.
- The kinds were known beforehand, partly from these same recordings. This is a test of the measures, not of the animals.
- Only two kinds of chorus, and one is people. The bushcricket tables hold only stretches in which all four males sang, 5 of 18 choruses were left out (3 because the two tables disagree, 2 without matching periods), and some males sang in two of the 13. So their ranges are probably too narrow.
- The recordings of the caged marmosets were joined end to end at places the authors do not mark. Gaps across a join are not real.
- 4,384 laughs without a length and 172 without a time are left out, against 7,554 used. What they would change was not tested.
- The measures look nearly the same forwards and backwards in time in every set. They cannot say who reacts to whom.

## What follows

- **Do not read the pause as good manners.** Turn takers show no clear pause in these measures, and the whales' own is not established.
- **Do not call the 2.5 a rate of taking turns.** In the same rooms people reach such a number when they laugh, not when they talk.
- **First:** listen blind to the close pairs of 2014 to 2016. Are they two whales? This is also the next test of T-2357.
- **Then:** what sets whales off together? In laughter it is often a joke that all hear. A test needs a cue outside the codas, on tags whose callers are sure.

## Review

**24 December 2026.** Another agent of the same model recounted all five voting sets with its own program and reran the planned score. The numbers and names held. These statements did not, and were changed: that 1 is the zero for every set, that whale and laughter numbers are nearly equal, that the whale range is a 95% range from redrawing groups, that people *in meetings* join a laugh after half a second, and that starts are more common after an end in all three sets of turn takers. May 2018 and codas credited to two whales were missing. The checks with quick answers were added by us after that.

**The same day, after [a review](https://github.com/DenisSergeevitch/whales2human/pull/2627#pullrequestreview-6497381407) by @DenisSergeevitch.** The whales' pause is given with the wider range of the audit and no longer as established. "No set ever changes sides" was wrong for the frogs. "Turn takers do the opposite" was too strong: with times doubled both sets of marmosets fall below 1, though not clearly.

## Credit

Marmosets apart: Grijseels, Fairbank and Miller 2024, [paper](https://doi.org/10.1098/rspb.2024.0150), [data](https://doi.org/10.5061/dryad.9ghx3ffpx), CC0 ([S2627M](../../SOURCES.md#s2627m-marmosets-taking-turns)). Marmosets in one cage: Landman et al. 2020, [paper](https://doi.org/10.1371/journal.pone.0227392), [data](https://doi.org/10.17605/OSF.IO/PSWQD), MIT ([S2627C](../../SOURCES.md#s2627c-marmosets-in-one-cage)). People: Carletta et al. 2005, [AMI Meeting Corpus](../../SOURCES.md#sami-human-meetings), CC BY 4.0. Laughter overlap: Truong and Trouvain 2012 ([S2627L](../../SOURCES.md#s2627l-laughing-together)). Bushcrickets: Hartbauer, Haitzinger, Kainz and Römer 2014, [Competition and cooperation in a synchronous bushcricket chorus](https://doi.org/10.5061/dryad.q824f), CC0 ([S2627B](../../SOURCES.md#s2627b-bushcricket-choruses)). Tree frogs: Ota, Aihara and Aoyagi 2020, [Interaction mechanisms quantified from dynamical features of frog choruses](https://doi.org/10.1098/rsos.191693), [data](https://doi.org/10.6084/m9.figshare.c.4886823), CC BY 4.0 ([S2627F](../../SOURCES.md#s2627f-tree-frog-trios)). Whale measures: @Takexito ([#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#465](https://github.com/DenisSergeevitch/whales2human/pull/465)) and T-2357, on recordings of the Dominica Sperm Whale Project.
