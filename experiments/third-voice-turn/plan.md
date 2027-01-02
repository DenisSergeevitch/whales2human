# Plan · Does a listener turn more after a coda from a whale that wears neither tag?

Owner: @aklto. Plan, scorer and report written by Claude (Opus 5.5) through Claude Code.
This plan is committed **before any heading outcome after a coda has been computed**. The only
numbers seen are the cue census in [census.txt](census.txt) (counts of coda classes and
exclusions; no movement after a coda). **Exploratory**: all four dates have been used before
for other listener questions (see "Data already examined").

## Stage and check

Stage 4, **Listener**, check **found** (currently 0 of 4). The check passes only if every
criterion under "Pass rule" holds. Anything else leaves the bar where it is.

## Question and reason for the cue

On days when two whales of one group carry tags at the same time, a coda heard on the
listener's tag can come from the **co-tagged partner** (the partner's tag credits it to its
own wearer) or from a **third voice**, a whale that wears neither tag (both tags list the call,
neither credits its wearer). A partner that has been calling and travelling with the listener
is a source whose place the listener already tracks. A third voice brings news about a whale
outside the dyad, often farther away or joining. If codas help whales keep track of where
companions are, a call from a less-tracked source should prompt more reorientation (turning
toward it, or adjusting course to rejoin) than a call from the whale it is already with. The
two-tag design gives a caller label from an independent tag rather than from pulse intervals
or level, which no single-tag listener test can.

- **Acoustic distinction (cue):** `third` = a non-wearer coda on the listener's tag (S19A
  `Focal` 0) that is also listed on the partner's tag with identical inter-click intervals
  (every ICI within 2 ms) and onset within 2 s on the pair clock, and **not** credited there to
  the partner (`Focal` 0 on both). `partner` = a non-wearer coda on the listener's tag matched
  in the same way to a coda the partner's tag credits to its wearer (`Focal` 1). A non-wearer
  coda listed on the listener's tag only has an unknown caller and is excluded (sensitivity
  below counts it as third).
- **Prediction time `t`:** end of the heard coda (start + sum of ICIs) on the listener's clock.
- **Caller / recipient:** caller = partner A or an untagged third whale; recipient = the
  listener B, whose movement comes from its own tag.
- **Behavior and horizon (outcome):** B's absolute heading change over `(t, t+30 s]`: angle
  between the circular mean heading in `[t, t+2 s]` and in `[t+28 s, t+30 s]`, degrees 0–180
  (definition copied from [T-1943 plan](../unanswered-turn/plan.md)).
- **Unit:** one heard coda on one listener tag (a prediction moment). A third-voice coda is
  listed on both tags, so it gives up to two moments (each wearer as listener); a partner coda
  gives one. Moments are grouped into **episodes** for resampling (below), so both views of one
  call, and calls of one exchange, fall in one unit.
- **Expected direction:** third voice → **larger** heading change than partner (positive).

## Who qualifies and when to abstain

Pairs with tag clocks tied by shared codas: 119a/119b (2014-04-29), 078a/078c (2015-03-19),
090a/090b (2015-03-31), 091a/091b (2015-04-01). Each tag serves in turn as listener B with the
other as A. The scorer re-estimates each offset from codas with ≥3 ICIs that match within 2 ms
on both tags (mode of the rounded differences, median of those within 2 s) and stops if it
differs from the published value (119 −1870.161 s, 078 −2466.838 s, 090 −1449.715 s,
091 −2000.202 s) by more than 1 s. The census already ran this: all four agree to the
millisecond (73, 9, 176, 60 shared codas). The 078 offset rests on only 9 shared codas.

A heard coda is used only if all hold (all known at `t`):

1. It is `partner` or `third` as defined above.
2. Both tags have records over `[start − 60 s, t + 30 s]`, and that interval lies inside both
   tags' annotated span (first to last S19A row of each tag), on the pair clock.
