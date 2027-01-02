# T-2847 · A pattern of rhythm and sound does not find diving calls at sea

**The search failed. The link with direction on tags did not.** We ran 462 calls that tagged whales made while going down against 1,897 hours of recordings. Made-up calls matched too. The one clear excess in recordings known to hold sperm whale calls is in the CETI recordings off Dominica, nearly all of it at calls that experts had already marked.

**For anyone who searches recordings for a call:** compare with decoys, and keep recordings aside for a last test. At the same rate of false matches, our best setting found 79% of marked calls on the half where we chose it and 48% on the other.

25 December 2026 · exploratory, reused recordings · @crimeacs with Claude Code · [#2847](https://github.com/DenisSergeevitch/whales2human/pull/2847) · [Plan](../../experiments/dive-call-search/plan.md) · [Tables and programs](../../experiments/dive-call-search/README.md) · [Output](../../experiments/dive-call-search/check.txt)

## The idea

A call that starts fast is mostly made on the way down off Dominica ([W02](../../discoveries/dive.md), [T-1947](../current/way-down.md)). If one picture holds the rhythm and the sound of such a call, a fast fingerprint search could find more of them anywhere. The picture has 32 bands from 2 to 16 kHz and 32 time steps. Its strongest features become 2,048 bits, and similarity is the share of bits in common.

## On tags the picture tells the direction

1,156 calls of 13 tagged whales: times from Assayag et al. ([S19A](../../SOURCES.md#s19a-retagged-deployment)), movement from [S06](../../SOURCES.md#s06-depth-and-posture), click spectra from Beguš et al. ([S2B](../../SOURCES.md#s2b-click-spectra)). [How they were selected](../../experiments/dive-call-search/README.md#selection-of-the-tag-calls), [printed output](../../experiments/dive-call-search/tags.txt). Each call was judged by the 15 most alike calls of other whales on other days.

| Judged by | Error (Brier, lower is better) |
| --- | ---: |
| Always the same guess | .252 |
| Sound | .205 |
| Fast start (W02, T-1947) | .157 |
| Rhythm | .136 |
| Rhythm and sound | .122 |

Where it said 90% or more, 98.9% of 273 calls were going down. On tags of May 2018, with nothing refitted, 23 of 23. (Correction, 25 December: for these tags we took the loudest caller for the wearer. The worksheets show that 4 of the 76 calls were another whale's. With the right calls 29 of 76 still went down and the 23 are the same.) These are one clan's whales, and the known rule carries most of this.

## At sea it finds decoys as well

Every pattern had a decoy: the same clicks and spectra in a random rhythm. Each moment went to whichever fitted better. At a similarity of .55 or more:

| Recordings | Hours | Diving call | Decoy |
| --- | ---: | ---: | ---: |
| Gulf of Mexico | 1,376 | 840 | 425 |
| Dolphins: Palmyra towed array, October and November 2006 | 11.7 | 611 | 342 |
| Dolphins: all other recordings | 20.5 | 22 | 8 |
| Gray's Reef, no sperm whales expected | 419 | 1,315 | 1,197 |
| Dominica: CETI remote recordings, our cuts | 0.31 | 55 | 30 |
| Dominica: tags of May 2018 | 1.03 | 162 | 235 |
| Dominica: short clips, 32 clips that patterns came from left out | 1.42 | 113 | 109 |

These counts use one random draw of decoys. In our first version Dominica was one row, 348 against 387, which hid the excess in the CETI recordings. The owner found it in review.

### Dominica by source, six draws of decoys

| Source | Diving call | Decoy | Starting at a marked call |
| --- | ---: | ---: | ---: |
| CETI remote | 52 to 55 | 23 to 30 | 43 to 47 against 0 to 3 |
| Tags of May 2018 | 158 to 168 | 195 to 322 | 94 to 100 against 3 to 15 |
| S07 clips, without the 32 | 76 to 81 | 47 to 92 | 53 or 54 against 0 or 1 |

The CETI excess is there in every draw: 1.94 to 1 on average, 1.20 to 2.97 with the 27 days redrawn. We scanned only cuts of 19 to 38 seconds, 0.31 of 1.03 hours. The owner rebuilt the scan and counts 199 to 202 against 34 to 78 in the 33 recordings. The owner read them whole, which explains the larger count: on only the 34 seconds of each recording richest in marked calls, the owner's scan gives 49 to 51 against 23 to 35, close to ours.

At marked calls the patterns beat the decoys in all three sources. Elsewhere in the same recordings the decoys win as often or more, which is why the tags of May 2018 show no excess. So a real call is recognised, but the picture alone does not tell where the calls are.

**The 90% chance.** One less the ratio of decoy wins to wins gives the chance that a match is real. In our scan no place reaches 90%; outside Dominica that rests on one draw. In our CETI cuts it is 8% to 67% at .65 or more, from only 11 to 13 wins. The owner's counts there, 45 or 46 against 4 to 10, give about 78% to 91%, so whole CETI recordings may reach it in some draws. This is a chance of being a real call, not of diving: no tag shows the direction of these calls.

The Gulf excess is **not evidence of sperm whale calls**. Its main rival is one set of recordings without any marked sperm whale: the 2006 towed-array campaign off Palmyra gives nearly the same ratio (1.79 against 1.98). Diving calls won on 14 of its 16 days, with bottlenose dolphins (192 against 117) and melon-headed whales (376 against 183), not with spinner dolphins (43 against 42). The 2007 campaign at the same atoll, with the same species, gives 7 against 3 in 14.8 hours. So the excess follows that campaign and not dolphins as such. We do not know what in it makes the matches. [By campaign and date](../../experiments/dive-call-search/dolphins.csv).

Decoys with a random rhythm are probably too easy where other animals or machines click evenly.

## Choosing on sea sound helped, but less on new recordings

The scan used a setting taken from the tags (0.8 s). We then tried 68 settings on half of the marked quick fives. The best was 0.48 s, starting on a click, 200 bits, scaled by the background. We fixed it and read the other half once: 64 marked calls in 10 recordings, false matches counted on 187 other hours of Gray's Reef.

[The reef date audit](../../experiments/reef-dates/README.md) found no dates shared between tuning and test windows. All 12 test deployments also contributed to tuning. The reef test scores set the cutoffs, so a new deployment is needed to measure false alarms at those fixed cutoffs.

| Found, of 64 | At 1 false per 100 h | At 7 false per 100 h |
| --- | ---: | ---: |
| This setting | 26 | 30 |
| Rhythm only, best setting (0.8 s) | 23 | 26 |
| Setting of the full scan | 19 | 21 |
| Our earlier search by click times alone | | 35 (at 7.5) |

The chosen setting stayed ahead of the full scan's on recordings it had not seen. It found less there than where we chose it, and the short 2005 clips explain part of that. At 10 false per 100 h:

| This setting | Half where chosen | Other half |
| --- | ---: | ---: |
| All | 45 of 57 (79%) | 31 of 64 (48%) |
| Short clips | 5 of 11 | 2 of 21 |
| Everything else | 40 of 46 (87%) | 29 of 43 (67%) |

At 7 false per 100 h, this setting less the search by click times is −8 points (−24 to +11, recordings redrawn), so which is better is open. On the dolphin recordings the chosen setting fired 16 times an hour. We did not run the search by click times on those files.

## Find first, then judge: works off Dominica, fails at sea

Added 25 December 2026. A call detector finds calls of any kind, and the picture then gives each one a chance of going down. The rules were fixed before each score ([plan](../../experiments/dive-call-search/plan-judge.md)).

**On marked Dominica calls it passed.** Of 165 calls with a known direction the detector found 164. It said 90% or more for 51, and all 51 went down. Two cautions: the rule "first five clicks in under half a second" alone is right 54 of 54 times, so the picture is not shown to add anything (error .041 against .050, difference −.030 to +.008). And the detector was trained on part of these calls, which come from 7 occasions.

**At sea it failed.** A call is said to be diving if its chance is 90% or more and its first five clicks take under half a second. The Gulf had to show a higher share than both controls.

| Recordings | Hours | Calls of 4 to 12 clicks | Said diving | Share |
| --- | ---: | ---: | ---: | ---: |
| Gulf, 616 files that already held a likely call | 51.2 | 1,847 | 17 | 0.92% |
| Dolphins, no sperm whale marked | 32.2 | 5,569 | 119 | 2.14% |
| Gray's Reef, no sperm whales expected | 16.7 | 501 | 1 | 0.20% |

With whole days redrawn the Gulf is 0.6 to 2.7 points **below** the dolphins, and 0.0 to 1.4 above the reef. The weak step is finding: the detector takes dolphin click trains for calls, and the 90% holds only for real sperm whale calls. An even beat cannot be the filter, because the quick calls that go with diving are even too.

We then looked at 54 pictures with names hidden, one per file. Claude marked 3 of 14 Gulf calls as looking like sperm whale calls and 0 of 40 control calls. This confirms nothing: Claude has accepted wrong clicks by eye before, and whistles in many pictures gave the dolphins away.

## Dolphins as their own answer: keeps every whale call, refuses too few dolphins

A network now gives two answers for every 40 ms, sperm whale and dolphin, and both may be true ([plan and result](../../experiments/dive-call-search/plan-segmenter.md), written before training). It learned from exact moments, mainly on [one glider off Mallorca](../../SOURCES.md#s2847b-glider-off-mallorca) that recorded both animals.

**On days left out of training it tells the two apart:** AUC 0.98, against 0.68 for the share of energy above 14 kHz. The glider's own ping is as common with either animal, and without it the figure stays 0.98.

**The final test failed one of its four rules.** [Madeira](../../SOURCES.md#s2432m-madeira-recordings) was not used for training.

| Calls our detector found | Calls | Refused as dolphin | Needed |
| --- | ---: | ---: | ---: |
| Dominica, matching an expert's marks | 268 | 0 | at most 5% |
| Madeira, sperm whale recordings, 3 days | 81 | 0 | at most 10% |
| Madeira, dolphin and pilot whale recordings, 12 days | 50 | **18 (36%, 19 to 48)** | **at least 80%** |

The pitch rule refuses 12 of the 50. The answers rank a dolphin call over a sperm whale call 93% of the time at Madeira, so the cut set on the glider was too cautious there. A cut of −2 would have refused 41 of 50 and lost 7 of 81 and 3 of 268. We found that with the answers open, so it is a hint only.

**A warning.** The quietest two seconds also tell the four sperm whale recordings at Madeira from the rest (AUC 0.99). Faint clicks may do that, or the network may partly know the setting.

## The looser cut fails on new sound

The cut of −2 was then fixed and read once on [364 clips of 8 s from California](../../SOURCES.md#sdclde15-dclde-2015-california-harps), which this network had never heard ([plan and result](../../experiments/dive-call-search/plan-segmenter-california.md)). Labels are for whole clips.

| Clips | Clips | Refused | Needed |
| --- | ---: | ---: | ---: |
| Dolphins | 117 | 106 (91%, 84 to 96) | at least 80% |
| Sperm whales | 152 | **74 (49%, 37 to 60)** | **at most 10%** |
| None listed | 68 | 63 | shown only |

**It throws away half the sperm whales.** In 51 of the 74 the network heard neither animal, and in 38 no sound stands out. The cut takes "not sure" for "dolphin". Seen afterwards: a cut that keeps 90% of these whales refuses 53% of the dolphins, so no single cut would pass.

**The control is also over its limit.** The background of each clip, laid under the same foreign clips, still ranks dolphin clips over sperm whale clips at AUC 0.69 inside places (limit 0.60). So part of the 0.88 for the clips themselves may be the setting, or very faint clicks. The pitch rule has 0.70.

The call detector finds one call in all these clips, so the test says nothing about false calls.

## What survives

- **Do not pool sources.** One row for Dominica hid an excess in one source, and one draw of decoys hid how much the counts move: 195 to 322 for the tags of May 2018.
- **No proof of absence.** The full scan would have missed most known calls.
- **A lead, not tested.** In the short 2005 clips the setting found 1 of 21 at 7 false per 100 h, though the clicks are loud. In the one we looked at, every click is doubled and more clicks follow at once.
- **A trap.** 16 of 73 marked calls in the first half were the very calls that the patterns came from, once as tag tables and once as public sound clips. The same setting wins without them.
- **Repeated sound.** 345 of the Gulf files (28.7 h) come from the part of S9 that holds [sound of S7 from 2018](../../SOURCES.md#srhgom-gulf-rockhopper-recordings). Their names say 2020, and 67 of them were also scanned under their true name. We noticed after the scan. Without them the Gulf gives 835 against 417.
- **Next.** No third cut. Teach a version that may say "not sure" with the detector's own false calls and more recorders, and test it on sound not used here. Only then judge calls at sea again, on recordings not used here.

No listener was tested.

[Failed theories](README.md) · [Log](../../LOG.md) · [Sources](../../SOURCES.md)
