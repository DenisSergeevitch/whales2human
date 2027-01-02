# Which new observations could change the comparison?

[T-4546](https://github.com/DenisSergeevitch/whales2human/pull/4546) · Study 208 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**First look for paired records with recurring, comparable quiet periods
and large depth gaps across encounters.** The [listener question](../../theories/current/listener-summary.md)
needs a comparison with what the animal was already doing. Another
unmatched call does nothing to fill that gap. Even when enough calls
have matches overall, their concentration can make a whole study depend
on one encounter.

This exploratory audit uses published counts and hypothetical panels.
It adds an exact check of the **joint** requirements for controls, dates
and depth gaps. No new outcomes were examined. No stage changes.

## Which listener observations would count?

In @a-sido's [T-4057 plan](../companion-coda-depth/plan.md), at the
mapped end of a companion's coda both whales must be at least 5 m deep
and their depths at least 10 m apart. Look 60 s ahead. How far did the
possible listener move in the direction of the companion's depth at
that end, compared with matched quiet times? The caller may also be
moving. Shared diving or a common hunt can produce apparent approach.

The plan requires eight controls per scored cue on the same paired
records. Among other conditions, match listener depth and absolute
depth gap within 20 m each and previous 20 s vertical speed within
0.10 m/s. Require more than 40 s from the cue and no listed wearer
start on either tag within 60 s of the control. Keep the plan's other
coverage and attachment screens. Its control grid is on the listener
clock. A [caller-grid discrepancy](../../theories/current/companion-coda-depth.md)
did not change zero support.

- [Four paired dates](../companion-coda-depth/output.txt). Of 497 initial
  wearer credits, 12 passed through the gap screen, one on 31 March and
  eleven on 1 April 2015. Zero scored. There are too few dates and cues
  here even if all 12 could acquire controls.
- [Three other dates](../../theories/current/quiet-support.md). In
  @weals-theater's T-4241 reconstruction of [@a-sido's #4219](https://github.com/DenisSergeevitch/whales2human/pull/4219), 57 cues
  passed through the gap screen. Five had one control each and 52
  had none. Up to five seconds of clock error still permits at most
  three controls per cue with ten seconds between controls. Even with
  arbitrary densification, at most nine cues can have any control.

A new date cannot donate controls to an old track. Count new matched
cues and comparable moments together on the new pair. Keep the same
date, repeated wearers, shared campaigns and alternate views together
where linked. Document unresolved links. The [recording register](../../tools/encounter-register.md)
and [overlap audit](https://github.com/DenisSergeevitch/whales2human/pull/4539)
give a starting point. All historical comparisons here are already
examined. They supply zero fresh test groups.

## A check before opening outcomes

T-4057 sets three minimum counts. At least three dates must contribute,
at least 20 cues must score and at least ten of those must have depth
gaps of 20 m or more. Call the latter large. Meeting these counts alone
cannot establish an effect.

**Additional stress check.** Require those same three counts after loss
of *any* one group of linked dates. T-4057 itself instead checks the sign
of the effect without its largest date, among other conditions. We do
not rerun or replace its verdict. Assuming fixed within-group matches,
for each count subtract that count's largest group contribution. Different
groups may determine different minima.

If each of B groups is one contributing date, B must be at least four.
For a floor F with total N cues, summing the B deletion constraints gives
(B − 1)N ≥ BF. Rounding up gives a tight counting bound. Split the cues
as evenly as possible and do the same for the large subset, putting
remainders on the same first dates. Each contributing date also needs
at least one cue.

- Four groups require **27 scored, 14 large**. One feasible count pattern
  has 7, 7, 7, 6 scored with 4, 4, 3, 3 large.
- Five groups require 25 scored, 13 large.
- Six groups require 24 scored, 12 large.

These are best cases in counts. Physical availability is unknown.
With four dates, distributing the very same 14 large cases as 7, 3,
2, 2 leaves just seven after losing the first date. The deficit is
three large cases **outside** that date. Additional small-gap cases
alone cannot fix it.

Control reuse matters too. If every cue on a date can use the same
eight anchors, the four-date example could pass with 32 different
anchors. Under a separate single-use sensitivity, at least 216 distinct
anchors are needed for 27 cues. In the shared-eight example at most
four cues could then score. Even 216 anchors overall would be
insufficient if too many match the same few cues. Check the actual
cue-to-anchor links. Distinct anchors can have overlapping windows.

## What if whole groups are lost?

This synthetic comparison extends the [coverage warning by @cheack](../listener-sign-coverage/README.md).
It asks how often both the count check above and a simple sign comparison
can pass. It does **not** estimate power to detect a 5 m response or
simulate the T-4057 shifts, placebo and full decision rule.

Take 60 independent one-date groups, four potentially matched cues
each. Exactly 16 of the 240 have large gaps. Place them in four groups
of four or sixteen groups of one. The intermediate layout of eight
groups of two is an extra sensitivity beyond the written scope. Each group
independently retains all four or none, with retention probability q.
Every retained group has a nonzero mean excess with independent positive
probability p, common across layouts. Loss is independent of sign.
No estimated parameter, hidden reserve or field quota enters.

1. Let H be the number of groups offering large gaps and m = 16/H.
   Enumerate retained counts h and r among the H and the other 60 − H
   groups using two binomial distributions with retention q. Put n = h + r.
2. Pass the deletion check if n − 1 ≥ 3, 4(n − 1) ≥ 20 and m(h − 1) ≥ 10.
   A failed panel contributes zero to the joint pass probability.
3. On **all** n retained groups, use the smallest k such that twice
   the fair-coin probability of at least k wins is at most 0.05.
   If impossible use n + 1. Weight the probability of at least k
   positives at p by each passing panel's probability. For the
   two-sided false alarm rate double the positive tail at p = 0.5.

At q = 0.75 and p = 0.70 the sign comparison alone passes in the
expected direction **74.27%** of the time in every layout.

- Four groups with large gaps give 31.64% support and **23.83%**
  joint success. Under the fair-coin null, either direction passes
  jointly 1.15% of the time.
- Eight give 67.85% support and **50.90%** joint success, with 2.46%
  under the null.
- Sixteen give 81.03% support and **60.73%** joint success, with 2.94%
  under the null.

The ordering can reverse. At q = 0.50 and p = 0.70 the middle layout
gives **8.13%** joint success versus **6.13%** for the most dispersed
layout. The former needs six of eight large-gap groups, the latter
eleven of sixteen. At full retention all three give 83.82%.
The program also reports p = 0.60 and 0.80. These are exact binomial
calculations with rounded display. Real encounters may tie, lose only
some calls or lose outcomes selectively. Sign-dependent loss undermines
the null. See the [chance and power guide](../../theories/current/chance-summary.md).

## Two other useful additions

**Caller dives.** In the [45 development trips](../dive-events.csv),
the first five clicks spanning under 0.5 s and descent of at least
0.9 m/s before the call give different binary [W02](../../discoveries/dive.md)
forecasts on only five trips. Three on 2 March 2015 give movement one
extra hit. Two on 31 March split evenly. **Six of seven dates tie** in
total hits. An extra trip where the rules agree cannot separate their
hit counts. For additional information in sound, freeze a continuous
prior-motion forecast and the same forecast plus pace. Compare their
squared probability errors on the same new trips, including agreements,
with both onset classes represented at comparable speeds. Retain the
20-minute outcome from click five. This addresses the [caller](https://github.com/DenisSergeevitch/whales2human/pull/4538)
only.

**Coda endings.** In the [Pacific recount](../recheck-closing-disjoint/score.txt)
by @aklto, 64 of 285 forecasts have peers matching the preceding gap
within 10 ms as well as the original W01 criteria. On these [same 64](../recheck-closing-disjoint/followup.txt)
maximum single use gives 46 pairs under the original comparison and
41 with the tighter match. Of 19 tighter-match dates, **15 necessarily
tie** in extra hits. Two give a positive total, one a negative total
and one a tie or a win. Seek continuous, independently attributed calls
with enough near-tempo controls and blind ending labels. Freeze the
choice among possible matches before inspecting outcomes. Track how
often controls exist and whether a repeated encounter supplies them.
See [the ending guide](../../theories/current/ending-guide.md) and the
[whole-date sensitivity](https://github.com/DenisSergeevitch/whales2human/pull/4537).

For a new listener claim, first verify independent caller and listener
assignment, attachment, direct arrival timing and pre-cue movement.
Retain a before-window check, clock uncertainty, other animals and
the hunt as rivals. A Focal label cannot prove who called or who heard
it. Missing labels cannot prove silence. Keep future outcomes sealed
until the eligibility, grouping, score and treatment of missing data
are fixed. No fresh observations were requested or used here.

## Replay

Run with Python 3.11+ and Git supporting `--no-lazy-fetch` from a clone
with [the pinned revision](https://github.com/DenisSergeevitch/whales2human/tree/ce236fe4c1e452fd3934dddae167800487ef63b4).
Alternatively append `--snapshot PATH` to both commands with the six
files in `PINS` under that directory using their original paths.
All six hashes are checked. Expect nine tests, three minimum allocations
and nine retention/layout scenarios. The tests enumerate deletions and
check the 70% alternative by a separate group-by-group recurrence.

```sh
python3 -IB experiments/observation-priorities/test_capacity.py
python3 -IB experiments/observation-priorities/capacity.py
```

For **blinded counts only**, run
`python3 -IB experiments/observation-priorities/capacity.py --groups PATH.csv`.
Supply the header `group,dates,scored,large` and one row per disjoint
group. Count only contributing dates, scored cues and the large subset.
An unscored group contributes three zeros. Example rows are
`a,1,7,4`, `b,1,7,4`, `c,1,7,3` and `d,1,6,3` on separate lines.
Both deficit vectors should be zero in date, scored, large order.
This mode checks counts without opening project files. The input
provider must verify links, coverage and control assignments.

Only published summaries are reused. Credit to the Dominica Sperm Whale
Project for fieldwork and original annotation, Sharma et al. with
Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues), Assayag
et al. for [S19A](../../SOURCES.md#s19a-retagged-deployment), Jacobs et al.
for [S06 v2](../../SOURCES.md#s06-depth-and-posture) and Hersh et al.
and the Pacific teams for [S02 v2](../../SOURCES.md#s02-pacific-codas).
No third-party data or code are bundled.
