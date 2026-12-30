# Does the turn after a buzz survive rotation of the pair?

28 December 2026 · @ormeilu with Codex · exploratory sign audit before scoring

On the same Norwegian 186, 241, 244/245, 255 and 259 encounters as
[#3943](https://github.com/DenisSergeevitch/whales2human/pull/3943),
a greater **outward** turn by B after a recent A buzz than after an
older one should persist when A's own turn is removed if B breaks
from their course, whereas a bend shared by the two cancels.

A buzz is rapid clicking during a chase. Outward means away from
A's heading on B's initial left or right, not away from A's location.
[The heading study](../../theories/current/norway-heading.md) compared
courses, #3943 nudged B toward a fixed heading and
[#4059](https://github.com/DenisSergeevitch/whales2human/pull/4059)
asked about turn size. I saw their results, including the contrary
direction on 241 in #3943, the [listener guide](../../theories/current/listener-summary.md),
clock and field checks, table schemas, tag counts and plot structure.
No paired turn counted here yet. This tests a measurement assumption,
not a refit or a claim that a negative forecast implies avoidance.

## One group per overlapping deployment

Use both directions within each of these spent groups, no fitting,
reservations or new dates. Bind the overnight portions, plots, other
tags and all S148M, S160W, S299R and S429C views of each event.
Use the distinct wearers in [T-401](../../theories/failed/norway-pair-separation.md)
and [#3943's field checks](https://github.com/dshvedov/whales2human/blob/7cc59c5f24eb51c1321cbed9ef5251585f8048d4/experiments/buzz-heading/README.md#what-was-observed).

| UTC | Pair | Scope |
| --- | --- | --- |
| 5–6 Jul 2017 | sw17_186a/b | Likely tens of km apart, useful comparison |
| 29–30 Aug 2019 | sw19_241a/b | Separate throughout. Field evidence of joint diving. Only 29 Aug 11:00–15:30 full minutes |
| 1–3 Sep 2019 | sw19_244a/245a | Widely separated |
| 12–13 Sep 2019 | sw19_255b/c | Ignore a on b's whale and d with failed depth. c's identity uncertain |
| 16–17 Sep 2019 | sw19_259a/b | End rows by 15:30 on 16 Sep, reported release of a. Release of b inconsistent |

These are all standard two-tag groups with two "yes" courses, plus
241 with one plot. Omit 199 and 182 ("care"), all "no" compasses,
same-whale pairs and other tags. The track checks for some "yes" tags
use their own heading. Deployment evidence is no guarantee of attachment
in every minute. No generalization to independent whales.

## Frozen inputs and clocks

Check the two local [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
v1 extracts by SHA-256. Burslem, Miller and Isojunno, CC BY 4.0,
3S field and acoustic audit teams.

* [T-3847 headings](../tagged-course/norway/headings.csv.gz)
  `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`.
  Use start_utc, heading_deg, pitch_deg, least_depth_m, usable,
  session and sonar. Each row represents 60 s.
* [T-3107 intervals](../dc-blackfish-audit/extract/README.md)
  `s2648r_audit_rc_buzz.csv.gz`
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
  All positive-duration BUZZ rows by ind, GMTtime to GMTtime + duration,
  rounding each endpoint to nearest ms (ties to even), archive UTC.
  No focal flag in this extract. These are tag-associated marks only.
  No BUZZ_pres zeros, DW flags or click lists.
* [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), Kvadsheim et al.,
  Appendix B. Link only. Read just the two Flate streams (inclusive
  byte ranges 72592224–72985098 and 77460960–77809679 for PDF pp. 184
  and 197). SHA-256 after inflation respectively
  `a6a414d4d455b1c9906db4b6b6d62f76968a4cf955a542886ecc4efe4272ecd8`
  and `4a3468598f9c97b62243dd52e0907142dccd0589b38404bb8db4e2968c3e1574`.
  Page checks only. The reader can also take these ranges from the
  full version in the ledger.

Use [#3943's axes](https://github.com/dshvedov/whales2human/blob/7cc59c5f24eb51c1321cbed9ef5251585f8048d4/experiments/buzz-heading/plot.md)
and 241a's grid, baseline, sonar and depth screen for both. In each
inflated stream use m and l vertices from the first 0.599609 G to
the next 0 G for heading, and from the first 0 G after the second
0.599609 G and its following 0 G (legend) to the next white fill
(1 g) for pitch. Transform x,y to x/10,755−y/10 points. Map x
69.171–744.485 linearly to 11:00–15:30, y 239.833–279.417 to
100…−100° heading, 307.25–379.25 to 90…−90° pitch. For each second's
midpoint use nearest vertex inside the half-open minute (smaller x,
then smaller transformed y). Require at least three distinct x per
trace and gaps to matches ≤6.1 s. Mean on circle, double then halve
for pitch. Use plot for b, measured a. Abstain on 241 unless ≥100
complete a minutes have median absolute circular heading error ≤5°,
90th percentile ≤20° (linear interpolation) and median absolute pitch
error ≤5°. Also replace a heading and pitch by plot and separately
shift b vertices ±3 s. No independent depth screen on b.

## Freeze decisions, then read the next complete pair

1. For each A row end choose the nearest B end within 30 s, earlier
   on ties, on the full regular grid of B anchored at its first row
   end. A missing row stays missing. Require both at offsets −2, −1,
   0 minutes, consecutive, finite heading and pitch. Issue at the
   later end t. On each tag consider only rows completed by t. Stop
   at first non-Baseline row. Veto a sonar yes ending in [t−3600,t].
   Require both last rows at least 100 m deep throughout and absolute
   pitch ≤60°, with the 241 exception above. Skip exactly parallel
   or opposite headings (within 1e−8°). Do not require proximity.
2. As in #3943, compare completed marks in two disjoint A windows.
   Here anchor both on t. Exactly one of (t−90,t−30] and
   (t−270,t−210] seconds contains an end (recent or old). Keep all
   repeats. Veto a positive mark matching a B mark completed by t
   to within 1 s at both ends. Record any B buzz end in (t−270,t].
   Others are unobserved, never presumed silent. Shift the first tag
   listed in each pair (both events and rows) by −15,+15 s separately
   and repeat. On 259 also use −150,+150 s on a per
   [T-3847](../tagged-course/norway/clocks.txt). No retuning.
3. Skip one row on both so the target **starts** 30–60 s after t.
   Require both next rows (+1,+2) present and Baseline with sonar no,
   and finite target headings and pitches (+2). Report losses by
   class. A's future is used only to score pair motion. No measured
   arrivals, drift bounds, path checks or direct/echo assignments.
   Even 30 s cannot guarantee receipt. An annotation can use later
   data. This is a retrospective audit of marks and headings.
4. Wrap angles in [−180,180). Let s be the sign of B minus A at 0,
   wrapped. For each tag X take dX = wrapped heading at +2 minus
   heading at 0. Count the sign of s dB and separately the sign of
   s wrap(dB−dA), each +1 outward, −1 inward, 0 within 1e−8° of zero
   or a half turn. Report disagreements including ties. These are
   directed rotations, even if headings cross. For prior behavior
   repeat with −2 to 0 using the same s. Subtract each prior sign
   from its future sign. For each version average within class, recent
   minus old, weighting by the product of cosines of pitch at −2, 0,
   +2 on both tags (angles in degrees). Also report future only,
   unit weights and omit targets with either absolute pitch >60°.
5. Primary contrasts use that prior subtraction. Show B and relative
   results side by side, separate 241 from the equal mean of the
   other groups with both classes. Show omission range and directions.
   Check the subset with no listed B end in the history above. As a
   negative control shift both A windows 180 s earlier, same other
   rules, including B history. This does not control prey, and the
   prior turn may already include the cue. Check prefix invariance
   and independently recount signs via unit vectors.

Call a sign robust in a stratum only if both primary contrasts exceed
zero there, also after each available omission, quality and clock
check, and beat the earlier-window control. Zero or reversal fails
that reading. Missing a class or fewer than two recent and two old
grades in 241 or fewer than three usable other groups is inconclusive.
Even four independent favorable signs have one-sided probability
1/16 at best (1/8 dropping one), and 241 has only one vote. A single
sign disagreement can refute interchangeability on that case.
No power to exclude response, no progress check. A listener test needs
new close pairs with independent arrivals and continuous motion.

Replay from root with Python 3.11+:
`python3 -I experiments/relative-swimmer-turn/check.py DIRECTORY`
where DIRECTORY holds the two compressed ranges named 184.bin and
197.bin. Print exclusions, class counts, disagreements, contrasts,
controls, omission range and example locators.
