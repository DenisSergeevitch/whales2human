# T-2847 · A pattern of rhythm and sound does not find diving calls at sea

**The search failed. The link with direction on tags did not.** We ran 462 calls that tagged whales made while going down against 1,897 hours of recordings. Made-up calls matched too, and no place has a match with a 90% chance of being real.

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

Where it said 90% or more, 98.9% of 273 calls were going down. On tags of May 2018, with nothing refitted, 23 of 23. These are one clan's whales, and the known rule carries most of this.

## At sea it finds decoys as well

Every pattern had a decoy: the same clicks and spectra in a random rhythm. Each moment went to whichever fitted better. At a similarity of .55 or more:

| Recordings | Hours | Diving call | Decoy |
| --- | ---: | ---: | ---: |
| Gulf of Mexico | 1,376 | 840 | 425 |
| Dolphins: Palmyra towed array, October and November 2006 | 11.7 | 611 | 342 |
| Dolphins: all other recordings | 20.5 | 22 | 8 |
| Gray's Reef, no sperm whales expected | 419 | 1,315 | 1,197 |
| Dominica, full of real calls | 2.8 | 348 | 387 |

The Gulf excess is **not evidence of sperm whale calls**. Its main rival is one set of recordings without any marked sperm whale: the 2006 towed-array campaign off Palmyra gives nearly the same ratio (1.79 against 1.98). Diving calls won on 14 of its 16 days, with bottlenose dolphins (192 against 117) and melon-headed whales (376 against 183), not with spinner dolphins (43 against 42). The 2007 campaign at the same atoll, with the same species, gives 7 against 3 in 14.8 hours. So the excess follows that campaign and not dolphins as such. We do not know what in it makes the matches. [By campaign and date](../../experiments/dive-call-search/dolphins.csv).

Decoys with a random rhythm are probably too easy where other animals or machines click evenly.

## Choosing on sea sound helped, but less on new recordings

The scan used a setting taken from the tags (0.8 s). We then tried 68 settings on half of the marked quick fives. The best was 0.48 s, starting on a click, 200 bits, scaled by the background. We fixed it and read the other half once: 64 marked calls in 10 recordings, false matches counted on 187 other hours of Gray's Reef.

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

## What survives

- **No proof of absence.** The full scan would have missed most known calls.
- **A lead, not tested.** In the short 2005 clips the setting found 1 of 21 at 7 false per 100 h, though the clicks are loud. In the one we looked at, every click is doubled and more clicks follow at once.
- **A trap.** 16 of 73 marked calls in the first half were the very calls that the patterns came from, once as tag tables and once as public sound clips. The same setting wins without them.
- **Repeated sound.** 345 of the Gulf files (28.7 h) come from the part of S9 that holds [sound of S7 from 2018](../../SOURCES.md#srhgom-gulf-rockhopper-recordings). Their names say 2020, and 67 of them were also scanned under their true name. We noticed after the scan. Without them the Gulf gives 835 against 417.
- **Next.** Find calls of any kind with a call detector, then use the picture only to judge them. First check it on marked Dominica calls with the detector's own click times.

No listener was tested.

[Failed theories](README.md) · [Log](../../LOG.md) · [Sources](../../SOURCES.md)