3. **Coverage:** B and A are both at ≥ 5 m at the coda start (copied from the T-1943 plan, after
   #1487/T-1502: tags list few codas above 5 m), so that the class label is not decided by a
   tag that was not listing.
4. B made no coda of its own starting between 3 s before the heard coda and `t` (B calling over
   the cue confounds hearing and its own motion).
5. Heading is defined: |pitch| ≤ 70° in both outcome endpoint windows, both prior-turn endpoint
   windows of B, and both endpoint windows of A's prior turn.

**Census (no outcome read):** of 806 non-wearer codas on the eight listener tags, 162 are
partner, 214 third, 430 listener-only. After rules 2–4 (before rule 5): 105 partner, 153 third.

**Feasibility gate:** if fewer than 20 third or 20 partner moments remain, or either class
falls in fewer than 3 episodes, the verdict is "not testable" and the rule is not scored.

## Repairs of the tag records

Pitch, roll, heading and depth are read through `tools/s06.py` with all repairs on
(`S06_REPAIR=faults,end,compass`, `S06_COMPASS=acc`): depth faults bridged
([pressure faults, #1927](../../tools/s06.md)), records cut where the tag came off, and the
wrong-sign axis of **sw14_119b** turned ([compass repair](../../discoveries/compass-repair.md);
the size of a turn is the same whichever sensor is blamed, so `acc` versus `mag` cannot change
this outcome). Not repaired: the slow drift of posture during dives
([drifting posture](../../discoveries/drifting-posture.md)), which tools/s06.py also leaves; and
the record skips of sw15_078c (9–17 s at 16,346 s) and sw15_091a (11.23 s at 6,432 s). A planned
sensitivity drops every moment whose window starts within 100 s before or after those skips.

## Rival (strongest competing explanation)

**Shared situation and calling state.** Third voices may be heard most when the group is
spread or socialising, when the partner is far, or at times of day when whales turn more. The
partner's own calls come when the partner is near and active. So the class of caller and the
listener's turning could share a cause. The rival model contains, at `t`:

- B's own recent turning: heading change over `[t−30, t]` (same definition as the outcome).
- B's depth, vertical speed (depth change over the last 10 s), mean |roll| and mean |pitch| over
  the last 10 s, activity (mean dynamic acceleration magnitude, `|A − 1 s running mean|`, last
  10 s).
- B's calling: own codas starting in the last 60 s. Heard calling: non-wearer codas starting on
  B's tag in the last 60 s.
- Caller state / co-tagged A: depth, vertical speed, heading change over `[t−30, t]`, A's own
  codas in the last 60 s, and |depth A − depth B|.
- Time of day: sine and cosine of local clock hour (S19A `TagOnTime` + seconds).
- Date fixed effects (in-sample model only).

## Score and comparison

1. **Forward effect `F`:** ordinary least squares of the outcome on the rival plus the `third`
   indicator; `F` = its coefficient (degrees).
2. **Placebo `P` (had the response already started?):** same regression with the outcome
   replaced by B's heading change over the 30 s ending at the coda **start**, and prior turning
   by the 30 s before that. `D = F − P`.
3. **Uncertainty:** episodes = moments of one pair joined when consecutive moments (either
   listener, pair clock) are ≤ 120 s apart. Bootstrap over episodes, stratified by date, 2,000
   resamples, seed 20261226; percentile 95% intervals for `F` and `D`. Also `F` per date and with
   each date left out.
4. **Held-out check:** leave one date out; fit the rival with and without the cue on the other
   three dates (no date effects), predict the held-out date; pooled mean squared error.

## Pass rule (found)

All of: (a) `F > 0` with its 95% interval above 0; (b) the `D` interval above 0; (c) adding the
cue lowers pooled held-out squared error; (d) `F > 0` on at least 3 of the dates that have ≥ 5
third-voice moments. If (a)–(c) hold with the opposite sign I report an opposite pattern, say
the directional prediction failed and do **not** claim the check. Anything else: **not
supported**, the bar does not move.

Planned sensitivities (do not change the verdict): click count of the heard coda added to the
rival (coda type differs by caller); horizon 15 s and 60 s; depth gate 10 m; listener-only codas
counted as third; moments near the unrepaired record skips dropped.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged DSWP coda table
  (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605…`, checked against
  `experiments/inputs.sha256`).
- [S06](../../SOURCES.md#s06-depth-and-posture) Dominica DTAG prh files (10 Hz) for the eight
  tags, checked the same way.
- Source data stay in `~/whales-data`, outside the repository.

## Data already examined

All four dates were used for many listener tests, among them on these exact pairs T-1943
([unanswered turn](../../theories/failed/unanswered-turn.md), same moments machinery, wearer
codas), [#1112 joint settling](../../theories/current/joint-quiet.md) (codas marked external on
both tags, outcome pitch variation on both tags), T-688, T-429, T-551, the stillness tests and
open #3260. I have seen the cue census above, never heading change against caller class.
There are no unused dates with two clock-aligned tags, so the split is by date only (leave one
date out).

## Closest work and how this differs

Merged: T-1943 (unanswered own coda → listener heading; failed) — cue was the absence of a
reply to the listener's own coda; here the cue is who made a heard coda. #1112 (joint settling
after a coda external on both tags) — outcome pitch variation of both wearers, no partner
contrast. [Stillness](../../theories/current/stillness.md) and T-688 — heard call versus no call;
here both arms heard a call. T-641 ([third whale and depth gap](../../theories/failed/third-depth.md))
— outcome depth gap, not heading.

Open PRs (from `open-prs.tsv`, searched for "third", "partner", "turn", "heading",
"unanswered", "identity"): **#3260** (@aklto, identity coda of the partner → listener turn; too
few other codas) — contrast within partner codas by type, here partner versus third voice;
**#2484** (@SeiOkami, T-1943 eligibility audit) — unanswered codas; **#3047 / #3264**
(@weals-theater, third caller's entry on both recorders) — vocal entry timing, no movement;
**#1370** (@Danikanik) — shared-click attribution to a third whale, no movement.

## What would make it fail

Any of (a)–(d) failing. A placebo effect as large as the forward one would mean third-voice
calls come at moments when the listener was already turning more (state, not response).
