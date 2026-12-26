# T03 · Head or tail: is a short call from another whale a longer call that lost its last click?

@aklto · Claude Code (Claude Opus 5.5) · [plan](../../experiments/head-tail/plan.md)
committed in `07e5bfae5` before any shape was computed (a first run
then stopped while loading, on a row with a missing gap; the dated
note `c9250352c` came before any result was printed) · part of
[where a call ends](endings.md) · Stage 1 *Hear*, check *settled*:
**not passed**.

**By the plan: inconclusive.** The planned test could not have seen
the rival: only 2% of the planted lost last clicks were called a
head match (assigned to H). **After the score (post hoc):** with a
tighter rule that finds 58% of planted losses, **2** of 239 four-click
calls by other whales look like a 1+1+3 without its last click, where
about **35** more were expected if lost last clicks made up a third of
their excess. Most of their four-click calls are a regular type (`4R2`:
141 classed I plus 75 unmatched, of 239), and 207 of the 239 are on one tag on one day.
**After review:** without that tag-day, other whales have no excess of
four-click calls at all (E −0.0197), so the question rests on one
recording. Post hoc, at most about 11 calls (0.87% of their 1+1+3)
can have lost a last click in a way the tighter rule sees.

## The question

On a tag, the wearer's own calls are loud and the calls of other
whales are fainter. If a faint last click is often missed, the
annotation of another whale's call ends one click early. That is one
rival to reading the last marked click as the end of the call (the
*faint tail*). In the [S19A](../../SOURCES.md#s19a-retagged-deployment)
tables other whales (`Focal` 0) have 239 four-click calls per 1,246
five-click 1+1+3 calls; wearers (`Focal` 1) have 36 per 819 (we saw
these click counts, not shapes, before the plan). If the extra short
calls are 1+1+3 calls without their last click, they should have the
shape *long, long, short* (a head match, H). A missing first click gives
*long, short, short* (a tail match, L). The plan compared the excess
of H matches among other whales over wearers with the same excess of
L matches (Δ), against a third of the overall excess (E/3).

## What happened

| Planned rule (tolerance 0.531) | Wearer | Other whales |
| --- | ---: | ---: |
| 5-click 1+1+3 calls (opportunities) | 819 | 1,246 |
| 4-click calls | 36 | 239 |
| head match H / tail match L / merged interior I | 0 / 0 / 21 | 0 / 5 / 156 |
| near two shapes / near none | 13 / 2 | 59 / 19 |

Δ = −0.0040 (95% over dates −0.0070 to 0.0000), E = +0.1479
(−0.0810 to +0.3237), E/3 = +0.0493. The upper bound is below E/3,
and so is the point on the later dates (0.0000 against 0.0079). But
in **200 of 200** plants, where a third of the excess (61 calls) had
lost their last click, the test still said "ruled out". The planned
tolerance is the 95th percentile of how far real 1+1+3 calls lie from
their day's template (0.531 in log units). At that width a planted
call without its last click lies within reach of H in 94% of cases,
but also of the merged-interior shape I3 in 71% (and of L in 26%),
so 93% are called ambiguous ([post hoc diagnosis](../../experiments/head-tail/posthoc.txt)).
A lost first click was found (81% assigned to L). The planned verdict is therefore **inconclusive**. Leaving out one
date moves Δ between −0.0052 and −0.0013.

**The later dates cannot test this at all.** After 2015-03-31 other
whales have 3 four-click calls and wearers none, and three later dates
(2015-04-07, 2016-04-12, 2016-04-24) have fewer than five 1+1+3 calls,
so no template. Of the 239 four-click calls by other whales, **207**
are on sw061b on 2015-03-02, the recording where S19A's label 2 pools
many whales ([SOURCES](../../SOURCES.md#s19a-retagged-deployment)).
E's interval includes zero for that reason.

**May 2018** ([S04](../../SOURCES.md#s04-may-recordings), another
year and the Haifa annotation): 0 head matches in either role, 7 tail
matches among other whales (fewer than the 10 the plan needs), so no
information.

## After the score (post hoc, not the plan)

We assigned each four-click call to its nearest shape, if that lies
within 0.25 (log) and the second-nearest is at least 0.10 farther.
These two numbers were chosen after the planned result. The rule finds
58% of planted lost last clicks as H and 69% of lost first clicks as
L.

* Other whales: **H 2**, L 2, I 141, none 94. Wearers: H 1, L 0,
  I 21, none 14.
* If 61 of the other whales' 1+1+3 calls had lost their last click,
  the rule would add about **35.4** H. It finds 2.
* The authors' own labels say what the short calls are: all 141
  "I" calls and 75 of the 94 unmatched calls of other whales are
  `4R2`, a regular call (median gaps 342, 325, 320 ms for the 141).
  On 2015-03-02 the 1+1+3 template with its last two gaps merged is
  351, 323, 320 ms, so a regular `4R2` lands on that shape by
  coincidence; the I class does not mean a lost interior click here.
  The two H calls are labelled `1+31`.
* May 2018: H 0 in both roles.

So few of the short calls of other whales have the shape of a 1+1+3
cut at the end. This was found after the score, with thresholds chosen
after the planned result, on dates that have been used before. It is a
description, not a test, and it says nothing about the regular calls
and the 94 unmatched ones.

## What this does not show

* **A regular call cannot be checked this way.** A `4R2` could be a
  `5R` that lost a click at either end; the shape is the same. Most of
  the excess is exactly such calls, so the faint tail is not ruled out
  for them.
* **Who called.** `Focal` 0 is not proof of a distant whale, and other
  whales may simply use other calls. The size-matched check (non-wearer
  calls within the wearers' pulse-interval range, 1,109 of 1,960 rows)
  gives Δ −0.0002 (−0.0037 to +0.0056) by the planned rule.
* **No two tags list the same four-click call** (0 of 312 within 2 ms
  on another tag of the day), so duplicate views do not drive the
  counts. No tables were joined, so no clock offset enters.
* The first recount ([check](../../experiments/head-tail/check.txt))
  repeated the class counts and Δ of the primary, later-date, May and
  post hoc rows. After review a second one ([review](../../experiments/head-tail/review.txt),
  same separately written code) also recomputes E, E/3, the date
  bound with its own resampler, its own 50 plants (50 of 50 still read
  "ruled out", 1.9% classed H, so again **inconclusive**), the
  size-matched check, the duplicate count and the tag-day share. Both
  use the same candidate shapes and tolerance as the plan; they check
  the arithmetic, not the choice of rule.
* The tolerance and templates come from the 1+1+3 calls of the same
  dates (the tolerance from the seven development dates, which are
  scored too). They describe the spread of real 1+1+3 calls, not the
  outcome, but nothing here is out of sample, and every S19A date has
  been used by other studies.

## After review (post hoc, 2026-12-26)

A reviewer who did not see our reasoning raised these points; the
numbers are in [review.txt](../../experiments/head-tail/review.txt).

* **The premise is one recording.** sw061b on 2015-03-02 holds 207 of
  the 271 four-click calls of other whales (207 of the 239 on dates
  with a template). Without it, other whales have 32 four-click calls
  per 782 1+1+3 and wearers 33 per 544: E −0.0197. The faint-tail
  question here is really a question about that one tag-day, where
  S19A's label 2 is known to pool many whales.
* **The date interval of Δ is nearly empty.** H is 0 in both roles on
  every date, so the bound comes from five tail matches on two dates.
  The later-date clause of the verdict (0.0000 against 0.0079) rests
  on 3 calls and could not fail.
* **How many could have lost a last click?** With 2 head matches by
  the post hoc rule, the one-sided 95% Poisson bound is 6.30; divided
  by that rule's planted recall (0.580) this is about 10.9 calls, 0.87%
  of 1,246. The plants delete clicks from labelled 1+1+3 calls without
  adding timing noise, so the true recall is probably lower and this
  bound too low.
* **The "about 35" figure** is the plan's third of the excess times
  the post hoc recall. It does not exclude a small share of lost last
  clicks; the bound above is the number to use.

## Closest work

[#3275](https://github.com/DenisSergeevitch/whales2human/pull/3275)
(open, same owner) compares one call logged on two tags and found too
few pairs; this page uses every call, by shape. [#3258](https://github.com/DenisSergeevitch/whales2human/pull/3258)
(open, same owner) measures click levels at the end on S62R audio.
[#1944](https://github.com/DenisSergeevitch/whales2human/pull/1944)
(open) asks whether rare 2005–2012 labels are cut common calls,
without roles. [#1960](https://github.com/DenisSergeevitch/whales2human/pull/1960)
(open) compares S01 and S19A boundaries. Merged:
[seven-ceiling](seven-ceiling.md), [W01 tail omission](w01-tail-omission.md),
[missed click](../../experiments/w01-missed-click-results.md).

## Repeat

```sh
D=path/to/data
python3 -I experiments/head_tail.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --may-dir "$D/S04" --out experiments/head-tail/results.txt
python3 -I experiments/head_tail_posthoc.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --may-dir "$D/S04" --out experiments/head-tail/posthoc.txt
python3 -I experiments/head_tail_check.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --may-dir "$D/S04" --main experiments/head-tail/results.txt --posthoc experiments/head-tail/posthoc.txt --out experiments/head-tail/check.txt
python3 -I experiments/head_tail_review.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --out experiments/head-tail/review.txt
```

The S19A file and the 27 May sheets are checked against
`experiments/inputs.sha256` by the programs. All outputs are written by
the programs; seeds are fixed.

**Next.** Measure the faint tail where it can be seen: regular calls
of other whales on continuous tag audio, with the clicks after the
last mark read blind, and a second whale's tag to say who called.
