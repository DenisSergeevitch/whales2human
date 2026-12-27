# The looser cut, one test on the California clips
Written 26 December 2026, before the segmenter heard any of these clips and before the detected calls in them were counted.

**Question.** On Madeira a cut of -2 would have refused 82% of dolphin calls and lost 9% of whale calls, but it was chosen with the answers open. Does it hold on new sound?
**Sound.** DCLDE 2015 ([SDCLDE15](../../SOURCES.md#sdclde15-dclde-2015-california-harps)), 366 clips of 8 s, 7 places off California: 154 sperm whale (5 places), 117 dolphin (55 not named, 40 "UPP", 13 Risso's, 9 Pacific white-sided), 68 "none", 27 beaked whale. This network never heard them. The makers trials and the click detector did, so nothing of those is used here.
**Labels are for whole clips.** A dolphin clip may hold no dolphin sound at one moment; "none" means none was listed.

**Score.** The segmenter ('all', 3 starts, unchanged). Mean of both answers over the frames near a sound that stands out (`stands_out`, as in the teaching; whole clip if there is none), dolphin minus sperm whale. Refused if over **-2**. Nothing is chosen on these clips.

**Passes if all hold (whole clips; ranges redraw place-days):**
1. At least 80% of dolphin clips refused, lower end over 60%.
2. At least 90% of sperm whale clips kept.
3. At least 10 points better in 1 than the simple rival (share above 14 kHz, its cut from the glider, .4975).

**Control that can void a pass: swap.** Background of each clip (its quietest quarter of frames, each band around its own middle) laid under the same 8 "none" clips. If the score then still tells dolphin clips from sperm whale clips at a mean AUC of .60 or more inside places, a pass does not count.
**Shown, no limit:** quietest 2 s; AUC inside places; "none" and beaked whale clips refused; each place and kind.
**Single calls** (call detector, 3 to 12 clicks): if dolphin and sperm whale clips each give 50 calls or more from 10 days or more, rules 1 and 2 must hold for them too. If fewer, they are only described.

**What a pass would not show.** The cut refuses whatever is not clearly a sperm whale, silence and noise too, so "refused" is not "is a dolphin"; the "none" clips show how much. And whole clips are not false calls: cleaning up the Gulf needs its own test and plan.
**After reading:** the clips are used. No second cut is tried as a verdict.

**Made exact before any score, 26 December.** Two sperm whale clips are listed twice (their starts differ by under .5 s, one file name); each is used once, so 364 clips, 152 sperm whale. The first run stopped at the check on this number, before any answer. The call detector finds 1 call in all of them (on used Dominica sound cut to 8 s it finds 19 calls against 18 in the same seconds of the whole file, so the short clips are not the reason). Single calls can therefore decide nothing here: only whole clips do, and this test cannot say anything about false calls.

## Result, read once, 26 December 2026: FAIL, by rule 2
1. Dolphin clips refused 106 of 117 = .91 (.84 to .96), 62 place-days. 2. **Sperm whale clips refused 74 of 152 = .49 (.37 to .60), 23 place-days; .10 allowed.** 3. Rival refuses .04, so 86 points better.
**Swap control .69, over its limit of .60:** a pass would not have counted either. Quietest 2 s .86. AUC inside the 5 places with both animals .88 (.77 to .96), rival .70.
"None" clips refused 63 of 68, beaked whale 26 of 27: the cut refuses whatever is not clearly a sperm whale.
**Description after the verdict (printed by check.py):** of the 74 lost whale clips 51 have neither answer over 0, and 38 have no sound that stands out. A cut keeping 90% of the whales (1.8) refuses 53% of the dolphins, so no single cut would pass. The clips are now used.
**Not shown:** nothing about false calls, as the call detector finds 1 call in these clips.
**Proposed next, not started:** no third cut. A second version that refuses only when it clearly hears a dolphin and may say "not sure", taught with the detector's own false calls and with California and Madeira, both now used. Its final test needs unopened sound.
