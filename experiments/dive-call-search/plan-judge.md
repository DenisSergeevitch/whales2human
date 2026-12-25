[Result](../../theories/failed/dive-call-search.md#find-first-then-judge-works-off-dominica-fails-at-sea) · [First plan](plan.md)

> Copied from our own computer on 25 December 2026, after the results were known. Each part was written there before its scores were read. "User" is the owner, @crimeacs. `tags2018.csv`, `coda-ocean` and other paths are on that computer.

# Find first, then judge: Dominica

Written 25 December 2026, before any score. The user said yes to this test. **Question:** do the chances of "going down" stay right when our call detector gives the click times instead of the experts?

**Detector.** Calls found on 24 December by coda-language/dominica-remine/mine.py in all Dominica recordings (parts/*.json), not run again. Known before: it finds 75% of marked calls exactly on 23 May 2018 (not trained on), 53% on 20 May 2018 (trained on), 36% from boats.

**Judge.** Unchanged: pattern of rhythm and sound, 0.8 s, 200 bits, taken from the sound at the first click; chance = (down among the 15 most alike tag calls + .4) / 16. It uses only the FIRST click of the detector. So a second judge is reported beside it, which draws the pattern from all click times of the call and the spectrum of the sound at each: it feels every wrong click. Main result: the first judge.

**Direction known for:** (a) 89 public clips (S07) that are calls of the tag tables (gaps equal within .5 ms, tag sw061b, whale ATWOOD, 32 down). Reference without this whale and this day. (b) 76 calls of tags of 20 and 23 May 2018 with a direction from echo depth (tags2018.csv, 29 down). These have been scored with expert times before (23 of 23 at 90% or more), (a) never from sound.

**Link.** A detected call belongs to a marked call if it holds at least 60% of its clicks (within 20 ms) and at least half of its own clicks are among them; the best one is taken. Others are "not marked": false finds or calls nobody marked.

**Passes if** all hold, (a) and (b) together, detector times: 1. of the calls said 90% or more, at least 90% went down, with at least 20 such calls; 2. mean squared error at most .03 worse than with expert times on the same calls; 3. error lower than the fast-start rule fed with the same detector times.
**Reported beside:** each of (a), (b) alone; share of all down calls that end up found and said 90%; the same for 23 May alone; all 1,711 marked calls: how often 90% with expert times stays 90%, and the reverse; how many not-marked detections are said 90% or more.
**Limits known now:** one whale in (a), a few in (b), all clan EC1; the detector was trained on 20 May 2018. No Gulf sound is touched.

## Result on Dominica, read once, 25 December 2026
Passed: 51 of 51 calls said 90% or more went down; error .041 v .044 with expert times; fast-start rule .050 (difference -.009, -.030 to +.008 by occasion: not shown better). The 51 come from 7 occasions. The rule "five clicks in under .5 s" alone gives 54 of 54. The detector was trained on the S07 clips and on 20 May 2018, found out after scoring; on 23 May 2018, not trained on: 37 of 37 found, 18 of 18.

## Part two: Gulf calls we already have (locked before the detector has run on them)
**Recordings.** Files of gulf-scan/finds with at least one find of coda score .9 or more, sound in cache/gulf_scan/whole. Left out: held-out dates, sealed list, reserve days, the misdated S9 block.
**Controls.** 1. DCLDE 2011 dolphins, all development files. 2. Gray's Reef: 10 minutes from 60 min into each of the 100 files. Same detector (mine.py's steps, 60 s pieces with 3 s overlap), same judge, all tag calls as reference.
**Counted.** Detected calls of 4 to 12 clicks; "said diving" = chance 90% or more AND first five clicks in under .5 s (both, since the rule did as well as the pattern).
**The Gulf has diving-type calls only if** the share of detected calls that is said diving is higher in the Gulf than in each control, whole days redrawn (95% range of the difference above 0). Per hour is reported too, but the Gulf files were picked for having candidates, so it proves nothing.
**Then by eye, blind:** up to 40 Gulf and 40 control calls said diving, drawn at random (seed 0, one per file), shuffled, names hidden, each marked "looks like a sperm whale call" or not before the names are opened.
"Diving" in the Gulf means only: the call type that goes with diving off Dominica.

## Note added 25 December 2026, before the detector has run on part two (text above unchanged)
The look by eye can only describe, never confirm. On 24 December Claude, judging single clicks from pictures, accepted 57 of 68 wrong sounds (coda-ocean/three/DENSE_JUDGE_PLAN.md). That was clicks, not calls, but nobody has shown that Claude refuses wrong calls. So the number of control calls that get a yes is reported beside the number of Gulf calls, and no Gulf call is named real because of this step.
With the 51 of 51 on Dominica always goes: the fast-start rule alone gives 54 of 54, and the detector was trained on part of these calls.

## Result of part two, read once, 25 December 2026
**Failed.** Said diving: Gulf 17 of 1,847 calls (.92%, 51.2 h), dolphins 119 of 5,569 (2.14%, 32.2 h), reef 1 of 501 (.20%, 16.7 h). Gulf minus dolphins -1.22 points (-2.68 to -.58), Gulf minus reef +.72 (+.01 to +1.36). Per hour .33, 3.69, .06.
By eye, blind, answers saved before the names were opened (look_answers.json, look_key.csv): yes to 3 of 14 Gulf calls, 0 of 40 control calls (39 dolphins, 1 reef). Only 14 Gulf files had such a call. Describes, confirms nothing; whistles in many pictures gave the dolphins away.
Weak step: the detector takes dolphin click trains for calls. An even beat alone cannot be the filter, real diving calls are even too. These Gulf and control files are now used: a repaired detector needs others.
The run compared only the click pairs that are used (separate() in gulf_find.py); same calls on 13 files.
