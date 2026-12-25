# Amendment of 25 December 2026: fifteen more Norwegian tags, before they are opened for this question

**Why.** The [first score](score-first.txt) was undecided: hazard ×1.14 (0.61 to 2.13) in Norway. An independent check found errors, corrected here, and showed that the real data are noisier than the made-up seas of the gate (standard error 0.30, against 0.20 in the middle world), so a doubling would be found in about 60%, not 85%. More dives are the only honest way on. We knew the first score when we wrote this. For the new dates we have looked only at column names, minutes per tag and the number of dives per tag.

## New data

`Supplementary_data.Rdata` of Wensveen et al. 2025 ([S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)), SHA-256 `aba021b7…`, minute rows of 2019. Only dives in which every row lies in the study team's own baseline set (`fitBool_baseline`). It leaves out the sonar experiments and the second tags sw19_248a and sw19_250b. That gives 198 dives of 15 tags on ten dates. Other tracks used these tags for listener questions and ascents (T-163, T-174, T-191 and others). None joined a whale's own minutes without a buzz to its own ascent.

The rules of the [plan](plan.md) hold with these translations: a buzz minute is `BUZZ_pres > 0`; "ten minutes at 100 m or deeper" uses `depth_first`, because there is no mean depth; there is no share of clicking, so the clicking rule applies to the old tags only.

## Corrections

1. Dominica lacked 17 of 228 paths, which had failed to download without an error (their numbers go up to T245). `build.py` now stops if one is missing. 208 dives instead of 192.
2. The interval counts only units that have a comparison, and is the **wider** of the planned one and a leave-one-unit-out jackknife, both with t on units minus 1.
3. "Leave the hunting depth" was wrong. The rule finds the start of the **last climb to the surface**. Some whales in Norway hunt on in shallower water first.

## Score that decides

One Cox model over **all Norwegian dates, old and new**, risk sets by date. The verdict rules of the plan stay (above or below 1 with p ≤ .05, without any one date, and one minute earlier; "no doubling and no halving" if the interval lies inside 0.5 to 2). A yes also needs the same sign in the new dates alone. The new dates alone are printed first, because only they are unseen. Dominica is scored again with all its dives beside it.

Extra checks, all printed:
- The ascent starts where the study teams' own `state` column begins its last run of "Ascent" in the dive (both Norwegian tables).
- Without dives that the teams mark as following whale predators, pilot whales or other sonar (`UPAS_tsince` or `GMOO_tsince` present in the old table, `UPAS_2h` or `DW_2h` true in the new one). These names are read from the tables; the meaning is taken from the papers' Table 2.

## Gate, again before the score

600 made-up seas per case, now with all Norwegian dates, the corrected Dominica and the wider interval. New worlds: a link that differs between dates (sd 0.5 of the log hazard) around none and around a doubling, and buzzes that stop three minutes before the climb because the whale has already decided (this one shows how much of a yes could come from that, and has no limit to pass). Required in Norway: a doubling found in 80%, also when the link differs between dates; at most 5% false in each direction in rival worlds. A cell within sampling error above 5% is run again with 3,000 worlds, and that run counts. We also print how often "no doubling and no halving" comes out when there is no link. If Norway misses the limits, the new dates are not scored.

**This is the last look.** Whatever comes out is reported. No further Norwegian table with buzzes and depth is known to us.

## Gate passed, 25 December 2026, before the second score

[Output](gate.txt). Norway: a doubling is found in 98% of worlds, in 90% if the link differs between dates, in 85% if one buzz minute in five is missing. No rival world is above 5% in either direction. "No doubling and no halving" comes out in 91% of worlds without a link and in 1 to 3% of worlds with a doubling (14% if one buzz minute in five is missing). A link of ×1.5 is found in 61%. Dominica alone finds a doubling in 72% and is reported beside it.

## Correction after the second score, 25 December 2026

"It leaves out the sonar experiments" above is incomplete. `fitBool_baseline` leaves out each experiment and the 20 minutes after it (Wensveen et al. 2025, section 2.4) but keeps the later hours. 91 of the 198 new dives start after the first exposure of that whale. The old tags have only dives before any exposure. The planned score stands as planned, and the page shows it without these dives. Also, the 15 tags were worn by 14 whales: sw19_253b and 253c are one animal and share one date.
