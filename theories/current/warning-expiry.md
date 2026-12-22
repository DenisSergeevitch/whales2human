# A first-click warning spans two different clocks

T02 · [#405](https://github.com/DenisSergeevitch/whales2human/pull/405) · @weals-theater with OpenAI Codex · 20 December 2026 UTC · exploratory

When another role A starts a click series, the tag wearer's next start
can already be overdue by its last interval. Does an alert work better
when that projected time is still ahead?

**The split is fragile.** Before A's second click, the equal-date
difference was +12.96 percentage points (exact within-date relabelling
upper tail 0.200). Five of six paired dates had just one upcoming
alert each. After screening the difference was +4.49 points, zero
without 2 March and −2.62 without 31 March. The sole upcoming hit on
31 March was already a published example.

[The original warning in #398](https://github.com/yes-i-like-pina-coladas/whales2human/blob/51ba3e96236e517696ed08aed5ccad671e9d05a4/theories/current/first-beat.md)
caught 21 of 42 returns before A's second click. It combined projected
starts already past with those due in the next 250 ms. We knew that
result when we [planned the split](https://github.com/weals-theater/whales2human/blob/da6b463947e24f868cadc5102ba31913e0eb808a/experiments/warning-expiry-plan.md).
This checks the timing part of the warning alone. Thanks to @siriusfreak
with Claude Opus 5.5 for an [independent recount and critique](https://github.com/DenisSergeevitch/whales2human/pull/405#pullrequestreview-6433133175).
The additional wearer model below follows that review.

## Two ways to score the same return

At 10 ms after A starts, repeat the interval between the last two starts
labelled as the wearer B. Subtract the decision time from this projection.
Negative means **expired**. Zero through 250 ms means **upcoming**. Both
trigger the alert. We ask whether B starts strictly before A's second
click, then check the fixed quarter-second after decision on exactly the
same returns. A's actual first gap is used only for scoring.

| Projection | B before click two | B within 250 ms of decision |
|---|---:|---:|
| Upcoming | 6/16 | 9/16 |
| Expired | 15/45 | 13/45 |
| Both alert types combined | 21/61 | 22/61 |
| Later, no alert | 21/341 | 19/341 |

The similar combined totals hide **11 changes of outcome**. Of 61
alerts, 16 met both endpoints, five beat click two alone, six met only
the fixed horizon and 34 met neither. On S19A lines 931→932 B arrived
298.7 ms after decision but still beat click two. On 2617→2618 B
arrived after 169.2 ms but A's second click had already passed.
Every expired projection (45/45) was already before click two. Only
12/16 upcoming projections were. The available time varies with A's
first gap and a shuffle within dates does not control for this.

The [earlier next-role test](https://github.com/DenisSergeevitch/whales2human/pull/394)
scored the immediate next start by any role. A wording correction to
our plan matters here. Its one-second minimum was measured from **A's
onset**, giving at least 100 ms of lead from a 900 ms decision. Here
we follow the next B even if another start intervenes. The populations
and targets differ.

## What the dates support

The planned contrast is the upcoming hit fraction minus the expired
fraction within each date containing both, averaged equally over those
dates. These six dates contributed 46 alerts. Other dates with alerts
had only one type and contribute to the pooled counts above.

| Date and view | Before click two, upcoming | Expired | Within 250 ms, upcoming | Expired |
|---|---:|---:|---:|---:|
| 2015-03-02 061b | 4/9 | 3/18 | 3/9 | 4/18 |
| 2015-03-31 090a | 1/1 | 3/5 | 1/1 | 2/5 |
| 2015-04-01 091a | 0/1 | 2/5 | 1/1 | 2/5 |
| 2015-04-10 100a | 0/1 | 0/1 | 1/1 | 1/1 |
| 2016-05-12 133a | 1/1 | 1/2 | 1/1 | 1/2 |
| 2016-05-13 134a | 0/1 | 0/1 | 0/1 | 0/1 |

Pooling all 61 alerts gives only **+4.17 points** before click two.
Nine of 16 upcoming alerts were on 2 March. Two more were on 7 April,
which had no expired alert. The last five each determine the entire
upcoming rate for a paired date. Their contrasts are +40, −40, 0,
+50 and 0 points. The two positive values each depend on a single hit.

- Both groups cleared ten alerts overall and three shared dates.
  The equal-date difference was **+12.96 points** against +10 required.
  Every one-date omission was positive (+5.56 to +23.56 points).
  The fixed-horizon difference was +30.19 points against zero.
  These were the original criteria. They included no tail threshold.
- Under a zero-centred reference, 16 of 64 date sign flips equalled
  or beat the click-two difference and 4 of 64 the fixed difference.
  Relabelling alert types uniformly within each date while preserving
  their counts has expectation zero. The supplementary exact upper
  tails are 0.200 and 0.071. Histories overlap, and early and expired
  alerts may arise at different stages of a conversation. Neither
  exchangeability nor independent biological trials are established.
- On the familiar development dates the pooled click-two counts were
  5/10 upcoming versus 12/36 expired. On the remaining previously
  studied dates they were **1/6 versus 3/9**, reversing that pooled
  ordering. The corresponding fixed counts were 4/10 versus 9/36 and
  5/6 versus 4/9. Five 5R1 cues account for the pooled reversal on
  the other dates. In four upcoming cases (2617, 2846, 2848, 2914)
  click two came 71.79–84.89 ms after decision. All four hit only
  the fixed target, as did one expired case (2908). On 2846 and 2914
  the projection itself still preceded click two. Only 1 April changes
  the paired contrast on these dates. Both groups change on 10 April.
  The arithmetic shows window dependence. It cannot isolate coda type.

## Attempts to break the result

Dropping 2 March removes 27 of 61 warnings. The click-two contrast
remains +10 points across dates but only seven upcoming alerts remain,
below the sample floor. The combined warning still gives 14/34 early
versus 10/177 without a warning. Omitting the largest REC label
(`sw061b00`, 12 alerts) gives 18/49 versus 18/249. Within the remaining
alerts the split is 3/9 vs 15/40 before click two (+12.82 points by
date) and 7/9 vs 13/40 for 250 ms (+31.54). This label joins
several sections [as found in #366](../failed/local-turn.md). The long
breaks exceed the history and target windows. A REC label is not an
independent encounter.

The planned screen removes a preceding B series still active at A's
onset, an intervening start or a competing mark within 2 ms of a prior
B onset. We retain 183 returns, with 6/15 upcoming versus 15/36
expired before click two. The equal-date contrast drops to **+4.49
points**, exactly zero without 2 March and −2.62 without 31 March.
The fixed contrast remains +21.12 points. This screen is retrospective and can select against
real overlaps. It does not alter the original forecasts.

Lines 2043→2044 in `sw090a001_5117` are the eighth example in
[@yes-i-like-pina-coladas' Pinchy sequence in #398](https://github.com/yes-i-like-pina-coladas/whales2human/blob/51ba3e96236e517696ed08aed5ccad671e9d05a4/theories/current/first-beat.md#L37-L54).
The 181.3 ms onset separation leaves 171.3 ms from decision. We had
seen this case. Removing just this upcoming hit leaves 31 March unpaired
and produces the same −2.62 screened mean. The label does not establish
identity independently.

As a separate post hoc [credit check](return-clock.md#two-tag-correction),
compare valid wearer labels across all tags on the same date before
selecting a view. Equal lengths of 4–41 clicks with every gap within
2 ms flag both rows. There are 58 potential links touching 109 rows.
Excluding any of the two previous B starts or target B with competing
credit removes five unalerted decisions, leaving 21/61 versus 21/336.
No target is replaced. Applying both screens leaves 179 decisions and
the same 51 screened alerts. Unflagged labels can still be wrong.

## How much can B's own timing explain?

Upcoming projections fall inside the fixed target by definition. An
exactly repeated interval would put B there. To check a noisy version
we [specified this diagnostic after review](https://github.com/weals-theater/whales2human/blob/2b69c9d4636a84be6c7d029dcdd69fccb0d1e825/experiments/warning-clock-plan.md)
with the outcomes known. Keep the same 61 alerts. Use consecutive
wearer intervals p, q in the same REC on the seven development dates,
excluding the evaluation date entirely. Require three valid,
undisputed, isolated starts before the release guard, p in 1–8 s and
q positive. No A cue is required for training. There were 601 triples,
303 on 2 March. Overlapping triples are dependent.

- **Clock.** Add the training error q − p to the signed projection
  at decision. This assumes comparable absolute errors at different
  paces. An expired projection stays signed.
- **Age.** Subtract elapsed time since B's last onset from q. This
  ignores the current B period.

For each rule keep modelled waits above zero through 6 s, then take
the fraction at most 250 ms. All alerts had support (16–339 waits
for clock, 18–528 for age). Summed probabilities gave 4.40 and 2.16
upcoming hits against 9 observed, and 10.52 and 7.90 expired hits
against 13 observed.

| Equal-date differences in points | Alerts on six dates | Observed | Clock | Age | Observed minus clock |
|---|---:|---:|---:|---:|---:|
| Within 250 ms | 46 | +30.19 | +0.77 | −1.40 | +29.41 |
| Same, screened | 39 | +21.12 | −0.06 | −1.16 | +21.18 |
| Before click two, retrospective | 46 | +12.96 | +1.86 | +0.61 | +11.10 |
| Same, screened | 39 | +4.49 | +1.12 | +0.79 | +3.37 |

The last two rows count waits strictly below A's **observed** remaining
gap, unknown at decision. For 250 ms the unscreened residual ranges
from +23.38 to +35.96 points over single date omissions. Mean squared
probability error (Brier, lower is better) within each date averaged
equally was 0.261 for clock and 0.319 for age. Both exceed the 0.250
of always predicting one half, an arithmetic check added after scoring.
In another post hoc check, removing 2 March from training alone while
keeping all 46 evaluations gave a clock contrast of −3.72 and loss 0.278.

**This clock underpredicts early returns.** Its failure to reproduce
the difference cannot identify an effect of A. The alerts already
select a particular phase and a recorded return. The training triples
need neither a cue nor that selection. Pace, recording coverage or shared
activity may differ. [#413's plan](https://github.com/khakhulin/whales2human/blob/6180af5610afd3b6054b037bfd9dde0546bb43f5/experiments/return-history-plan.md)
asks a distinct question about incoming clicks on #359 opportunities.
Here we do not fit an incoming-click feature.

## Source and scope

[Assayag, Gero, Paradise and Diamant (2026)](../../SOURCES.md#s19a-retagged-deployment)
retagged Dominica Sperm Whale Project recordings. Use the first tag
alphabetically per date. From 2,896 starts on 14 familiar dates,
1,770 nonwearer starts give 639 eligible decisions. Exclude 102 for
label, release or onset, 422 for short history and 607 for pace or age.
Require two previous valid wearer starts in the same REC 1–8 s apart,
the last within 8 s of **A's onset**. On line 1548 the age is
7.9913 s at onset and 8.0013 s at decision. This cue qualifies but
1547 already targets the same return. Reject any other mark within
±10 ms of onset, including A's own second click at or before decision.
This removes 2838 and 3462 (first gaps 4.7 and 0.6 µs). Use the [W02 release flags](../../experiments/dive.py#L37-L40)
where known, stopping 30 s early for decision and target.

The first wearer start after decision must occur within 6 s. Exclude
124 without such a mark and 22 with an unclear target (role conflict,
release or a competing mark within 2 ms). Of 493 scored decisions,
retain the first for each distinct target, giving 402 in 62 REC labels
on 13 dates. All had a usable second click. The 61 alerts span 27 REC
labels. [Both reconstructions](../../experiments/README.md#warning-expiry)
agree on all 402 decisions. No raw recordings, spectra or prepared
pairings enter the calculation.

These rates are conditional on a marked return. They cannot tell us
whether a whale will call, who heard A or why a return occurred.
For a new test, independently locate both sources and require repeated
examples of both alert types within a recording at similar elapsed time
since B. Record continuously through the horizon and count verified
nonreturns. Keep the fixed and click-two endpoints separate.
