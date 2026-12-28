# Does a wearer yield when a third voice enters?

25 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Parent #3022](https://github.com/DenisSergeevitch/whales2human/pull/3022)
counted recent calls. Here prior partner and new start must be different
rows. On reused Dominica dates shared with [#386](../../theories/failed/voice-reply.md),
[#388](../../theories/failed/first-voice.md) and
[#1637](../../theories/failed/three-cadence.md), ask whether a wearer
returns less after a **first local number** than after a repeat in
the same exchange, and how often both partners at those very decisions
can be checked across tags. [#1276](../../theories/failed/crowd-pause.md)
saw opposite pause directions on two FORK tags.
[#51](../../theories/failed/thirdvoice.md) predicted entry itself.
[#158](../../theories/current/partner-switch.md) found a split on Tweak.
[#714](../../theories/failed/role-permutation.md) already found
30/279 conflicts in excerpts with no positive second-wearer marks.
[#2595](../../theories/current/one-name.md) and
[#2618](../../theories/current/number-two.md) warn against carrying
numbers across bouts. [#3005](https://github.com/DenisSergeevitch/whales2human/pull/3005)
asks about earlier partners. Checked open work and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

Known: previous outcomes, identity, pulse spacing and prefix counts
(at most four first numbers after B on FORK). Exploratory #714 audit
already saw 33/176 incompatible links on 31 March, 26/145 under tighter
matching including external clock checks. Reproduce this independently.
No new return contrasts scored. Resolve support for within-exchange
comparisons and how far the identity audit reaches into that sample.
No reserved split or progress claim.

## Primary comparison

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, dates
from [S01](../../SOURCES.md#s01-dominica-dialogues) 7228c8e and
[T-1632](../behaviour-labels/README.md) derivatives of
[S06](../../SOURCES.md#s06-depth-and-posture) v2. Reuse all together.
April 16, 24, 29 of 2014, March 2, 19, 26, 31 and April 1, 7, 10
of 2015, April 12, 24 and May 12, 13 of 2016. Group views by date.
Link codaNUM2018 as text removing trailing .0, normalize / to -
and use most frequent linked date per Tag (first encountered on
ties), from [T-865](../lead_placebo.py). Exact decimals. Form clicks
from TsTo and first nClicks−1 ICI fields, stopping at 40, blank or
nonpositive. Complete if nClicks ≤40 with all these gaps. Order
starts by time then CSV line.

* Unit is one Focal=0 (other) start at t unique at that time
  on its tag. B = Focal=1, one wearer IDN other than 0 or 9999
  on that tag. Require on_whale_s ≤ t−7 and t+4 < off_whale_s
  (S06 raw clock by year and tag). Restrict to a local block
  (Tag, REC, Bout). All starts there in (t−7,t) must include a B
  and exactly one distinct other Whale number A, no unknown Focal,
  and a unique last start by B. No minimum elapsed time in block.
  No condition on current duration or future B.
* Repeat = current Whale is A. First = different from A and
  never previously seen on any Focal=0 row in the block. Back =
  different but previously seen. No specific numeric order.
  First means first marked here. Use released labels throughout.
* Y=1 if the first subsequent B starts in (t,t+4] in the block
  before any unknown Focal (unknown wins ties). Without that start,
  Y=0 only with no unknown in the horizon and at least one further
  mark in (t+4,t+34] in the block, otherwise unknown. This is
  listed follow-up, not silence. Four seconds from entrant
  start puts both arms at the same decision. Travel, echoes,
  direct path, clipping, attachment and receipt are unverified.
  One tag clock per behavior score.
* Within blocks with known Y in both arms, average first minus
  repeat rates with weight n1*n0/(n1+n0). Report FORK (5151)
  by date, all tags, and excluding FORK. Compute extremes assigning
  unknown first outcomes to 0 and repeat to 1, and vice versa,
  recalculating weights. Omit each date, wearer and block in turn.
  Rotate ordered known Y through all cyclic offsets within block
  on the two selected arms (including identity, independent shifts
  per block). Report mean and attainable endpoints.
* A lead for yielding requires ≤−0.10 (one fewer return in ten),
  negative on at least two dates with at least three matched first
  starts each, negative after every date omission and on removal
  of overlapping earlier B. Require two such dates on FORK for a
  FORK lead. With inadequate support call it inconclusive even
  under perfect outcomes. Already too few first starts on FORK.
  No claim of absence or detection power. Other analyses diagnostic
  only. Biological interpretation requires independent identification
  of both others and verified temporal coverage.

## Attempts to break it

One change at a time. Cut tag at t and compare arm selection holding
archive labels fixed. Also move the first later start to t+4.

1. Combine first and back. Then back alone. Try 4 s and 15 s
   histories (adjust attachment lower bound). Allow either last
   role. Require seven seconds of block history. Require at
   least two earlier starts each of A and B in the history.
2. Drop ongoing or incomplete last B at t (end ≥ t), likewise
   last A, then both. Remove starts with a previous B or A
   in history sharing a click with entrant within 1 ms inclusive,
   using all known clicks. Exclude cases with any B starting in
   (t,t+0.25]. Compare 2 and 6 s horizons changing upper attachment
   and follow-up accordingly.
3. Compare within block and elapsed time since last B (<1,
   [1,2), ≥2 s), within block and recent B count (1 vs more),
   within block and S06 phase (phase at t for start_s ≤ t <
   end_s, omit missing). Compare by tag alone. Scan disjoint
   windows [t−7,t+4] keeping earliest then strictly disjoint,
   within block across all three arms before outcomes.
4. Check latest A, B and entrant with ≥3 positive IPI below
   20 ms among first min(nClicks,40) columns each. Following
   #386 require both others >0.10 ms from B by median. Similar
   if A and entrant differ ≤0.05 ms, distant if >0.10, else
   unresolved. Compare distant first vs similar repeat. Recheck
   without any case where one of the three rows is flagged by
   #865 (same date, another tag, one or both focal, equal click
   and observed gap counts and each gap within 2 ms inclusive).

## Can both microphones check the same decisions?

Separate retrospective #714 challenge on all rows. For each
unordered tag pair on a date, adapting [#297](../../theories/current/pair-range.md),
use complete equal-length n≥3 with every gap difference <2 ms.
Round second minus first start to nearest whole second (even ties).
Require a unique largest bin of ≥5 links. Keep offsets within 1.5 s
inclusive of that integer, require one-to-one after that cut.
Within each pair of blocks count links between each pair of Whale
numbers. Maximize links kept by a one-to-one renaming allowing
unused numbers. Sum links minus maxima. A loss rules out perfect
agreement conditional on matching. Repeat on FORK nonfocal links
alone against PINCHY on 31 March. List blocks with ≥2 FORK numbers
mapping to PINCHY slot 1.

* Require uniqueness before clock cuts and no click within 2 ms
  inclusive of another row on its own tag (including prefixes).
  Tighten further to n≥5 and gap differences <1 ms, keeping clocks.
  Check timing on tight links by removing either target block from
  training, recomputing the mode from remaining raw links and
  fitting ordinary least squares second start on first with intercept
  on ≥5 remaining tight candidates within 1.5 s of new mode,
  distinct first times, preserving original uniqueness checks.
  Report residuals ≤50 ms. Try base mode ±10 s as decoy windows.
* For base and tight links count adjacent matches within block
  pair in first tag order strictly increasing and ≤7 s apart on
  both clocks. Tabulate same vs changed numbers on each view.
  Directly count cases where both latest A and entrant link to
  the same other tag and block. Check focal status and agreement.
  Never transfer disagreement rates between samples.

Run from root with Python 3.12, input root D and
`python3 -IB experiments/third-entry/score.py "$D"` and
`python3 -IB experiments/third-entry/links.py "$D"`. Publish
counts, checksums, code and independent checks, no input rows.
