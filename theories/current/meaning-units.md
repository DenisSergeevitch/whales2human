# T-NEW · Does the fast diving call mean the same in every Dominica family? Passed a family rule in the top 60 m, on about five whales; not separated from depth

**The rule written down first passed in three of four families, but only on the strength of the top 60 m and about five whales.** A call that starts fast went with going down in families F, S and U as strongly as in family A, where the rule was set. In J it points the same way but too weakly to pass. The rule asked for depth and time since leaving the surface to be held equal. The type is read from the clicks alone (first to fifth click in under 0.5 s), not from a label, so a family with another fast call counts too. **What was known before the plan:** T-1947 had reported the pooled result on these very tags, including FORK (all of U) with 33 of 33 fast calls going down, and the cutoffs (0.5 s from W02, 0.5 m/s from T-1947) come from studies of the same tags. So this "rule written down first" is not blind to the outcome. It is an internal split of seen data.

**Two things make this much smaller than it sounds.** (1) Most "families" here are one or two whales: U is FORK alone, F is PINCHY and TWEAK, and S is SAM and TBB. The bootstrap resamples excursions, not whales, so its intervals treat one whale's dives as independent. Families F and U also share two days. So three families come to five whales, and U's interval is about one whale. (2) The difference lives in the top band, 10 to 60 m. Below 60 m the wearers of F, S and U make most calls while going down, whatever the type (39 of 45, 85 of 90 and 40 of 40), and the test there has few slower calls left to compare. Without that band the same rule fails. So this does not separate the call from the depth.

2026-12-26 · exploratory re-check across groups, reused tags · @aklto with Claude Code (Claude Opus 5.5) · [Plan, committed before the score](../../experiments/meaning-unit-descent/plan.md) · [Score](../../experiments/meaning-unit-descent/results/score.txt) · [Recount](../../experiments/meaning-unit-descent/results/recount.txt) · [Replay](../../experiments/meaning-unit-descent/README.md) · [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) · Parent: [T-1947](way-down.md)

## Why ask

Stage 6 of the progress bar asks for calls whose meaning holds *across situations and groups*. Off Dominica [T-1947](way-down.md) found that 5R1, and any call with a fast start ([W02](../../discoveries/dive.md)), is made on the way down. It pooled 15 whales and counted them whale by whale. It never asked family by family, and it matched on depth only. Families differ in their calls: FORK of unit U makes no 5R1 at all. If the "meaning" belongs to one label, it cannot travel to a family without that label.

## What was counted

Wearer codas (`Focal` 1) of the S19A tags, 2014 to 2016, read against the depth of the same tag (no join between clocks). 1,423 rows. Left out: 102 credited to two wearers (T-1947's rule), 25 after a tag came off, 409 made shallower than 10 m, where calls are often not listed. 887 kept, 830 of them in the five scored families (N, ZZZ and one call of `sw114a` are not in the plan's lists). *Found after the score:* `sw114a` (SOPH, unit J) was missing from the plan's list of J by oversight. Its one kept call is a slower 4R2 at 319 m, going up. With it J's log odds ratio is 1.291 instead of 1.283, and J still fails ([recount-114a.txt](../../experiments/meaning-unit-descent/results/recount-114a.txt), added post hoc after review).

- **Going down:** depth 10 s later minus 10 s earlier, over 20 s, above 0.5 m/s. Pitch was not read, so the drifting tag frames do not matter.
- **Held equal:** 9 strata of depth (10–60, 60–250, 250 m and deeper) by time since the whale went below 10 m (under 1 min, 1–3 min, longer). Mantel–Haenszel odds ratio with 0.5 added to each cell. Uncertainty from 2,000 resamples of whole excursions below 10 m.
- **Rule set on A:** a family passes if its log odds ratio is at least half of A's and its bootstrap 2.5% bound is above 1.

## Result

| Family | Whales with fast calls | Fast calls going down | Slower calls going down | Odds ratio | 95% (excursions) | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| A (rule set here) | ATWOOD, FRUIT, SOURSOP | 82 of 83 | 71 of 217 | 27.8 | 4.7 to 111 | development |
| F | PINCHY, TWEAK | 35 of 36 | 4 of 67 | 8.7 | 3.0 to 13.7 | **pass** |
| J | JOCASTA, SOPH | 41 of 41 | 35 of 75 | 3.6 | 0.5 to 39 | fail |
| S | SAM, TBB | 86 of 86 | 2 of 35 | 62.6 | 10.1 to 437 | **pass** |
| U | FORK | 33 of 33 | 12 of 157 | 26.0 | 1.8 to 47 | **pass** |

