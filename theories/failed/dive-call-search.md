# T-TNUM · A pattern of rhythm and sound does not find diving calls at sea

**The search failed. The meaning on tags did not.** We ran 462 calls that tagged whales made while going down against 1,897 hours of recordings. Made-up calls matched too, and no place has a match with a 90% chance of being real.

**For anyone who searches recordings for a call:** compare with decoys, and keep recordings aside for a last test. Our best setting found 79% of marked calls on the half where we chose it and 47% on the other.

25 December 2026 · exploratory, reused recordings · @crimeacs with Claude Code · [#PRNUM](https://github.com/DenisSergeevitch/whales2human/pull/PRNUM) · [Plan](../../experiments/dive-call-search/plan.md) · [Tables and programs](../../experiments/dive-call-search/README.md) · [Output](../../experiments/dive-call-search/check.txt)

## The idea

A call that starts fast is mostly made on the way down off Dominica ([W02](../../discoveries/dive.md), [T-1947](../current/way-down.md)). If one picture holds the rhythm and the sound of such a call, a fast fingerprint search could find more of them anywhere. The picture has 32 bands from 2 to 16 kHz and 32 time steps. Its strongest features become 2,048 bits, and similarity is the share of bits in common.

## On tags the picture tells the direction

1,156 calls of 13 tagged whales with movement and click spectra ([S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture)). Each call was judged by the 15 most alike calls of other whales on other days.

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
| Dolphins | 32 | 633 | 350 |
| Gray's Reef, no sperm whales expected | 419 | 1,315 | 1,197 |
| Dominica, full of real calls | 2.8 | 348 | 387 |

The Gulf excess is **not evidence of sperm whale calls**: dolphin recordings give nearly the same. Decoys with a random rhythm are probably too easy where other animals or machines click evenly.

## Choosing on sea sound helped only where we chose

The scan used a setting taken from the tags (0.8 s). We then tried 68 settings on half of the marked quick fives. The best was 0.48 s, starting on a click, 200 bits, scaled by the background. We fixed it and read the other half once: 64 marked calls in 10 recordings, false matches counted on 187 other hours of Gray's Reef.

| | Found | False per 100 h |
| --- | ---: | ---: |
| This setting | 30 of 64 | 7 |
| Setting of the full scan | 21 of 64 | 7 |
| Our earlier search by click times alone | 35 of 64 | 7.5 |

The difference of the first and last rows is −8 points (−24 to +11, recordings redrawn), so which is better is open. On dolphins the chosen setting fired 16 times an hour. We did not run the search by click times on those files.

## What survives

- **No proof of absence.** The full scan would have missed most known calls.
- **A lead, not tested.** In the short 2005 clips the setting found 1 of 21, though the clicks are loud. In the one we looked at, every click is doubled and more clicks follow at once.
- **A trap.** 16 of 73 marked calls in the first half were the very calls that the patterns came from, once as tag tables and once as public sound clips. The same setting wins without them.
- **Next.** Find calls of any kind with a call detector, then use the picture only to judge them. First check it on marked Dominica calls with the detector's own click times.

No listener was tested.

[Failed theories](README.md) · [Log](../../LOG.md) · [Sources](../../SOURCES.md)
