# Plan: after a slow click on the climb, does the caller hunt more on its next deep dive?

25 December 2026 · owner [@aklto](https://github.com/aklto) with Claude Code (Opus 5.5) · branch `slow-click-rest` · lane: Stage 3, Caller.

**This plan is committed before the six test whales were scored. Their outcomes have not been read.** Everything about the development tags below is exploratory.

## Progress check this could pass

Stage 3 **CALLER**, check **held** (level 1 → 2). It passes only if the rule below gives **HELD** on the six test whales: a rule recorded in advance holding on recordings not used to choose it. A NOT HELD or NO DECISION leaves the bar where it is.

## Question

A male sperm whale makes a slow click while climbing at the end of a deep dive. Does that forecast what **the caller itself** does on its **next deep dive**, beyond what its current dive already tells: specifically, does the next deep dive have **more feeding buzzes**?

- **Acoustic distinction:** a slow click of the tag wearer in a climbing minute of the dive, or none.
- **Caller:** the tag wearer. Slow clicks are the wearer's own as marked by the source authors (Oliveira's thesis marks wearer slow clicks by arrival angle, [S378O](../../SOURCES.md#s378o-male-slow-clicks); the S300F auditors mark the wearer's slow clicks). No listener is involved.
- **Prediction time:** the surfacing row that ends the case dive (first minute row at 10 m or shallower). Everything used to predict is known then.
- **Behaviour and horizon:** number of buzzes in the next dive that reaches 100 m, however long the surface interval before it.
- **Unit:** a deep dive. Score per whale (see below).
- **Expected direction:** more buzzes after a marked dive (chosen on development tags).
- **Strongest rival:** the whale's state carries over from dive to dive (dive-to-dive persistence, cf. open [#2961](https://github.com/DenisSergeevitch/whales2human/pull/2961) on S429C): a dive with a slow click on the climb may differ in duration, depth, climb speed or feeding, and the next dive resembles it. Hence the rival model. Other named rivals: time since the tag went on (tagging and sonar sessions change dives) and sonar sessions, tested as secondaries; the circle reading of the thesis figure.

## Data

Repairs: no pitch, roll or heading is used. Depth is `depth_first` of the S148M/S160W minute tables as read by T-2258 [tables.py](../slow-click-hunt-over/tables.py); no compass or posture repair applies (not S06).

- **Development (rule chosen here; already examined by others):** 28 tags of 2016, 2017 and 2019 off Andenes. Slow clicks from Appendix B of [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) pages, minute tables from [S148M](../../SOURCES.md#s148m-norwegian-minute-records) (2016–2017) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (2019), read and clock-aligned by T-2258 [development.py](../slow-click-hunt-over/development.py) unchanged (a page is kept when its middle depth difference is at most 10 m; sw16_131a is left out by that reading as in T-2258). These same tags were the development set of T-2258 and T-2212, whose plans say they also tried "the next dive and the rest" there without reporting numbers.
- **Test (scored once):** the six males of Figure V.2 of Oliveira's thesis ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)): sw05_196a, sw05_199a, sw05_199b, sw05_199c (18 July 2005), sw10_147a, sw10_149a (May 2010), with S148M minute tables, read by T-2258 [test.py](../slow-click-hunt-over/test.py) and [thesis.py](../slow-click-hunt-over/thesis.py) unchanged (circles settled on the depth curve; the sound gap of sw05_199c removed; sound counted only up to the end of the drawn curve). **These six whales were the test of [T-2258](../../discoveries/slow-click-hunt-over.md)** for whether the caller hunts again *in the same dive*. Their next dives and buzz counts after surfacing were not part of that score and have not been read by me. They are the only males with public slow-click times outside the development set. None of these recordings overlap the development tags (different years). The three 2005 tags of day 199 are three different whales tagged on one day, possibly in one group; they are counted as three whales, as in T-2258.
- Inputs verified against [inputs.sha256](../slow-click-hunt-over/inputs.sha256) of T-2258: `appB.pdf`, `thesis.pdf`, `Manuscript_mtab_etab.Rd`, `2019.Rdata`, and the page files made with poppler (`p106.svg`, `pages/N.svg`) all match.

## Rules

Constants are in [rest.py](rest.py).

1. **Dives.** As T-2258 `rule.dives`: runs of minute rows deeper than 10 m, with a row at 10 m or shallower right before and right after, at least 2 rows; a row step other than 60 s (±5 s) or a missing depth breaks a run. A **deep dive** reaches 100 m.
2. **Case dive.** A deep dive with at least one heard climbing moment by T-2258 `rule.moments` (depth ≥ 30 m, risen ≥ 18 m since the previous row, sound usable for every remaining row of the dive), and a next deep dive in the record with contiguous rows (60 s steps, no missing depth) from surfacing to its start. Others are counted as left out by reason.
3. **Marked.** A case dive is marked if a slow click of the wearer falls within the minute of any of its climbing moments (T-2258 `rule.marked`). Otherwise unmarked.
4. **Outcome.** log(1 + number of buzzes) of the next deep dive, only if every minute of that dive had usable sound (`nBUZZ`/`BUZZ_pres` not missing and, for the test whales, inside the drawn curve). Case dives without it are dropped from the score.
5. **Rival.** Ordinary least squares on development case dives: outcome on (a) log minutes of the case dive, (b) its maximum depth / 100 m, (c) climb speed over its last 3 rows before surfacing, m/min / 10, (d) log(1 + buzzes in the case dive), (e) log(1 + minutes from its last buzz to surfacing, capped at 60; 60 without a buzz), plus one intercept per whale; the slow flag is **not** in the model. The five coefficients are frozen from development (printed by [power.py](power.py): −0.025, 0.048, 0.017, 0.251, −0.083 rounded; `score.py` refits them from the development inputs, deterministically).
6. **Score.** On each test whale with at least one marked and one unmarked case dive: residual = outcome − features · frozen coefficients; d = mean residual of marked minus mean residual of unmarked dives (the whale's own baseline cancels). Score = mean d over whales.
7. **Chance.** (i) Whale-level: one-sided exact sign-flip of the d values. (ii) Dive-level: roll each whale's sequence of slow flags by a random offset along its own list of case dives, 20,000 draws, seed 1, one-sided.
8. **HELD** if all of: at least 5 whales qualify and at least 10 marked dives; score > 0; sign-flip p < .05; roll p < .05; score still > 0 after removing any one whale. **NO DECISION** if fewer whales or marked dives. Otherwise **NOT HELD**.
9. **Secondary, not deciding:** the next dive's log minutes; the rival plus hours since the first table row (fitted on development); only case dives whose span from case-dive start to end of next deep dive has no listed sound session (S148M `Session` in sonar, silent pass, killer-whale or noise sets, as T-2258 `tables.py`); without sw05_196a; no rival (raw within-whale difference); circles placed by the clock alone.
10. **Abstain** on whales without both kinds of case dive; they are listed, not scored.

## What would make it fail

NOT HELD as defined. With the effect as large as on development, six whales drawn from the 20 development whales pass the whale sign test in about 23% and both chances together in about 11% of draws ([power.txt](power.txt)). **The test is weak: a miss would leave the question open, not answer no.** A pass with a whale count of six is still thin, as the T-2258 review noted; it would need the "transferred" check elsewhere.

## Development record (exploratory, all tries)

On the 28 development tags, with the same rival approach ([dev.txt](dev.txt), [dev2.txt](dev2.txt), [dev3.txt](dev3.txt)):

| Outcome tried (in this order) | Whales | Up : down | Mean d | Sign-flip p (up) | Roll p (up) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Log minutes at the surface before the next deep dive (my first question) | 20 | 10 : 10 | +0.124 | .15 | .06 |
| A surface-minute slow click and a deep dive within 5 min (7 seen, 7.3 expected) | 17 | 4 sooner : 7 later | | .83 (sooner) | |
| Next deep dive, log minutes | 20 | 13 : 7 | +0.089 | .005 | .033 |
| Next deep dive, max depth | 20 | 10 : 10 | +0.101 | .41 | .44 |
| **Next deep dive, log(1 + buzzes)** | **20** | **13 : 7** | **+0.262** | **.004** | **.022** |

The first question (surface time) was the one claimed; it showed nothing on development and six whales would pass its test in about 3%, so it was dropped before any test whale was read. The buzz outcome is the strongest of five tries, so its development chance is not evidence.

## Closest open PRs (searched open-prs.tsv for slow click, next dive, surface interval, dive duration, S148M, S300F, S429C)

- [#3045](https://github.com/DenisSergeevitch/whales2human/pull/3045) (T-2748), [#2967](https://github.com/DenisSergeevitch/whales2human/pull/2967) and [#3019](https://github.com/DenisSergeevitch/whales2human/pull/3019) (T-2122): slow clicks and listeners / detection on passive recorders. Not the caller's own next dive.
- [#2080](https://github.com/DenisSergeevitch/whales2human/pull/2080): slow-click timing and Weber's law on arrays. Sound, not behaviour.
- [#2961](https://github.com/DenisSergeevitch/whales2human/pull/2961) (T-2961): dive-to-dive persistence of depth and click pace on S429C tags. This is our rival; it does not use slow clicks.
- [#2973](https://github.com/DenisSergeevitch/whales2human/pull/2973), [#2928](https://github.com/DenisSergeevitch/whales2human/pull/2928): dive duration and click pace on S429C. No slow clicks.
- Merged parents: [T-2258](../../discoveries/slow-click-hunt-over.md) (same dive, same six test whales), [T-2212](../../theories/failed/slow-click-climb.md) (climb speed), [T-1870](../../theories/failed/slow-click-surfacing.md) (passive recorders).

## Commands

```sh
D=~/whales-data/S300F-slowrest      # appB.pdf, thesis.pdf, Manuscript_mtab_etab.Rd, 2019.Rdata, p106.svg, pages/
E=experiments/slow-click-rest
python3 -I $E/score.py blind $D/pages $D/Manuscript_mtab_etab.Rd $D/2019.Rdata $D/p106.svg > $E/blind.txt
python3 -I $E/score.py score $D/pages $D/Manuscript_mtab_etab.Rd $D/2019.Rdata $D/p106.svg > $E/score.txt
```

The blind run prints counts of case dives per test whale without any outcome. The score is run once.

*26 December 2026: nothing above has changed since `120152a72`, before the score. Three statements above are corrected on the [result page](../../theories/failed/slow-click-next-dive.md#corrected-after-review): whose slow clicks the development pages mark, what had been read of the test whales, and the development numbers, which rest on a 2019 table with missing feeding marks.*

*26 December 2026, after a second review: two more statements above are corrected there. For 95 of the 585 scored development dives the climb lies outside the plots that show the slow clicks. They were wrongly counted as unmarked. And other males have public slow-click times, though not assigned to the wearer.*
