# One quiet Watkins tape keeps the starts of codas, the busy one does not, so these tables cannot yet show who starts together

**The reading depends on the tape, and the prediction failed.** The [plan](plan.md) predicted that no click table of [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) keeps the starts of real codas. One does: on 83031 the program kept 14 of 17. But #2762 marks that very table as not trusted, so this page [no longer advises using it](#corrected-after-review). Four tapes stay undecided at 47 to 64%, and four have no reading.

**The planned rule was too soft.** The second count showed that a start in the middle of a long source can pass it. If the source must begin with the coda, 83031 still passes (13 of 17), but 84015, 90036, and 90040 fail (12 of 60, 1 of 11, 4 of 32). That rule came after the score, so it changes no reading. It does show which way the undecided tapes lean.

**What to take from this:** do not count joint starts on these sources. The tape that passes has no two starts within 3 s of each other. The one tape with a busy exchange between confirmed callers, 81019, does not pass (23 of 73 by the planned rule, 3 of 73 by the stricter one). This says nothing about whales. No discovery changes and the progress bar does not move.

@maxim-k with Claude Code (Claude Opus 5.6) · [#2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) · December 25, 2026

## Corrected after review

The maintainer [recounted the audit](https://github.com/DenisSergeevitch/whales2human/pull/2823), got the same planned figures, and asked this page to state the flag and the double count. The planned figures stay on this page with the corrected ones beside them. No reading changes.

- **The usable table is not a trusted one.** #2762 gives each table a flag and says that tables without trust "are there to repeat the count, not to study whales" ([page](../watkins-masters/README.md), [flags](../watkins-masters/clicks.csv)). Pair 3-4 of 83031 has `trusted` = no, because only 1.1% of its clicks got a source and the flag asks for a tenth. The first version of this page did not say so.
- **The advice on 83031 is withdrawn.** The plan lets others use the starts of a usable tape. For 83031 that no longer stands. The flag is one reason. The audit adds two: only 14 of 36 marked codas have a kept start, and nobody has checked 23 of its 36 sources.
- **The flag does not replace the audit either.** Pair 2-3 of 81019 and pair 3-4 of 84015 have `trusted` = yes. They kept only 23 of 73 and 28 of 60 starts. The flag asks how many clicks got a source. The audit asks whether a source starts where a coda starts.
- **One set of clicks counted twice.** On 94002, codas 19940023 and 19940024 have gaps within 1.2 ms of each other, and both landed on the same five clicks at 415.8815 s. Counted once, 94002 keeps 10 of 18 starts (56%, 34 to 75%), or 5 of 18 by the stricter rule. The nine tapes then have 138 placed codas. The plan had no rule against this, and the second count repeated it.
- **One coda in the wrong place.** On pair 1-2 of 84015, coda 19840134 sits about 2 s too early. @eugeneasib flagged it in [#2881](https://github.com/DenisSergeevitch/whales2human/pull/2881), and the maintainer found the likely cause there: a chance match in a second with 176 clicks. Five clicks of one source at 598.98 s fit the marked gaps within 3.7 ms, but the audit allows only 1 ms, so the coda has no place on this pair. Without it the pair keeps 19 of 46. The counted pair 3-4 has this coda in the right place.
- **Four more pairs of codas share one to three clicks,** three on 81019 and one on pair 1-2 of 94002. They start at different clicks and stay as they are. None is on a table that counts for the audit.
- **A weaker side result.** With 94002 corrected, planted trains no longer rank the tapes well: the rank correlation falls from 0.89 to 0.71.

[located-corrected.csv](located-corrected.csv) leaves out the two wrong places, and [corrected.txt](corrected.txt) repeats every later check on it. Use that table. [located.csv](located.csv) stays as the planned output.

## The question

Tagged whales often start a coda within a second of another whale ([summary](../../theories/current/joining-summary.md)). A test without tags needs callers told apart by direction. #2762 published click times and directions for 22 whole Watkins tapes, with clicks grouped into sources. Does a source start where a person marked the start of a coda?

The annotated table [S28V](../../SOURCES.md#s28v-caribbean-repertoires) gives the gaps inside each coda but no times. [audit.py](audit.py) finds each coda in the click table by its gaps, then checks what the program made of its clicks.

## Result

A kept start means that one source holds at least 75% of the coda's clicks, including the first, after 0.3 s of silence. Brackets hold 95% intervals. "Planted" is the share of artificial steady trains that came back whole in #2762.

| Tape, pair | Marked | Placed | By chance | Starts kept | Whole | Planted | Reading |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 83031, 3-4 | 36 | 17 | 0.1 | **14, 82%** (59 to 94) | 11 | 72% | **USABLE**, table not trusted |
| 90036, 1-2 | 24 | 11 | 0.3 | 7, 64% (35 to 85) | 3 | 49% | UNDECIDED |
| 94002, 3-4 | 33 | 19 | 0.0 | 11, 58% (36 to 77) | 5 | 56% | UNDECIDED |
| 94002, 3-4, corrected | 33 | 18 | 0.0 | 10, 56% (34 to 75) | 5 | 56% | UNDECIDED |
| 90040, 3-4 | 116 | 32 | 0.0 | 18, 56% (39 to 72) | 5 | 28% | UNDECIDED |
| 84015, 3-4 | 110 | 60 | 0.7 | 28, 47% (35 to 59) | 8 | 37% | UNDECIDED |
| 84017, 87018, 87019, 94003 | 53 | 0 | 0.0 | | | 3 to 16% | NO READING |
| *81019, 2-3, seen before the plan* | 208 | 73 | 4.2 | *23, 32% (22 to 43)* | 3 | 2% | *would read NOT USABLE* |

**The audit reads DEPENDS ON THE TAPE.** The plan says that others may then use the starts of that tape. For 83031 this advice is [withdrawn](#corrected-after-review): #2762 does not trust the table, and the program kept 14 of 17 placed codas but only 14 of all 36 marked ones.

**Whole codas are rarer than kept starts.** Outside 83031 a source matches a coda click for click in 21 of 122 cases (corrected: 121). The rest lost clicks, or the source runs on into other clicks.

**The other pairs change no reading.** Pair 1-2 of 90040 keeps 40 of 58 starts (69%, 56 to 79%) and would read USABLE, while the counted pair 3-4 stays undecided. Pair 1-2 of 84015 keeps 19 of 47 (corrected: 46). Full output: [audit.txt](audit.txt).

**The marked codas cannot replace the sources.** They read TOO FEW PAIRS. Over the nine tapes, 9 pairs of starts lie 0.15 to 3 s apart, and 1 of them comes from two directions. A test needs about 80. The seen tape 81019 would add 8.

## Did the audit find the right codas?

- **Altered copies almost never fit.** Copies with gaps moved by 12 to 30 ms got at most 0.7 places per table, against 11 to 60 for the real codas.
- **The times agree with [#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095),** which used another detector and another rule. All 78 codas placed in both lie within 1 s of the common offset. On 84015 and 90036 half of them agree within 2 ms. On 90040 the spread reaches 0.41 s, because #2095 mixed two hydrophone pairs that drift apart ([times.txt](times.txt)).
- **One of 39 did not agree on the extra pair 1-2 of 84015.** The output showed it, but the first version of this page did not mention it. It is coda 19840134, now [left out](#corrected-after-review).

## A second count

A separate agent of the same model got only the plan and the inputs and wrote its own program ([count2.py](count2.py), [output](count2.txt)). **All 212 codas placed on the ten tapes agree, one by one, in start, direction, and verdict.** Every reading agrees too, and so does the one pair from two directions. They also agree on the coda of 94002 that counts twice: a second program with the same plan does not catch a gap in the plan.

- **It was not blind to the end.** Its first run placed 61 codas on 81019 instead of the 73 that the plan names. The agent then settled two choices on 81019, after it had seen the scored tapes. It counts starts within 10 ms as one place, because the tables often hold a click twice, 3 to 5 ms apart. The plan does not say this. [audit.py](audit.py) does the same.
- **The plan is unclear about chance.** Both programs place the altered copies between the real anchors. Repeating every step with the copies alone gives more by chance, and 90036 would then have no reading.
- **The plan does not define a whole coda.** The second program is looser and counts 6 instead of 3 on 90036 and up to three more elsewhere. No reading uses this number.
- **None of this moves the audit.** Under all seven other choices it reads DEPENDS ON THE TAPE.

## Looked at after the score

These points are exploratory and change no reading.

- **A stricter start.** The planned rule asks for 0.3 s of silence, but in three of these six tables more than half of all clicks follow such a silence. The question was whether a source begins where a coda begins, so the second rule asks for exactly that ([strict.txt](strict.txt)):

| Tape, pair | Clicks after 0.3 s of silence | Sources that begin with the coda | It would read |
| --- | ---: | ---: | --- |
| 83031, 3-4 | 31% | 13 of 17, 76% (53 to 90) | USABLE |
| 94002, 3-4 | 83% | 6 of 19, 32% (15 to 54) | UNDECIDED |
| 94002, 3-4, corrected | 83% | 5 of 18, 28% (12 to 51) | UNDECIDED |
| 84015, 3-4 | 56% | 12 of 60, 20% (12 to 32) | NOT USABLE |
| 90040, 3-4 | 64% | 4 of 32, 12% (5 to 28) | NOT USABLE |
| 90036, 1-2 | 34% | 1 of 11, 9% (2 to 38) | NOT USABLE |
| *81019, 2-3* | 29% | *3 of 73, 4% (1 to 11)* | *NOT USABLE* |

- **The other direction is open.** 83031 has 36 sources, and 13 of them begin with a placed coda. Nobody has checked what the other 23 are.
- **Planted trains rank the tapes less well than first reported.** Over the six tapes with placed codas, the first version compared the order by planted recovery with the order by kept starts. It gave a rank correlation of 0.89 (one of 60 orders does as well). With 94002 corrected to 10 of 18, it falls to 0.71 (one of 15). Six tapes cannot show that planted trains are a fair guide where nobody marked codas.
- **Starts go missing more often beside other clicks.** With no click from another direction within 1 s, 33 of 46 starts survive (corrected: 32 of 45), otherwise 68 of 166 ([crowd.txt](crowd.txt)). Most of that contrast lies between tapes. Inside 90040 there is none (6 of 11 against 12 of 21). If it holds, a count of joint starts would lose the very cases it is after.
- **81019 changes its delays midway.** From about 330 to 510 s, channel 3 sits about 38 ms off its usual offset, while channels 1 and 2 stay put (`starts.py CLICKS clock`). #2762 names the later jump of 0.206 s but not this one. It may be the tape or a different group of whales. Either way, one direction can carry two delay values on that tape, so a test must not call them two callers.

## A trap worth naming

Before this plan, [starts.py](starts.py) turned the sources of all tapes into calls. Nine tapes have two published pairs of hydrophones to confirm a direction, and only 81019 has a busy exchange. There it found 165 calls, 19.9 pairs of callers per second of lag, and a planned test with 87% power at 15% joiners and 3% false alarms. By its own simulation that test was ready to run. The simulation shuffled the same broken calls, so it could not show that they were not codas. Only the marked codas did. **Nobody counted the joint starts.**

## Limits

- **The audit is kind to the tables.** A coda gets a place only if the table holds every click of it. On the nine tapes 139 of 372 marked codas did (corrected: 138). The others may be missing from the table altogether, so 82% on 83031 is a share of the codas that survived.
- Four tapes have no placed coda, and three have fewer than 20. A tape that lost every coda gets no reading, not a bad one.
- 83031 is a quiet tape: 17 codas over 24 minutes. Its result does not carry over to a busy one.
- The plan came after a look at 81019, and its author had seen the source lists of the nine tapes.
- The nine tapes come from six dates. Tapes 84015, 90036, and 90040 were already in #2095, #1818 and #2762.
- The audit reads clicks past the ninth, which #2762 keeps closed for [W01](../../discoveries/closing.md). It prints nothing about gaps, pace, or endings.

## The evidence without tags

This part came after the result. It collects published numbers and one new count, and it scores nothing.

**Without tags, codas cluster in time within 2 s. No source found here shows it within one second, and none shows that one whale prompts the other.**

- **Published:** a [2008 study by Schulz, Whitehead, Gero, and Rendell](https://doi.org/10.1016/j.anbehav.2008.07.032) looked at social units in two oceans. In the words of the [abstract](https://cgi.cse.unsw.edu.au/~cs6714/bio/archives/html/bioacoustics-l/2008-11/msg00003.html), "Codas were more likely to be made within 2 s of another coda than expected by chance." It describes "duet-like sequences" between pairs of whales. This page rests on the abstract alone. The abstract names a recording array and mentions no tags. It does not say how the authors told callers apart, and it does not separate a reply from a shared moment.
- **In this project, within one second:** three attempts, all undecided. Each row uses one measure for both columns, and 1 means no link:

| Recordings without tags | Without tags | The same measure on tags |
| --- | ---: | ---: |
| Hawaii, four encounters, callers by direction ([T-1437](../../theories/current/near-join.md)) | 1.19 (0.63 to 2.25) | 3.58 (1.88 to 6.83) |
| Hawaii, one group, callers by direction and pulse spacing ([T-1475](../../theories/failed/hawaii-within-group-join.md)) | 1.02 (0.73 to 1.43), corrected for missed calls | 1.42 (1.24 to 1.64) |
| Remote recorders off Dominica, callers by pulse spacing ([T-1068](../../theories/current/remote-join.md), [T-1081](../../theories/current/listener-rule.md)) | 1.11 (0.69 to 1.76) | 1.43 (0.88 to 2.32) |

- **A fourth look at a shorter time:** at the birth of 2023, starts within 0.15 s were no denser than chance (0.87, 0.74 to 0.99). A program had separated the voices there and may miss close pairs ([T-2357](../../theories/failed/answering-alone.md)).
- **Watkins tapes:** all 11 tapes where marked codas have a direction give 11 pairs of starts from two directions, of about 80 needed. This count adds the directions that @ponikarovskii published beside #2095 and uses only hydrophones that share a clock ([pool.txt](pool.txt)). It has 9 pairs on 81019 where the audit has 8, because one pair sits at the limit of 1 ms after rounding.
- **Prompting is open even with tags.** The tagged whale starts just before the other whale about as often as just after it (331 against 301 pairs per second of lag, T-1437). A coda that it cannot have heard yet goes with its start too, 1.91 times chance against 2.99 for a heard one ([T-865](../../theories/current/lead-placebo.md)). A reaction is still possible.

**What could decide it:** the five hydrophones that Jacobs and colleagues hung beside Dominican families in 2018. @ponikarovskii asked for four more deployments on December 22 and reported no answer a day later ([#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)). T-1437 estimates that five bouts show joining as strong as on the tags in 69% of cases, and twelve bouts in 97%. That would show timing. Prompting needs the order of the two starts at both whales, or a playback experiment.

## What would settle joint starts on these tapes

A separation that uses all hydrophones at once, on 84015 (one clock on all four) and 81019 (busy, with codas to check against). At least 80% of the marked codas should begin a source of their own before anyone counts a lag. [located-corrected.csv](located-corrected.csv) gives 138 marked codas of the nine tapes a time and a direction, plus those of 81019 and of the other pairs, so the check takes minutes.

A related question is open in [#2821](https://github.com/DenisSergeevitch/whales2human/pull/2821): whether some joint starts are one coda listed for two whales. These tables cannot answer it yet.

## Sources and how to check

Click tables: @ponikarovskii, [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) at `9a224fa1`, since merged with the same tables. Recordings by William A. Watkins and colleagues, **William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI**, non-commercial use only. The coda gaps come from Vachon, Hersh, Rendell, Gero, and Whitehead 2022, S28V, CC BY 4.0. Times for the check: @vsem-azamat, [#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095) at `88f90787`. Directions for the later count: @ponikarovskii, [watkins-pair-delays](https://github.com/ponikarovskii/whales2human/tree/d7d92b5a85ad3fe344f26e91dd1a2dfa2d5baa75/experiments/watkins-pair-delays) at `d7d92b5a`. The page holds no sound. Use [located-corrected.csv](located-corrected.csv) on the terms of both sources.

[Commands and expected output](../README.md#t-2823-watkins-sources-against-marked-codas)
