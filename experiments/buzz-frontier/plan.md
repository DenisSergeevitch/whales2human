# Does a first buzz beyond B's range predict B's next pursuit?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory T-2061 follow-up.

**Unlike [#3696](https://github.com/DenisSergeevitch/whales2human/pull/3696)
(no shared encounter), on five already scored pairs from
[T-2061](../../theories/failed/towards-buzz.md), a first rapid train on A
outside B's observed depth range must predict B's next rapid train more
closely than the nearest depth B has already visited and A's earlier
position, even when B is not already heading there.**

[Movement guide](../../theories/current/listener-summary.md).
I saw the parent movement results, the trio priority and
[depth decoy](../../theories/failed/buzz-depth-decoy.md) comparisons,
[#3503](https://github.com/DenisSergeevitch/whales2human/pull/3503) on
overshoot, [#3659](https://github.com/DenisSergeevitch/whales2human/pull/3659)
on repeated targets and [T-326](../../theories/failed/buzz-layer-depth.md)
on the first pursuit of a dive. Here the next pursuit can be mid-hunt.
[T-1162](../../theories/current/coda-1162.md) compared two old layers in 2017.
I checked the log, faults, open work, [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062),
headers, digests and baseline coverage, not these outcomes. No training or reservation.

## Data and clocks

Use original clall.txt [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
(Marques and field and annotation teams, including DSWP and 3S, f35af43)
and Supplementary_data.Rdata [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
(Wensveen et al. and 3S-2019-OPS, 0a36e4c). Require [both SHA-256 values](../towards-buzz/inputs.sha256).
Local only, no clear separate file licences. Both directions. Add seconds to
sss from [first](../towards-buzz/plan.md) and [second](../towards-buzz/other-dates-plan.md)
plans. Use the full list per suffix except Norway, where we take only the
intersection of the two first uninterrupted true fitBool_baseline stretches
by mtab.ind, datetime, [start, first false) UTC seconds, frozen below.
Do not re-enter after exposure or use damaged BUZZ_pres.

| One group including overnight views | Prefix | Tags and additions | Joint screen |
| --- | --- | --- | --- |
| 2018-05-20 Dominica including S04 | sw18_140 | a 0, b 2093.46 | full |
| 2019-08-29 Norway | sw19_241 | a 1567067565.2, b 1567071795.2 | [1567076211.2,1567096936.2) |
| 2019-09-12 Norway | sw19_255 | b 1568272302.4, c 1568275394.4 | [1568275560,1568303940) |
| 2019-09-16 Norway | sw19_259 | a 1568625922.4, b 1568629726.4 | [1568632547.2,1568646983.2) |
| 2021-08-03 Azores | sw21_215 | a 0, b 13570.05 | full |

No other dates, tags, partial dates or reannotations. Exclude 2003 by design,
2005 for 8 m pressure mismatch and short lists, 2017 for separation.
[Faults](../../tools/known-faults.csv) include a duplicate 243a (excluded),
short 241b and 259b lists (show 255 alone as the Norwegian pair without
either), surface trains (require depth), clipping (no amplitude comparison)
and shared marks. Missing trains can manufacture novelty. Deep pressure is
only consistent with attachment. Same-day clocks can rely on common clicks.
No waveform, sample rate, filter delay, drift bounds, direct arrival, prey track,
horizontal distance or attribution to a wearer assumed. Even a timely shared
prey change could predict both pursuits without communication.

## Rules in order

1. Round seconds to integer microseconds (nearest even), sort, keep first
   depth at tied times. Reject nonfinite data. New hunt after gap ≥480 s.
   Adapt T-2061 to a causal trigger. In every maximal sequence of gaps <0.1 s
   use the first completion of ten such gaps, only if the first click follows
   ≥1 s since the preceding short gap's right end (or none this hunt).
   Use depth at completion ≥200 m on both lists to define a buzz.
2. Within each A hunt keep only the first such completion c in each fixed
   50 m band (floor depth/50, before any B checks). Test at t=c+5 s, a
   travel allowance, not proof of receipt. Require a last A mark at or before
   c−60 s within 10 s, same hunt. A's target X is its depth at c.
   For B take the latest mark strictly before t and strictly before t−60 s,
   both ≤10 s stale in the same hunt, both ≥200 m. Require this B hunt
   to start by c−60 s. Include first, possibly truncated hunts.
3. Veto a possible copy if any B run of eleven consecutive clicks with
   ten gaps <0.1 s completes strictly before t within ±2.5 s of c.
   Also abstain if B has any gap <0.1 s ending in [t−2,t).
   These guards cannot exclude masking, echoes or a third source.
4. Require at least one earlier B buzz in that hunt strictly before t.
   H = earlier B buzz depth closest to X, earliest on ties. Require |X−H| ≥30 m.
   This is the **new pursuit depth** panel. Separately flag the **primary**
   subset where X is ≥30 m outside [min,max] of ALL B marks in this hunt
   before t. E = nearest visited B mark depth to X (earliest on ties).
   Also flag ≥30 m outside the full screened B history through this cutoff.
   An absent depth on the list cannot establish no physical visit.
5. Freeze now. Score the first B buzz completing in [t,t+180 s] in this
   hunt. If its first click precedes t, exclude as already started. With no
   such completion, separate lists ending before t+180 s from no listed
   target. Never interpret either as silence. Count exclusions by panel.
   Keep every issue and error locally by direction, hunt and A band.
6. Compare absolute error in metres of X against E, H, A at c−60 s (break
   the timing while keeping its hunt), B's current depth D, and D plus
   B's last minute displacement. Report also the number of targets closer
   to X than E and H separately, ties separately, and within 20 m of X.
   Positive savings mean rival error minus X error. Average within date,
   then equally over represented dates, report range after deleting one.
   Repeat when B's displacement times (X−D) ≤0, for first issued forecast
   per directed B hunt only (before follow-up within each panel), for
   unique B outcomes (earliest issue per recipient and completion), and
   with A moved ±10 s relative to B (move after screening, rebuild).
   Check all issues against truncated histories. Independently recount
   scored keys and errors from originals.

## What could this study detect?

A useful descriptive lead requires ≥5 m mean savings over E (one sixth
of the novelty gap), positive savings over all other rivals, positive vs E
after any date deletion and in both clock shifts, first issues, unique
outcomes and non-approaches. Require three scored primary dates overall,
two in each check, else inconclusive. If supported but beaten, retire
the forecast on this panel. The broader panel diagnoses whether B's
ordinary range explains apparent novelty. No inferential test of absence.
Even five independent fair non-tied signs give a smallest one-sided
probability 1/32, four give 1/16. Repeated animals may reduce support.
This can resolve which target is closer in reused encounters only.
No Listener check can pass.

Replay with Python 3.14 and rdata 1.0.0, D holding both originals outside Git.

~~~sh
python3 -I experiments/buzz-frontier/score.py "$D"
python3 -I experiments/buzz-frontier/check.py "$D"
~~~
