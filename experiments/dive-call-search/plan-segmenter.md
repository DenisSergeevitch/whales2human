# A segmenter with dolphins as their own class
Written 25 December 2026, before anything was trained or scored. **User:** "dolphins should be part of our classifier segmenter."

**Why.** The call detector takes dolphin click trains for sperm whale calls: 119 of 5,569 "calls" in dolphin sound were said to be diving calls, 17 of 1,847 in the Gulf (coda-language/dive-templates/PLAN3.md).
**What earlier trials teach** (coda-ocean/label/MAKERS_PLAN.md): dolphins learned from whole clips gave .73, .68, .65 and failed. Killer whales taught by exact moments, with the "no" from the same recording, gave .83 for call against no call. Dolphins were never taught by exact moments. The places of those trials are not used here.

**Output.** Every 40 ms two answers, each on its own, both may be true: sperm whale, dolphin. Neither = something else or nothing. "Dolphin" means any toothed whale here that is not a sperm whale and was marked or seen as a dolphin.

**Training sound.**
1. Glider off Mallorca, 2024 (one recorder, both animals, analysts' marks to the second): dolphin clicks and whistles yes inside their marks, sperm whale clicks yes inside theirs; pieces without any mark are "no" for both. In a marked piece, time outside the marks is not taught. Files with a noise name are left out.
2. DCLDE 2011, development files, 40 s from the middle of each: dolphin yes where a sound stands out, the rest not taught; sperm whale no.
3. Dominica, tag of 20 May 2018 and the S07 and DSWP clips: sperm whale yes inside marked calls (clips: where a sound stands out), dolphin no. The rest not taught for sperm whale.
**Against learning the recorder:** each band minus its own middle value in the piece; pieces of different places laid over each other at random level, answers joined; random tilt; the top bands cut at random (far dolphins lose them, some recorders lack them); quiet pieces of every place taught as "no".

**Tests, none of it in training:**
- **T1, glider by day, 5 groups of days, each left out once:** AUC of dolphin moments against sperm whale moments, and of each against unmarked pieces. For looking and for choosing the cut, no verdict.
- **T2, Dominica:** detected calls that match an expert's call, from the tag of 23 May 2018 and the boats. Both were left out of training here; the boats were read by others before.
- **T3, Madeira:** animals seen by people, one recorder for all kinds; no network of ours was trained on it. Step one read it on 24 December, so it is new to the network but not to the project. The call detector runs on it as in gulf_find.py. 6 July 2023 (echosounder) is left out; pilot whales and Risso's are shown apart.

**Use on a call.** Mean of both answers over the frames from first to last click, .1 s more on each side. A call is refused as dolphin if dolphin minus sperm whale is over the cut. The cut is the one that keeps 98% of the sperm whale stretches of T1 and is fixed before T2 and T3 are opened.

**Passes if all hold:**
1. T2: at least 95% of the matched calls are kept.
2. T3: at least 80% of the detected calls in dolphin recordings are refused, lower end by days over 60%.
3. T3: at least 90% of the detected calls in the sperm whale recordings are kept. Only 3 days: a failure counts, a pass is weak.
4. It beats the simple rival by 10 points in 2 at the rival's cut chosen in the same way: share of the energy of the clicks above 14 kHz.
**Control:** the quietest 2 s of each Madeira recording, said dolphin against said sperm whale: if it names the animal at AUC over .60, the result says so.
**Not touched:** DCLDE 2011 evaluation, all sealed Gulf sound. After a pass: the 17 Gulf and 119 dolphin calls are shown with the new answer, as a description, since both are used. A new Gulf test needs other files and the user's yes.

**Made exact before any score (final.py).** "Dolphin recordings" in rules 2 and 4 = all Madeira kinds but the sperm whale, pilot whales and Risso's included; the three kinds are also printed apart. A detected call matches an expert's call by the rule of dominica-remine/score.py. Calls of 3 to 12 clicks. Rule 2's range redraws whole days. Of 20220818_1_Gm, 30 to 150 s is left out (recorder out of the water). The call is judged in the 30 s around it.

**The glider's own ping, checked before any score (ping.py; pointed out by the session that runs the coda hunt).** Steady tone at 16 to 20 kHz, about .4 s, every 2 s. Pieces with 3 pings or more, mean over the 17 days that have all groups: dolphin 67%, sperm whale 65%, unmarked 63%. So it hardly tells the groups apart and nothing is masked. Control added: T1 is read once more on pieces without any ping found.
**Madeira, earlier uses:** step one read it on 24 December, limits.py looked at its sperm whale trains, round two of the click detector was scored on it. No network was trained on it as far as two sessions can see.

## Result, read once, 25 December 2026
**T1:** dolphin against sperm whale .980 on left-out days (.977 without ping, .977 inside days), high-pitch rival .677. Dolphin against unmarked .919, sperm whale against unmarked .952. Cut 2.42 keeps 98% of the whale stretches and refuses 76% of the dolphin ones.
**Final test: FAIL, by rule 2.** 1. Dominica kept 268 of 268. 2. **Madeira dolphin recordings refused 18 of 50 = .36 (.19 to .48), needed .80.** 3. Madeira sperm whale recordings kept 81 of 81. 4. Rival refuses .24, so 12 points better.
**Control over its limit:** quietest 2 s name the Madeira animal at AUC .99 (4 whale recordings): faint clicks or knowledge of the setting, not decided.
**Description after the verdict (after.txt):** the answers rank dolphin calls over whale calls at .93 on Madeira, .99 against Dominica; a cut of -2 would have refused 82% and lost 9% (Madeira) and 1% (Dominica). Chosen with the answers open: a hint only. Madeira is now used.
**Proposed next, waits for the user:** cut -2 fixed, one test on the 366 California clips (raw/sperm.csv, DCLDE 2015; read before by the makers trials, never by this network). The Gulf calls were not looked at with the new answer, since that was meant for a pass.
