# Plan and method

> Added 25 December 2026, after review: the rhythm-only setting that this plan promised beside the other two is now reported, in [halves.csv](halves.csv) and on the page. It had been scored with them and left out of the first version.
>
> Also after review: 113 of the 345 misdated S9 files that we scanned are, by their [true dates](https://github.com/DenisSergeevitch/whales2human/pull/2700), from 22 days of 2018 that we keep aside for other tests (58 files on 10 days, 55 on 12). So "the same sealed ones left out" below holds by file name, not by true date. The 58 gave 0 matches for diving calls and 3 for decoys at .55 or more; all 345 gave 5 and 8. No setting was chosen on Gulf sound.

**Exploratory.** This plan was written on our own computer on 24 December 2026 and is first public here, after the results were known. The rhythm search had failed before it was written. Two things were fixed before they were scored: the setting of the last test (B, half 2) and the decoys of the full scan (C). Changes are dated below. "User" is the owner, @crimeacs. PLAN.md is the earlier rhythm search, described in [README](README.md#the-earlier-rhythm-search).


Written 24 December 2026, before any score. Asked for by the user: other steps and windows; a pattern in which rhythm and sound match; every confirmed diving call against all recordings; then probabilities.

**Known before this plan.** The rhythm-only search (PLAN.md) fails: Gulf 3.4 five-click matches per 100 h, Gray's Reef 7.2. We have seen its hits in all seas and the pictures of the best.

**Pattern.** FastScan's own recipe: 32 bands (2 to 16 kHz) x 32 time steps, 2-D Haar, strongest signs kept, 2,048 bits, similarity = shared bits / all bits (Jaccard). A confirmed call has no sound here, only click times and one spectrum per click, so its picture is drawn from those. Sound gives the same picture directly.

**A. What does a match say about direction? (tags only)** Wearers' calls with movement and spectra. Each call going down (over 0.2 m/s) is a pattern. For each pattern: of the calls of OTHER whales that match it, how many went down? Compare rhythm only, sound only, both. A probability is learnt on all whales but one and tested on that one (Brier score, calibration by thirds).

**B. Does it find real calls in sound?** Settings: window 0.48, 0.64, 0.80, 0.96 s; start on a click, or every 160, 80, 40, 20 ms; 100, 200, 300 bits kept; coefficients scaled by background or not; rhythm only or with sound.
- To be found: expert-marked quick fives off Dominica, no copies, recordings split in two halves by name hash. Choose on half 1, report half 2 once.
- Must stay silent: Gray's Reef, days split in two the same way.
- Score: share of marked calls found at the similarity that gives 1 false match per 100 h at the reef.
- Rival: the strict rhythm search at its own false rate.

**C. All seas**, best setting only. **Decoys:** each pattern with its gaps put in an uneven order, same spectra. Chance that a match is a real call = 1 - decoys/patterns at that similarity (at the same count of patterns), whole days redrawn. A sea has the call only if patterns beat decoys and the reef.

**Probability of diving** = chance that it is a real call (C) x share going down among matches of other whales (A). It holds for Dominica's clan EC1 only. Elsewhere it is written as "if this call means the same there", because no tag shows it.

Fixed before scoring: patterns in B are the 180 quick fives, in C all 462 calls that went down, each with its own decoy. Settings are chosen on one hour from each reef recording of half 1 at 10 false matches per 100 h; half 2 is then read whole, once, at 1 and at 7 per 100 h. Rhythm only = cosine of the summed loudness over time (finer than bits, so it is not put at a disadvantage).

Changed before any sound score: bits and scaling are varied only for starts on a click; 30 minutes, not one hour, from each half-1 reef recording (28 h), for speed.

**Fixed before the full scan, 24 December (user: run all 462 against every recording).** Setting taken from the tag test, not from sea sound: 0.8 s, start on a click (9 dB), 200 bits, no scaling. 462 patterns against 462 decoys: same clicks and spectra, gaps times 1.35 and 0.65 in turn, total length kept. Every moment (0.4 s) goes to the better of the two; chance of a real call = 1 - decoy wins / pattern wins at that similarity. Kept from 0.35. All recordings of PLAN.md with the same sealed ones left out, plus all Dominica files (there: share of expert-marked calls found). Direction: share going down among the 15 most alike of all 1,156 tag calls, for hits only.

Changed before the scan started: the first decoys were too like their own calls (median .53, max .90). A decoy now has a random rhythm with the same number of clicks, length and spectra, the first of 60 draws that is at most .45 like any of the 1,156 tag calls.

**Choice, 24 December, before half 2 was opened.** Rule (most found at 10 false per 100 h on half 1) picks 0.48 s, start on a click, 200 bits, scaled by background, rhythm and sound. 16 of the 73 marked calls of half 1 turned out to be the very calls the patterns were drawn from; without them the same setting wins (.79; next .72; the setting of the full scan .47). Half 2 holds no such copies (nearest .95 ms). `final.py` reads half 2 whole, once: the chosen setting, with the full scan's setting (0.8 s, 200, not scaled) and the best rhythm-only setting (0.8 s, click) beside it. Reported at 1 and 7 false per 100 h of the reef. Dolphin recordings are read too, as a second silent sea, not used for the choice.

**Added after the second review, 25 December.** Dominica split by source, with six random draws of decoys instead of one (`dom_split.py`; draw 0 is the draw of the scan). Asked for by the owner after he had seen an excess in the CETI recordings, so this is not a planned test.
