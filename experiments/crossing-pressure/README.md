# A second whale is a moving pressure reference

[T-2863](../../theories/current/dive-risk.md) · [#3735](https://github.com/DenisSergeevitch/whales2human/pull/3735) · 27 December 2026 · @ormeilu with Codex · [first plan](https://github.com/ormeilu/whales2human/blob/c517bfd7706d41c49376695c32760d1a82b8a393/experiments/crossing-pressure/plan.md) · [method and dated notes](plan.md)

**None of four crossings after exclusively non-focal marks passed both checks.** One lacked a usable body angle and could still pass. The other three failed at least one check. The [movement question](../../theories/current/listener-summary.md) remains open. These records cannot tell us whether a wave, shared swimming or the wearer's own dive preparation explains a particular change in pressure.

## What moved?

[T-2863](../../theories/current/dive-risk.md#issue-first-then-score) forecast a crossing of 10 m in the next ten seconds. Nine forecast windows with a coda end listed in the preceding minute had such a crossing. None reached 200 m in the allowed time. [#3188](../recheck-surface-run-coda/) checked whether the sound belonged to the current shallow spell. We checked the **movement** in the full T-2863 reissue.

At the last observed pressure sample both the wearer B and the reference must be shallower than 10 m. Give a common disturbance credit for the entire positive pressure rise on the reference. Does B still reach 10 m within the original run and forecast window? Did B point down at least 5° in each of the three seconds before crossing, using [a fixed axis](../../discoveries/drifting-posture.md) within one estimated tag position? One crossing must pass both. A measured failure of either check rules that crossing out under the screen. Missing evidence alone leaves it open.

| Recent marks | Scored windows | Crossed without reaching 200 m | Pressure pass / tested | Tilt pass / tested | Both pass | Fail | Unresolved |
|---|---:|---:|---:|---:|---:|---:|---:|
| Any | 259 | 9 | 2/4 | 2/4 | 1 | 4 | 4 |
| All labeled non-focal | 78 | 4 | 1/2 | 0/2 | 0 | 3 | 1 |
| Non-focal and no own or unknown end in five minutes | 55 | 3 | 1/1 | 0/2 | 0 | 2 | 1 |
| No listed end | 8,010 | 21 | 4/6 | 16/17 | 4 | 3 | 14 |

Rows two and three are nested subsets. There were 32 individual crossings in 30 windows. For 12 windows we lacked a paired clock on the frozen roster (085 and 100), for eight more the reference failed the depth limits. The extra [photograph clocks](../../theories/current/tag-names.md) for 061a and 090c have roughly five seconds of uncertainty and were outside this replay. Nine windows had no continuous calibrated axis for B. Pressure and tilt were **both observable in only one of nine** cued windows and five of 21 others. Their pass rates cannot be compared as if observation were complete.

The nine windows span seven return periods on three recording dates. The table follows each tag in time order. Period letters are local to the tag. A dash means missing. Tilt is the least downward of three one-second medians. Durations are a post hoc count of consecutive seconds at depths ≥10 m, including time beyond the forecast.

| Date in 2015, tag, period | Only non-focal | Seconds ≥10 m | Residual peak in bin (m) | Tilt (°) | Screen |
|---|---|---:|---:|---:|---|
| Mar 2, 061b A | no | 52 | — | — | unresolved |
| Mar 2, 061b A | yes | 106 | 9.09 | — | fail |
| Mar 26, 085a A | no | 188 | — | −16.3 | unresolved |
| Mar 31, 090a A | no | 145 | — | — | unresolved |
| Mar 31, 090a B | no | 57 | 10.34 | −15.2 | pass |
| Mar 31, 090a C | no | 200 | 9.43 | — | fail |
| Mar 31, 090b A | yes | 24 | — | −1.9 | fail |
| Mar 31, 090b A | yes | 2 and 18 | — | −1.5 and +3.4 | fail |
| Mar 31, 090b B | yes | 212 | 10.13 | — | unresolved |

The prediction required an exclusively non-focal pass in **both** possible-wearer groups. Even admitting the unresolved 090b case leaves 061 with zero. Dropping 061 leaves zero to one passing periods out of two, dropping the linked 078/085/090 group leaves zero of one. This fails the planned test. Two groups cannot bound a population response. The five-minute exclusion removes the only 061 non-focal case.

**The sole cued pass included a wearer mark.** B already met the movement guard at issue and had a sustained tilt 30 seconds before the crossing. Among the four cued windows with readable pitch, two met the movement guard at issue and zero before the earliest listed onset. Moving onset one second earlier flags the 24-second case, one second later flags none. For the other five, pressure alone rose at least 1 m over five seconds before onset in three and at issue in three. The 061b non-focal case had already gained 1.14 m before onset. Removing the [two 061b marks with missing clicks](../../theories/current/ending-sound.md) changes zero cue flags.

**Why subtraction cannot diagnose waves.** Moving the reference −1 or +1 second switched zero pressure decisions on 10 and 9 common windows. At +1 second the 200-second case loses its reference and becomes unresolved. Shifts of −60 and +60 seconds switched 3/8 and 2/6 respectively. The aligned reference was itself tilted down in all three readable pressure failures, with the fourth angle unavailable. In a [post hoc check](plan.md) subtracting only variation about the reference's centered 31-second mean left nine of ten above threshold versus six with the whole rise. Only the 061b non-focal crossing still failed (9.59 m). That run later reached 15.11 m. Neither subtraction establishes a physical wave or an erroneous reading. Companion motion, different wave phases, sensor filtering, clock drift and a tilt that began earlier all remain plausible. The reference need not be the caller.

## What depends on those outcomes?

The replay issued 8,334 forecasts. The same 65 without full follow-up remain unscored, all without a recent listed end. Bridging [known pressure faults](../../tools/s06.md) changed zero keys or outcomes. The 100 deep crossings and 8,139 non-crossings stay fixed. For the 30 shallow windows only, ask what the **same predictions** would score if a failed screen meant no crossing. No refit or redistribution of weight. The range allows each unresolved window either outcome. It is a sensitivity range, not a confidence interval.

| Gain in joint bits per 1,000 forecasts | Original | Switch pressure failures only | Switch all measured failures | Also vary unresolved |
|---|---:|---:|---:|---:|
| Any end, 8,269 scored | +0.327353 | +0.155527 | +0.171178 | −0.265472 to +0.311626 |
| Five-minute exclusion, 7,459 scored | −0.029471 | −0.029475 | −0.014452 | −0.024230 to +0.031575 |

The first row switches four pressure failures or seven failures overall (four cued, three others), leaving 18 unresolved. The second switches two or five, leaving 15 unresolved. The pressure-only column is an additional breakdown after scoring. Binary deep gains remain −0.108864 and −0.037433. With fixed predictions and all measured failures switched, removing 061 gives +0.167557 in row one and −0.007281 in row two. Removing the other cued component gives +0.190199 and −0.023623. Uncued pass/fail/unresolved counts by year and day are 14-119 1/0/0, 15-061 0/0/1, 15-085 0/0/5, 15-090 2/2/2, 15-091 1/0/0, 15-100 0/1/5 and 16-133 0/0/1.

[T-2642](../../theories/current/largest-hidden-effect.md) uses a different outcome. Among 29 comparable bins (133b omitted), one 061b exit on its mean-pressure clock reached 50 m before returning. Its last still second was 26 seconds before the forecast, without a listed non-focal end in the preceding 120 seconds. That bin is unresolved here. **None of the seven switches touches that exit.** No T-2642 count or [own-history bound](../departure-own-history/) changes.

These are reused, retrospectively labeled encounters. A non-focal label cannot identify A, a missing annotation cannot establish silence, and possible echoes, masking, uncertain travel time and conflicting roles prevent an inference of hearing. A new test needs simultaneous independent sea-pressure measurements, stable calibrated posture, continuous audio and verified caller arrivals on fresh dates. Match the wearer's earlier movement and calling before asking whether a cue improves a forecast issued before tilt.

## Replay

From the repository root use Python 3.12 (tested 3.12.13), NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0, assertions on. Keep output private. D contains only the named MATs under S06/ and retag.csv as in the [plan](plan.md). The Gulf ZIP is unnecessary.

```sh
python3 -I experiments/crossing-pressure/audit.py "$D"
python3 -I experiments/crossing-pressure/check.py "$D"
```

Expect 5 passes, 7 failures and 18 unresolved. Codes 1, 0 and −1 respectively. The second program calls the first, independently enumerates the 8,334 keys, cues and outcomes from raw records, rechecks all 32 crossings with scalar tilt and rounded clock offsets on the affected dates, works backwards from 50 m, and recomputes both joint score ranges with explicit weights to 1e−10. It shares the fitted probabilities and calibration table. No manual scoring.

The Dominica Sperm Whale Project collected the records. Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen released [S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0. Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant supplied [S19A](../../SOURCES.md#s19a-retagged-deployment). For the optional manual locator check compare the tag and duration on lines 52 and 129 (header 1) with Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) pinned dialogues. Neither table has clear separate data terms. [Wear estimates](../../SOURCES.md#s1821w-wear-estimates) by @yesetsissenov, [axes](../nose-axis/stays.csv) by @sergey-nechaev. No source rows redistributed.
