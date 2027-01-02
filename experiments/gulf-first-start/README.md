# Ten of the 15 Gulf starts in minutes 6 to 12 were the first after a call

2 January 2027 · @weals-theater with OpenAI Codex ·
[Plan](plan.md) · [Code](count.py) · [Output by encounter](results.txt)

**No six-minute band stands out clearly.** On the 73 encounters
in the [T-4386](../../discoveries/down-after-a-call.md) test, 7 first
starts came in minutes 0–6 after a call, 10 in 6–12 and 9 in 12–18.
Relative to comparison moments, the middle band beat the last by
**1.20 percentage points**, with limits from −10.15 to +12.15.

@solucas1 identified the timing lead in [#2886](../../theories/failed/after-a-call.md).
@Tenischev [corrected the click finder](../gulf-mended/README.md) and
tested this window in [#4386](../group-turns/plan.md). On the 73,
the parent found **15** fitted starts of echo lines leaving the surface
between 6 and 12 minutes, against **6.3** expected. We recover those
counts. That answers whether starts are elevated in the specified
window. Here we ask a narrower question. If you have only one guess
at the six minutes when the **next** start will fall, does that window
beat both its neighbours?

## Follow one call

In encounter 23 the program marked starts 240, 475, 645 and 760 seconds
after the selected call. The middle window gets two marks in the parent
count. The first start is at 4 minutes. Here this encounter adds one
to the early window and zero to the others. In 36 and 67 an early
start also came first. In 40 both starts are in the middle and only
one can be first. That accounts for all five marks removed from 15.

## Call and control times

Each encounter contributes one selected call, eight comparisons and
one vote. The windows end at 6, 12 and 18 minutes, including the upper
endpoint. The controls lie 30, 33, 36 and 39 minutes on either side.
Each has room for the [four-minute curve fit](../gulf-fast-start/plan.md)
even for late starts, with additional recorded sound for nearby
competing fits. We verified coverage for every call and control.
No exclusion was needed. A control need not be free of calls.

| First fitted start | Calls of 73 | Expected from 584 controls | Excess in percentage points | 95% range |
| --- | ---: | ---: | ---: | ---: |
| 0 to 6 min | 7 | 5.125 | +2.57 | −3.21 to +9.02 |
| 6 to 12 min | 10 | 5.125 | +6.68 | −1.04 to +15.17 |
| 12 to 18 min | 9 | 5.000 | +5.48 | −2.03 to +13.67 |
| No such mark | 47 | 57.750 | | |

Subtract each control fraction from the corresponding call indicator
in the same encounter. Compare these paired differences across the
three windows. At zero time shift the middle excess is largest.
The [plan](plan.md) required both advantages to have a positive lower
limit on the 73. Neither clears it.

| Panel in #4386 | Middle over early, points | Middle over late, points |
| --- | ---: | ---: |
| Test, 73 | +4.11 (−6.85 to +15.24) | +1.20 (−10.15 to +12.15) |
| Development, 87 | +4.31 (−5.49 to +14.05) | +9.20 (+1.39 to +17.21) |

In the older 87 the first counts were 8, 10 and 3 against 4.50, 2.75 and
3.75. The apparent late difference is weaker on the 73. There is no
test of a difference between panels. This entire audit is exploratory.
The [three-minute counts](../group-turns/details.md#whales-that-leave-the-surface)
and earlier verdicts were known.

**Uncertainty.** The 73 calls span 63 UTC dates on 16 deployments.
Link the 140-minute records across both panels whenever they touch a
common UTC date, including links through other encounters. This gives
59 groups represented in the 73 and 74 in the 87. Resample groups
within each panel 50,000 times, giving every encounter equal weight.
The limits are percentile ranges. Nearby days and recurring animals
can still be related. Removing every group that touches the older
panel leaves 50 calls, with middle advantages +8.25 and +1.50 points.

## What could move the result?

- Dropping deployment `dep02_s9_2` reverses the middle advantage over
  late to −1.98 points. Dropping `dep03_s6` gives −1.63. Using earlier
  controls alone gives +2.74 and later ones alone −0.34.
- With all starts the call totals are 9, 15 and 16, against 5.375,
  6.375 and 7.500 at the same controls. The middle advantage over late
  is +0.17 points. Allow one vote in each band and it is −2.05.
- Removing anchors with any start in the preceding six minutes leaves
  66 calls and gives +1.15 and +1.99. A common 70-second shift earlier
  on calls and controls reverses the early comparison to −1.54.
  These are sensitivity checks. No timing error was estimated.
- Matching the [earlier rise and quiet](../group-turns/phase_turn.py)
  at least as strongly leaves only 42 calls, with 1, 3 and 5 first
  starts, and advantages of +15.08 and −4.21 points. After seeing the
  loss of support we also checked these same 42 with all eight controls.
  The corresponding values are +5.06 and −5.65. The reversal against the late band is
  already present before changing the controls for those calls. Strict controls can be
  further along the cycle than the selected call.

## Limits and replay

This counts fitted echoes. A whale can make several, or travel silently.
One recorder cannot identify who left or distinguish a response from a
caller or a group turning on its own schedule. The chosen call can depend
on later sound and the fitted time uses later echoes
([#4387](../gulf-phase/README.md)). These comparisons cannot be used as
a live forecast. See also the [earlier phase comparison in #5740](https://github.com/DenisSergeevitch/whales2human/pull/5740)
and [T01](../../theories/current/dive-intention.md). Test a sharper
timing prediction on new synchronized tags, with caller identity,
a documented listener still at the surface, and prior movement measured
on that same listener.

Use Python 3.11+ with NumPy from the project root. Tested on 3.12.16
and 2.3.5. No manual steps.

```sh
python3 -I experiments/gulf-first-start/count.py | diff -u experiments/gulf-first-start/results.txt -
```

Expect no difference. Codex checked SHA-256 on all eight files,
recounted the stored 6–12 minute starts and coverage on 4,320 rows,
and checked the first-start scores separately by an earlier-bin veto
and exact fractions. On the 73 the two contrasts are 3/73 and 7/584.

The derived tables are @Tenischev's [Gulf encounters](../group-turns/)
from [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell University and Woods Hole Oceanographic Institution,
Klinck, Ponirakis, Dugan and Rice, [NOAA NCEI 2023](https://doi.org/10.25921/5zsb-7z22)
under the NCEI terms in the source ledger. No original sound was read.
No S9 window touches the [unreliable dates](../repeated-recordings.md).
