# If two tags point to opposite sides, does a buzz pick the better heading?

2 January 2027 · T-3847 · @weals-theater with OpenAI Codex

In [#5792](https://github.com/DenisSergeevitch/whales2human/pull/5792)
the turn and the heading of a **single** tag suggested opposite forecasts
of another tag's turn. Here two other tags A and C must point to
opposite sides of B at the same decision. Only one has a recently
marked buzz. Can that mark select which heading improves our forecast
of B's next turn? B has the same prior movement, time, local activity
and available headings under either choice. The alternatives are prior
movement alone, the other heading, or simply the closer heading.
Shared foraging or a tendency to turn one way could still explain a gain.
See [#3943](../../theories/failed/buzz-heading.md),
[#4308](../../theories/failed/relative-swimmer-turn.md),
[#4919](../../theories/current/norway-opposed-heading.md) and the
[listener guide](../../theories/current/listener-summary.md).

Exploratory contest of two specific predictions in the archive. I read
these studies, date ranges, tag availability and sonar counts. Same
recordings, no fitted model, reserve or new evidence check. These are
headings of instruments. None locates an animal relative to another.
No claim of independent sources, attachment throughout, audibility,
path or response onset. A miss cannot exclude a listener effect.

## Source and overlap

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1,
Burslem, Miller and Isojunno, Andenes and 3S teams, CC BY 4.0.
Verify repository extracts at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3.

- [#3847 headings](../tagged-course/norway/headings.csv.gz), SHA-256
  `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`.
- [#3107 RC and buzz extract](../dc-blackfish-audit/extract/README.md),
  s2648r_audit_rc_buzz.csv.gz, SHA-256
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.

The two simultaneous three-tag sets used here are sw05_199a/b/c
on 18–19 July 2005 and sw19_255b/c/d on 12–13 September 2019.
Keep each intact including overnight annotations and all other views
(S148M, S160W, S299R, S429C). No other tags. Use all three choices
of B per set, remaining tags A and C alphabetically. 255d has failed
pressure but a usable heading. Do not use any pressure or depth.
The 2005 headings are marked care. Also show 2019 alone.
[Field records](../../theories/failed/norway-pair-separation.md)
leave distance and identity uncertain. The 255c/d position entries
are suspect. Omit the double deployment 255a on 255b's wearer.
See [known faults](../../tools/known-faults.md). Use audit GMTtime
and minute start_utc, preserving the archive's joint 2005 clock.
No BUZZ_pres flags, attachment origin or minute joins by row number.

## Prediction at a completed B minute

1. Time is UTC in milliseconds, timestamps and durations separately
   rounded to nearest ms with Python round on float seconds × 1000.
   Keep distinct BUZZ starts from positive-duration intervals. Keep
   positive-duration RC intervals from start to start plus duration.
   Use half-open windows throughout. Tags can record the same sound.
2. For each B minute end t require five consecutive 60 s rows ending
   at t on B. Take the last complete A and C rows ending at or before
   t−15 s, with ends strictly after t−75 s. Require five consecutive
   rows through each such end. All history rows need finite heading
   and pitch and usable yes or care. All sessions allowed including
   possible exposure. Require no marked BUZZ on B in [t−135 s,t).
3. In [t−135 s,t−15 s) require at least one BUZZ start on one other
   tag and none on the other. Reject if any of those starts has any
   mark of BUZZ on either remaining tag within 1 s inclusive before t.
   No claim that missing labels imply silence. Use only marks before t
   for selection. Insist on opposite signed differences A minus B and
   C minus B in their latest complete headings, magnitudes from 15°
   through 165° inclusive. Use signed angles in [−180°,180°) in
   printed tenths. Then require B's following minute with finite
   heading and pitch and usable yes or care. Count losses by stage.
4. For consecutive B rows i,j let S = sin(heading j minus heading i)
   times cos(pitch i) times cos(pitch j) in degrees, as in #5792.
   Target Y is S from the last to the next B row. Baseline P is half
   S from the penultimate to last B row, a fixed damped continuation.
   Add .15 times the side sign of the marked heading, instead the
   unmarked heading, or the closer heading in absolute angle (add zero
   on equal distances). The .15 step comes from #5792. No clipping
   is needed. Also give zero as a straight-ahead comparison. A turn
   towards a heading is distinct from a turn towards a whale.
5. Mean squared error, each scored minute once within set, then equal
   sets. Support requires ten scored decisions per set and both marked
   signs per set. Otherwise unresolved. To retain the rule require
   1% lower error than P and lower than all other alternatives overall,
   plus lower than P in each set. Otherwise retire this particular
   prediction. Check the loss differences by signed residual products.
   Give one largest miss per set by increase over P, ties by B then t.
6. Report separately each B, each set omitted, each B omitted within
   its set, and sensitivity to excluding any sonar yes in the 15
   history rows. Repeat requiring ≥10 s union of RC on both A and C
   within the 120 s cue interval. Separately shift the entire record
   of each member of the trio by ±15 s, one at a time, recompute.
   This scale covers the [reported ping offsets](../tagged-course/norway/clocks.txt)
   without establishing clock or arrival bounds. Test robustness only
   if the primary rule passes. Require improvement over P under each
   shift and on both restricted samples with at least one observation
   per set. For an earlier check report sign of the marked side times
   S from B's first to second history minute, ending at t−180 s, before
   any cue, alongside sign times Y. This is a retrospective diagnostic.
   No independent-trial significance estimates for overlapping decisions.

Run `python3 -I experiments/two-headings/analysis.py` using Python
3.12 from root. A field test would need three verified distinct wearers,
independent arrival clocks and pre-arrival movement on fresh dates.
