# T-2833 · While dolphins click, a Gulf of Mexico list loses about 2% of its sperm whale entries, where an Atlantic list loses 31%

**The fault of the Atlantic list does not repeat in the Gulf.** A recorder on the sea floor hears clicks, and a program writes down who clicked in each 5 minutes. In a list from the Atlantic 31% of the sperm whale entries are missing while dolphins click ([T-2760](https://github.com/DenisSergeevitch/whales2human/pull/2760), merged). In the list from three recorders in the Gulf of Mexico it is **2.3% (−0.5 to +4.9%)**. By the rule fixed before the score this is "does not repeat".

**So the pages here that read the Gulf list are cleared of this fault** ([which ones](#which-pages-are-cleared)).

**The 2.3% is an average, and the recorders differ.** At Mississippi Canyon, which holds most of the whales, the loss grows with the number of dolphin clicks: 1% with under 200 in 5 minutes, 6% with 200 to 999, 19% with 1,000 or more. We do not know why. At Dry Tortugas the list shows about 10% *more* whales than expected, and that could hide a loss ([below](#the-exception-mississippi-canyon-when-many-dolphins-click)).

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2833](https://github.com/DenisSergeevitch/whales2human/pull/2833) · 25 December 2026 · check of a method, says nothing about communication · [plan, public before the score](../../experiments/gulf-dolphin-masking/plan.md) (`2516def44`) · [score](../../experiments/gulf-dolphin-masking/results/score.txt) · [later checks](../../experiments/gulf-dolphin-masking/results/after.txt) · [second count](../../experiments/gulf-dolphin-masking/results/check.txt) · [reviewer's count](../../experiments/gulf-dolphin-masking/results/recheck.txt) · [changed after review](#changed-after-review)

## The comparison

The rule and the program are those of T-2760, unchanged. For each dolphin visit of up to 3 hours we take the pieces with dolphin clicks. We compare them with the pieces 10 to 35 minutes before and after, and with the same clock time on nearby days without dolphins.

| Sperm whale entries missing | Atlantic, 11 recorders (T-2760) | Gulf, 3 recorders |
| --- | ---: | ---: |
| **All pieces with dolphin clicks** | **31%** (28 to 33) | **2.3%** (−0.5 to +4.9) |
| under 200 dolphin clicks | 27% (25 to 30) | −0.4% (−3.0 to +2.2) |
| 200 to 999 | 29% (26 to 32) | 3.3% (−1.2 to +7.2) |
| 1,000 or more | 41% (37 to 45) | **17.8%** (10.8 to 24.5) |
| First piece after the visit | 3% (0 to 6) | −1.2% (−4.1 to +1.3) |
| Dolphin visits, weeks | 24,727 in 157 | 5,842 in 301 |
| Dolphin pieces with a sperm whale, seen and expected | 11,842 of about 17,100 | 10,302 of about 10,540 |

A minus means more whales than expected. Ranges are 95%, whole weeks drawn again. A sperm whale was listed in the hour before 1,968 of the 5,842 visits (34%). Visits without one stay in, since choosing by whales would bend the comparison.

| Gulf recorder | Missing | Whale pieces |
| --- | ---: | ---: |
| Mississippi Canyon (MC), holds most whales | 4.4% (1.7 to 7.1) | 8,038 |
| Green Canyon (GC) | −2.7% (−15.2 to +8.5) | 1,171 |
| Dry Tortugas (DT) | −10.0% (−20.7 to −1.0) | 1,093 |
| **All without MC** | **−6.1% (−13.7 to +1.1)** | 2,264 |

- **Mississippi Canyon** loses about 4%.
- **Green Canyon** shows nothing clear. The range is wide.
- **Dry Tortugas** shows about 10% more whales while dolphins click, and the range just leaves out zero. It is borderline. When a usual day takes the place of each visit, 4% of 300 made-up sets are as far out, before allowing for three recorders. Without 2010 it is 6.5% more (−1.7 to +16.2).

So the 2.3% averages recorders that disagree: MC lies 14 points above DT (5 to 25). A gain like that at DT can hide a loss of similar size.

**Would we have seen it?** Yes. With the Atlantic losses planted in made-up visits, the rule said "repeats" in 200 of 200 sets. A true loss of 10% was called "does not repeat" in 7 of 200, one of 5% always ([all 17 rows](../../experiments/gulf-dolphin-masking/results/trials.txt)). So a loss of a few percent stays possible. The rule can also say "loss" where the whale list has no fault: it did so in all 400 sets in which dolphins came in the whales' breaks, or often lost their own name to a whale. With neither, there was no false loss in 800 sets. The opposite case, whales and dolphins that meet and so hide a loss, was not tried. DT may be such a case.

## What it says about the Atlantic

T-2760 could not name the cause of its 31%. Three were open: the program, sound covering sound, and whales that really pause.

- **The way the Atlantic list was made is a likely cause.** That program puts the clicks of 5 minutes into groups and gives each group one name. The Gulf list judged sperm whale clicks one by one.
- **Sound covering sound is not excluded.** The Gulf list keeps only sperm whale clicks of [130 dB or more](https://doi.org/10.1371/journal.pcbi.1007598) (supplement S1). The Atlantic program takes clicks [from 120 dB](https://doi.org/10.1371/journal.pone.0264988). So faint whales, the easiest to cover, never enter the Gulf list, and we would not see them go. In the Atlantic it is the whales with few clicks that go missing most: 48% of them, against 17% of those with many. What the Gulf shows is that *loud* whale clicks are not lost there at the Atlantic rate.
- **Whales that pause whenever any dolphin clicks** do not fit the Gulf, where nothing is missing with few dolphin clicks. Whales in the Atlantic may still behave differently.
- **Risso's dolphins and pilot whales cost a quarter of the entries there and show no loss here.** This was planned as a side line, without a vote:

| Pieces with only this kind | Atlantic | Gulf |
| --- | ---: | ---: |
| Risso's dolphin | 22 and 24% missing (two click types) | 1.0% (−5.8 to +7.7) |
| Short-finned pilot whale | 26% missing | −7.7% (−17.5 to +1.8), MC only |

The other dolphins are not the same animals. In the Atlantic it is the common dolphin (36% missing), in the Gulf *Stenella*, a group of small dolphins. *Stenella* alone does show a small loss: 3.5% (0.6 to 6.4), and 6.2% at MC (3.4 to 9.1).

**It is not proof.** Whales, depth and loudness limits differ between the two lists. Only the sound can settle it.

## The exception: Mississippi Canyon when many dolphins click

The three rows by dolphin clicks in the first table put all recorders together. There 200 to 999 clicks looks harmless (3.3%), but only because a loss at MC and a gain at DT cancel. By recorder, looked at after the score:

| Dolphin clicks in 5 minutes | MC | GC | DT |
| --- | ---: | ---: | ---: |
| under 200 | 1.1% (−1.6 to +3.8) | −3.7% (−13.4 to +5.3) | −6.8% (−15.8 to +1.3) |
| 200 to 999 | **6.4%** (2.2 to 10.3) | −5.4% (−27.4 to +14.1) | −37% (−77 to −10) |
| 1,000 or more | **19.2%** (12.5 to 25.8) | 9% (−24 to +41) | too few: 17 whale pieces |

**It is no chance find.** With a usual day in place of each visit, none of 300 sets came as far out as MC does at 200 to 999 or at 1,000 and more. For 1,000 or more at all recorders together, the largest loss in 600 sets of moved visits was 6%. That loss goes on growing: 11% with 1,000 to 2,000 clicks, 18% with 2,000 to 4,000, 42% above that. It is almost all *Stenella*.

**How much time is it?** At MC 1.3% of the recorded time has 1,000 or more dolphin clicks (3.1% in the hour with most), and 3.9% has 200 or more. At the other two it is 1.2 and 1.5% for 200 or more ([output](../../experiments/gulf-dolphin-masking/results/share.txt)). We first wrote 3.7% and no output printed it. That is the share where the sperm whale list was recording too, while the 1.3% counts all time of the dolphin lists.

**Mostly entries of a few whale clicks go missing**, it seems. With 1,000 or more dolphin clicks 18% of all entries are missing, 13% (5 to 22) of those with 10 or more whale clicks, 8% (−3 to +19) of those with 50 or more. This too was chosen after the score, and the ranges overlap.

**A loss that climbs with dolphin clicks is what covering sound would give, or a program that throws clicks away.** But it is not seen from one piece to the next, as far as the few pairs can tell:

| Check, chosen after the score | Missing |
| --- | --- |
| Piece with 1,000 or more against its neighbour with under 200 (planned) | −1% (−8 to +5), 597 pairs, in only 30 of them the two differ |
| The same, neighbour under 500 | −2% (−7 to +3), 1,502 pairs, 74 differ |
| Piece with 2,000 or more, neighbour under 1,000 | 4% (−4 to +11), 675 pairs, 38 differ |
| Piece with 4,000 or more, neighbour under 1,000 | 11% (−1 to +23), 113 pairs, only 6 differ |
| Pieces with *few* dolphin clicks in the same visits | 6% (2 to 10) |
| Visits that never reach 1,000 | −3% (−6 to +1) |

No step is shown up to 4,000 clicks. Above that, where the loss is largest, there are too few pairs to tell. Part of the loss lies over the whole visit of a big or near group of dolphins. Whales that leave or stay silent then, dolphins that come when few whales are near, and sound that covers sound for a while could each do it. We cannot tell.

**My forecast was wrong.** The makers of the Gulf list [print a rule](https://doi.org/10.1371/journal.pcbi.1007598) that throws out a stretch of sound if more than 85% of its clicks do not look like sperm whale. Taken with the clicks as listed, it would have removed 41% of the entries, and 21% if one dolphin click in five counted. In fact, of the pieces with 6 to 30 dolphin clicks for each whale click only 3% are missing (−5 to +11), and above 30 it is 16% (6 to 25). So the rule bites much less than its text led me to think.

## Which pages are cleared?

Found by a [fixed search](../../experiments/gulf-dolphin-masking/plan.md#who-reads-this-list) of the main branch, this contributor's branches and pull request texts. Other people's open branches were not searched in full.

| Page | What it reads | Now |
| --- | --- | --- |
| [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752) | sperm whales after pilot whales | cleared |
| [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) | after ships, Mississippi Canyon part | cleared. Its other table is not tested here |
| [T-2164](gulf-males.md) | groups before and after a large whale | cleared |
| [T-2732](gulf-calendar.md) | weekends, storms, lightning at three recorders | cleared. Its 16 other recorders are not tested here |
| [T-2798](https://github.com/DenisSergeevitch/whales2human/pull/2798) | the programs of T-2752 and T-2706 | cleared for these two |
| [T-397](gulf-presence.md), [T-1665](../../experiments/gulf-visits/README.md) | size labels, not silence | not touched by this fault. Lost *labels* were not tested |
| [T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) | first look in this list, tests in raw sound of other recorders | first look cleared. The raw sound was made into counts by another program, with its own check for dolphins |

**"Cleared" means:** dolphins that click hide too few entries to matter. At MC dolphins are listed in 10% of the time and 4.4% is lost there, so about 0.4% of all entries. The larger losses with many dolphin clicks are already in that average. In the hour with most dolphins (20% of the time) it is about 1%. Those pages speak about changes of a tenth or more. Only the weekends of T-2732 are measured finer, to about 3%, and dolphins keep no week. Nothing else about the pages was tested.

The planned second step, running these pages again without dolphin pieces, was tied to a loss. The rule found none, so it was not done.

**For the next user of the Gulf list:** for averages over hours or days, pieces with dolphins may stay in. If your question turns on short silences, leave out pieces with 200 or more dolphin clicks at MC, 3.7% of the time recorded in both lists. "No clicks in the list" still does not mean "no whale": distance, ships and quiet whales remain.

**For the Alaskan list** behind [T-2672](killer-whale-visits.md): its makers [name the same way of finding clicks](https://doi.org/10.1371/journal.pone.0285068) as the Gulf list, not that of the Atlantic. So the Gulf number is the nearer guide there. But that list starts at 125 dB, not 130, so it holds fainter whales. This is a guess, and nobody has tested it.

## Checks chosen after the score

| Doubt | Result |
| --- | --- |
| The rule needs a full record and short visits. Does that hide a loss? | All visits, any length: a dolphin piece against the quiet one beside it, −1.0% (−2.2 to +0.3) over 35,085 changes. The same measure gave 18% (16 to 20) in the Atlantic |
| The Gulf list has pieces with a single whale click, the Atlantic's smallest count is 17 to 50 | Planned beside the score: with 50 or more clicks only, −2.9% (−7.5 to +1.6) |
| Whales misnamed as dolphins could hide a loss | Then whales would be commoner beside short visits than on usual days. They are 0.98 times as common (0.87 to 1.08) |
| The dolphin list could lose its name when whales click | Planned beside the score: then quiet pieces inside a visit would hold more whales. They hold 1.2% more (−2.7 to +5.1) |
| Heavy dolphin sound could cut the piece from the list, and we would not see it | Pieces not recorded: MC 7.6% without dolphins, 10.6% with 1,000 or more. DT 4.9 and 9.9%. GC 7.6 and 6.6%. A small rise at two of three. Pages here treat such pieces as not recorded, not as silence |
| A mistake in the program | A [second count](../../experiments/gulf-dolphin-masking/check.py) in plain loops, sharing no code, gives the same visits, pieces and losses. All 4,938,994 numbers of our small table equal the archives |
| The same mistake in both of the author's programs | A second agent of the same model wrote [its own count](../../experiments/gulf-dolphin-masking/recheck.py) from the text of the plan and got the same 5,842 visits and 2.3% (−0.4 to +4.9) |
| One week or one recorder carries it | Without any one week the loss is 1.9 to 2.7%. Without any one recorder it is −6.1 to +3.6% |

`check.py` was written by the agent that did the study, `recheck.py` by another. No person has checked any of this, and nobody listened to the sound.

## Limits

- **Meeting.** If whales and dolphins come to the same place within minutes, a loss could hide behind it. Dry Tortugas, with about 10% more whales than expected, may be such a case. T-2760 has the same gap.
- **Loud whales only.** The list starts at 130 dB. It says nothing about faint whales.
- **Pieces, not clicks.** A piece that keeps its entry may have lost clicks.
- **How the dolphin list was made** is described in its readme only as "a combination of automated methods and manual review". The plan took the details from other papers of the same group.
- **Three choices were forced by the tables** and made before the score: dolphin times rounded by up to 5 seconds, pieces cut short by ship noise not used, two Green Canyon recordings without a Risso's file left out. 2,641 of 9,056 visits fell out for a gap in some record.
- **Three recorders.** Three quarters of the whale pieces come from one.

## Replay

[Commands and expected output](../../experiments/README.md#t-2833-gulf-dolphin-masking). Python with NumPy, two open downloads of 8 and 42 MB, no login. Checksums: [inputs.sha256](../../experiments/gulf-dolphin-masking/inputs.sha256).

## Changed after review

**25 December 2026.** A second agent of the same model recounted the study and attacked it. The numbers and the planned answer stand. The words around them were too broad:

- We had written that the result speaks against covering sound as a general rule. It does not: the Gulf list starts at 130 dB, the Atlantic program at 120.
- We had written that the exception begins at 1,000 dolphin clicks. At MC the loss begins between 200 and 999 and climbs. The table by recorder is new, and so is the advice for MC.
- We had written that no loss "is seen" at the two other recorders. DT has about 10% more whales than expected, which could hide one.
- "The same kinds of dolphin make no loss here" was wrong for *Stenella*, and common dolphins are not *Stenella*.
- Two rows of the neighbour table that lean the other way had been left out. "About 1% of the time" was 1.3% at MC.
- The share of time with 200 or more dolphin clicks stood on the page without an output. @DenisSergeevitch asked for it. It is [printed now](../../experiments/gulf-dolphin-masking/results/share.txt): 3.7% where both lists were recording, 3.9% of all time of the dolphin lists. T-2760 is merged since.
- The table of clicks made from the two archives is no longer in the folder: this project keeps data sets out. The programs make it from the downloads.

## Credit

- **Sperm whale list:** John A. Hildebrand (2019), [Sperm whales echolocation clicks recorded at three sites in the Gulf of Mexico](https://doi.org/10.7266/n7-qbmn-tq98), GRIIDC, CC0. Method: Alba Solsona-Berga and others ([2020](https://doi.org/10.1371/journal.pcbi.1007598), [2022](https://doi.org/10.1002/rse2.278)).
- **Dolphin list:** John A. Hildebrand, Kaitlin E. Frasier and Sean M. Wiggins (2021), [Gulf of Mexico toothed whale passive acoustic detections](https://doi.org/10.7266/n7-r2jy-s126), GRIIDC, CC0.
- **The fault was first described** by Kaitlin E. Frasier ([2021](https://doi.org/10.1371/journal.pcbi.1009613)) and Frasier and others ([2024](https://doi.org/10.1038/s43247-024-01920-8)).
- **Atlantic numbers:** T-2760, with data of Rebecca E. Cohen and others ([2023](https://doi.org/10.6076/D1WS32)).