Needed: log odds ratio ≥ 1.663 (half of A's 3.326). J has 1.283. **3 of 4 pass, none on the wrong side: "held across families (exploratory)" by the plan.** A separate program ([recount.py](../../experiments/meaning-unit-descent/recount.py), pandas, own matching and bootstrap) gives the same counts, odds ratios and verdict. Its bootstrap uses another seed, so its lower bounds differ: A 3.96, F 3.00, J 0.51, S 11.00, U 1.81. U's bound, 1.8, is close to 1. *Added post hoc after review:* the recount now also covers the two sensitivities, with the same verdicts: without 10–60 m it fails ([recount-no-band.txt](../../experiments/meaning-unit-descent/results/recount-no-band.txt)), and at 0.3 m/s it holds ([recount-v03.txt](../../experiments/meaning-unit-descent/results/recount-v03.txt)). These runs check the input checksums. The label map is not recounted. The depth and time edges (10/60/250 m, 60/180 s) were set in the plan without a stated reason. After the first-descent count, the plan used no later-descent stratum.

**J fails because of SOPH.** On `sw100b` SOPH made 14 fast calls, all going down, and 15 slower calls, also all going down (odds ratio 0.68). JOCASTA alone has 27 of 27 against 0 of 30. LAIUS makes no fast call.

### The checks around it

| Check (does not change the verdict) | Result |
| --- | --- |
| Label instead of clicks: "is it 5R1?" (A's commonest fast label, 56 of 83) | Inconclusive. U abstains with no 5R1 at all and F abstains with too few other calls; S passes, J fails. The label does not travel to FORK; the fast start does. |
| Going down above 0.3 m/s | Same verdict, same three families. |
| **Without the 10–60 m band** | **Failed.** F and S abstain (4 and 7 slower calls left), U fails (odds ratio 1.6: FORK's 12 slower calls below 60 m are all going down), J fails. |

So the result is that FORK, PINCHY, SAM, TBB and JOCASTA use a fast call almost only when going down and slower calls when not, and that this holds in the top 60 m. Deeper, the wearers of F, S and U call mostly on the way down whatever the type, so the type has little left to tell apart.

## What it does not show

- **Not `held`, not `transferred`.** Every tag was used by T-1947. Other seas have not shown it: [Gulf](../failed/gulf-fast-start.md) (does not carry over), [Pacific](pacific-fast-start.md) (undecided).
- **Families are few whales.** U is one whale on three tags. Two families share days (19 and 31 March 2015).
- **Not separated from depth.** The test that would separate them, below 60 m, has almost no slower calls.
- **Nothing about listeners.** That a type goes with a movement does not show that another whale reads it.

## Closest work

[T-1947](way-down.md) (same tags, pooled and by whale, matched on depth only), [F04](../failed/dive-state.md) (all types, dates split), [T-2742](setting-dive.md) (dive stage and shared types), [T-2597](quick-call-at-surface.md) (a family at the surface), [T-3049](dive-call-islands.md) (the call on other islands, no depth). Open: [#356](https://github.com/DenisSergeevitch/whales2human/pull/356) (W02: the fast onset loses its forecast advantage once continuous descent speed is known; same tags, forecast of absence, not type against movement by family), [#937](https://github.com/DenisSergeevitch/whales2human/pull/937) (W05: fast openings and the paired listener's departure; listener outcome), [#3281](https://github.com/DenisSergeevitch/whales2human/pull/3281) (type and surface activity, same families, not found), [#3120](https://github.com/DenisSergeevitch/whales2human/pull/3120) (table of diving calls), [#2847](https://github.com/DenisSergeevitch/whales2human/pull/2847) (diving calls at sea, no depth), [#3269](https://github.com/DenisSergeevitch/whales2human/pull/3269) (own descent coda and hunt length), [#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) (1+1+3 rate below the surface).

## Next

A family tag with calls listed below 60 m that are not made going down, or tags from a second population with depth. The rule here is frozen: odds ratio at half of A's, with depth and time strata.
