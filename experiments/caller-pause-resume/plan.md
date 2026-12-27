# Plan · Does a whale's own coda in a deep pause tell that its search clicks start again?

Branch `caller-pause-resume` · owner @aklto with Claude Code (Opus 5.5) · plan written 2026-12-26, before any outcome below was computed.

## Stage and check

**Stage 3, Caller, check "held"** (now 1 of 4). The check passes only if all four conditions in [Pass rule](#pass-rule) hold on the later dates. Anything else leaves the bar where it is.

## Question

A hunting sperm whale clicks regularly (search clicks) and sometimes falls silent at depth. Sometimes, in that silence, the tag picks up a coda credited to the tag wearer. **When the wearer makes its own coda during a pause in its regular clicks at 100 m or deeper, does its regular clicking start again within the next 30 s more often than at equally deep, equally long, equally old pauses without an own coda?**

- Acoustic distinction: an own coda (S19A `Focal` = 1) starting in the 10 s before the forecast time, against none.
- Caller = recipient = the tag wearer. Behaviour: the wearer's regular clicks start again. Horizon: 30 s.
- Prediction time: each forecast time t on a 5 s grid. Only information at or before t is used.
- Expected direction: not fixed in advance. The sign is whatever the development fit gives (see [Model](#model)). The later dates test that fitted sign and size.
- Unit: a grid time. Grid times in one pause share a whale and a state, so uncertainty is resampled over **pause episodes** (all grid times sharing the same last regular click), and every result is also given per date.

**Strongest rival:** the wearer's state alone: depth, vertical speed, time into the dive, how long it has been silent, how much it clicked just before, how deep it has been, and whether another whale's coda was just heard. A coda may only mark a short social pause that this state already tells apart from the end of the hunt. A heard coda in the rival also separates "any coda nearby" from "its own coda".

## Data (all read from `~/whales-data`, none published)

| Source | File | Use |
| --- | --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | `dswp-2014-2016-retagged-maor-2025.csv` | `Tag`, `Date`, `TsTo`, `Duration`, `Focal`, `nClicks`, `ICI1..`, `TagOnTime` |
| [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) | `clall.txt` | wearer click times (column 2) and depth (column 4) of the 21 Dominica tags |
| [S06](../../SOURCES.md#s06-depth-and-posture) | `sw*prh*.mat` | depth `p`, rate `fs` only |

SHA-256 of all inputs are written by the program into its output and committed in `inputs.sha256`.

**Depth repair.** Depth is read with [tools/s06.py](../../tools/s06.md) `loadmat(..., repair=["faults","end"])` (pressure faults bridged, record ends where the tag came off). Pitch, roll and heading are **not used**, so the compass repair ([compass-repair](../../discoveries/compass-repair.md)) and the posture drift ([drifting-posture](../../discoveries/drifting-posture.md)) do not apply. Rules copied from [T-2152 dominica.py](../coda-then-hunt/dominica.py): depth at whole seconds i is the sample nearest to i·fs; on sw15_091a 11 s are missing after 6,433 s and are filled with the last depth, and clall times after 6,433 s get +11 s; sw15_078c is cut at 16,346 s; clall rows with depth `NA` are dropped; a tag is left out if the median |S06 depth − clall depth| at its clicks exceeds 20 m.

**Clock.** S19A `TsTo`, clall times and S06 samples are all seconds of the same tag record (as in T-2152). The program reports, per tag, the median depth difference at clicks (a clock test) and the number of clall clicks beyond the depth record (clicks that find no depth partner).

**Regular click.** A clall click that does not fall inside [TsTo − 0.05 s, TsTo + Duration + 0.05 s] of any S19A row of the same tag (own or heard). The number removed is reported.

## Dates

- **Development (fit only):** 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31 ([which recordings count](../README.md#which-recordings-count)).
- **Later (scored once):** 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-12 (sw16_103a), 2016-04-24, 2016-05-12, 2016-05-13.
- Already examined by me before this plan: only a cue-side count (no clicks after any coda were looked at): own codas at ≥ 100 m that start 10 to 600 s after the last regular click of the same dive. Development 76 (sw15_061b 44, sw14_114b 16, sw15_078b 7, sw14_106b 5, sw15_090a 3, sw14_106a 1); later 40 (sw16_103a 15, sw15_100a 10, sw16_133a 10, sw15_091a 5). 41 clall clicks fall inside some coda window.
- The later dates were used before for other outcomes (W02 dive, F04, T-2152 descent starts on all 21 tags, #3269 hunt length, #3270 vertical speed, #3254 deep stay). No study has read whether regular clicks start again after a deep pause with an own coda. These dates are therefore not new encounters: a pass is "held" on recordings not used to choose the rule, not a biological replication.

## Who qualifies

For each tag with depth and S19A rows:

1. **Coverage:** t between the first and last S19A row of that tag (own or heard), t − 120 ≥ 0, t + 30 ≤ last second of the depth record.
2. **Dive:** a maximal run of seconds with depth > 10 m. Dive start = the last second at ≤ 10 m before it. A record that begins below 10 m has no dive start before that point: those seconds do not qualify.
3. **Grid:** t = 5, 10, 15, … s of the tag record.
4. t qualifies if depth(t) ≥ 100 m, t is inside a dive, at least one regular click of this dive lies before t, and the last regular click at or before t is L s before t with **10 ≤ L ≤ 600**.

## Outcome, cue and rival

- **Outcome Y(t)** = 1 if at least one regular click falls in (t, t + 30], else 0.
- **Cue O(t)** = 1 if an own coda (`Focal` = 1) starts in (t − 10, t].
- **Rival features** (standardised with development means and SDs): depth(t)/100; vertical speed (depth(t) − depth(t − 10))/10 in m/s, positive downward; ln(t − dive start); ln L; ln(1 + regular clicks in (t − 120, t]); ln(max depth of the dive up to t); heard coda indicator (a `Focal` = 0 coda starting in (t − 10, t]).

## Model

Logistic regression with an L2 penalty λ = 1 on the standardised slopes (intercept free), fitted by Newton steps to convergence (gradient < 1e-9). **Rival** = intercept + the seven features. **Full** = rival + O. Both are fitted on development grid times only, then frozen.

## Score

G = Σ over later grid times of [log p_full(Y) − log p_rival(Y)], in nats (natural log). Also reported: G per later date and per tag, G over cue grid times only, mean predicted and observed Y with and without cue, the fitted dev coefficient of O.

## Pass rule

"Held" passes only if **all** hold:

1. G > 0 on the later dates.
2. The 95% bootstrap interval of G (2,000 resamples of later pause episodes, seed 20261226) has a lower bound > 0.
3. G > 0 on at least 3 of the later dates that contain cue grid times (or at least 75% of them if there are more than 4).
4. Cue-rotation null: with the frozen model, rotating each later tag's own-coda start times circularly within its covered span by a uniform random offset (1,000 rotations, seed 20261226; heard codas stay), G is larger than in at most 5% of rotations (one-sided p ≤ .05).

**Gate (abstain).** If the later dates hold fewer than 20 cue grid times, or fewer than 3 dates with cue grid times, or fewer than 5 cue grid times with Y = 1 and 5 with Y = 0, the result is **inconclusive** and no check is claimed. The program prints this gate before the score.

**Failure:** any of 1 to 4 fails with the gate passed.

## Checks printed before the score

- Rows two tags both list: each own coda on a cue grid time is compared with `Focal` = 1 rows of the other tags of that date on absolute time (`TagOnTime` + `TsTo`) within ±5 s and the same `nClicks`. The count is printed, and a sensitivity drops the cue grid times of such codas (not decisive).
- Per tag: median depth difference S06 vs clall, clicks without depth partner, clicks removed inside codas, grid times qualifying, cue grid times, Y share (later dates: Y share is printed only together with the score).

## Sensitivities (none decides)

S1 pause floor 20 s instead of 10 s; S2 depth floor 200 m; S3 cue window (t − 20, t]; S4 without sw15_061b in the fit (dominant development tag); S5 drop dual-credit codas; S6 without each later date in turn.

## Second program

A separate program written from this text, not from the first program, recomputes the qualifying counts, the cue counts and G on the later dates.

## Dated notes, settled while coding, before scoring (2026-12-26)

- In `clall.txt` the name `sw16_134a` is a Norway 2016 male (ListOfTagsUsed row 88). The Dominica tag of 13 May 2016 is listed as `sw16_134ad` (row 89). The S19A/S06 tag sw16_134a is joined to `sw16_134ad`. The depth check of the plan still applies to it.
- sw16_133a has no `TagOnTime` in S19A, so the dual-credit check cannot test its codas. This is printed as a limit, not filled in.
- The bootstrap and the rotation null use the coefficients frozen on development. The rotation keeps each tag's own-coda pattern and moves it as a whole, so it keeps bout structure.

## Closest work

- Merged [T-2152 · coda then hunt](../../theories/failed/coda-then-hunt.md): own coda on the way down and the start of the first search clicks; used all 21 Dominica tags to make its rule (descents before the first click; this plan uses pauses after it).
- Merged [T-2415 · coda impact on active echolocation](../../theories/failed/coda-echolocation-pause.md): a **heard** coda during active clicking and a slowing over 10 s (7 reused dates).
- Merged [T-3097](../../theories/failed/hunt-gap-timing.md): click gaps forecasting the hunt's end, no codas.
- Open [#3191](https://github.com/DenisSergeevitch/whales2human/pull/3191) (T-2415 follow-up): whether the next listed search click after a heard coda rules out a first-beat delay; listener side, heard codas, active search, not pauses.
- Open [#3270](https://github.com/DenisSergeevitch/whales2human/pull/3270): own deep coda and change of vertical speed in 30 s (outcome movement, not clicking).
- Open [#3269](https://github.com/DenisSergeevitch/whales2human/pull/3269): own descent coda and hunt length (one row per dive, Azores test).
- Open [#3254](https://github.com/DenisSergeevitch/whales2human/pull/3254): deep coda length and time until surfacing.
- Open [#3279](https://github.com/DenisSergeevitch/whales2human/pull/3279): partner's coda and the listener's first search click.
- Open [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635): search pauses on one tag and the other tag rising.
- Open [#3159](https://github.com/DenisSergeevitch/whales2human/pull/3159): gaps in other whales' clicks timed from coda starts.

None of these asks whether the caller's **own** coda in a **deep pause** forecasts its **own** clicks starting again.

What would separate the explanations: if the own-coda term adds held-out likelihood beyond the rival and the heard-coda term, and survives rotation of the coda times, the coda carries information about the caller's next clicking that its state did not. If the gain vanishes, the coda is only a marker of a pause the state already explains.

## Dated notes after the score (2026-12-26)

The plan above is unchanged. These notes were written after the second review.

- **Clock of sw15_091a.** The rule above moves the wrong way. The depth record and the codas skip 11.23 s that the click list counts, so 11.23 s must come **off** the later click times and depth and codas stay as they are ([T-429](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)). The plan's median depth difference cannot show this, because the depths listed with the clicks were read at the unshifted second. The score on the corrected clock is in [second_review_fixes.txt](second_review_fixes.txt), section 2.
- **Folder name.** The local folder in the heading "Data" is the folder `$D` of the [replay notes](../README.md#own-coda-in-a-deep-pause-and-the-restart-of-search-clicks).
- **Tags.** 22 Dominica tags have depth, clicks and S19A rows, not 21.
- **What was seen before.** The cue-side count on the later dates was made at depth floors of 20, 50 and 100 m. The plan names only 100 m. So the first two conditions of the gate (20 forecast times after a coda, 3 dates) were in practice known to be met.
- **"Falls silent" and "silent"** mean here that no regular click is listed. The lists of these tags leave out feeding buzzes and may miss clicks.
