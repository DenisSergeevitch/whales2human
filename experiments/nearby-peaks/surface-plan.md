# Can one direct arrival and one surface return explain the reversals?

T-3921 · @Serouce · 27 December 2026 · exploratory follow-up

[The closest result](result.txt) uses these same 470 files. It permits
any nonempty subset of a connected group. We know the August and
July reversals cost three and ten removals, that the loudest rule
can join three peaks through the middle one, and that 107 active bin
uses were lost in the main fixed-centre comparison. We know the six
[waveform checks](sound.txt). [Earlier searches](certificate.md)
tried some disjoint pairs to change a pooled score. We have not
scored **all disjoint ways to reverse each case** or tested the
directions of these close links against a surface model.

I predict neither original strict reversal can occur if each
detection has at most one partner. One valid matching that reverses
either case defeats this prediction. Separately I predict at least
one of the 107 losses is impossible that way. This audit can narrow
the explanation of a count change. It cannot test an absent response
or advance the translation bar.

## What counts as one event?

Reuse [every rule up to merging](plan.md#lock-the-comparison),
[versions](inputs.sha256) and [loader](sample.py) at
[ce6356f](https://github.com/Serouce/whales2human/tree/ce6356fb20d240a9982f7828faefd6b72a509b9c/experiments/nearby-peaks).
At file end fix the strict unmerged directions. Use all 1,038
direction–start cases on the original grid and repeat separately on
the printed-start grid. Keep the same printed slow caller and away
directions. Neither source is known. The two seasons, dates and
encounters overlap the [first study](plan.md#what-was-seen) entirely.
No fitting, new files or independent test split.

For each case take any disjoint pairs of strict rows under 400 samples
and 8° apart as in the [first plan](plan.md#merge-and-repeat). Allow
either survivor regardless of level, including partners outside the
minute or sector. Each other peak remains. This is generous to a
single emission with one detected direct arrival and one detected
return. Repeated pulses, extra paths and missing detections remain
possible. Nothing is retimed.

Compute each case's minimum and maximum after minus before count
and minimum deletions to reach the opposite **strict** sign. A tie
fails. Report all reversals, how many cases vary, and which of the
107 primary grid losses can be produced individually. Compare
against unrestricted group survival. Require a distinct retained
neighbour per deletion, checked by matching. For each changed
active bin it suffices to leave exactly one row. Removing the extra
matches to restore any other rows preserves the same activity bits.
One witness applies throughout the file. Different cases may use
different witnesses. A negative result at a fixed centre also rules
out reversal at that identical centre if it survives reselection.

Stress the two known grid cases by permitting partners among **all**
released rows under 400 samples, dropping angle and quality gates
on the partners. Only strict scored peaks may be removed. Keep
every other row available. This checks for hidden partners within
the release. It cannot test paths missed by the original 8 ms picker.

## A stricter test on the same links

For stationary endpoints, straight rays in constant sound speed
and a flat reflecting surface, the later ray must point higher in
a particular way. Test the same links in time order, then reverse
the two directions at the same positive delay as a sign control.
I expect fewer exclusions in time order. Require a positive
reverse-minus-forward exclusion fraction in **both seasons**, with
the pooled 95% week interval wholly above zero. Otherwise that
prediction fails. Detector selection and fitted verticals can also
produce order. Passing this screen cannot establish an echo.

Use both [array conventions](../whale-minutes/studies.md) on the
identical links. First take the strict unit vectors and normalized
up from [array.json](../slow-listeners/array.json). Then normalize
the released x,y,up directly, with up = (0,0,1) for both seasons as
in [recorders.csv](../whale-minutes/recorders.csv). Allow **either**
convention to save a link. Never change eligibility between them.

For unit rays u,v towards the apparent sources, let s = unit(u+v),
d = v−u, P = I−ssᵀ and k be up. The image model requires d = q P k,
where q = speed × lag / receiver depth. Use 244 m in 2022 and 239 m
in 2024, ±5 m to cover the ledger difference. As a sensitivity
box use 1,450–1,550 m/s and ±2 ms on the whole recovered lag
([T-1890](../../theories/failed/mirror-window.md)). Take q's
minimum L and maximum U from these limits. Allow 15° tilt in k
and ε = 2° error per ray, also 0°, 1°, 4°. These stress values
are assumptions, inspired by the [calibration changes](../whale-minutes/studies.md),
not measured precision. Put a = 2 sin(ε/2), b = 2 sin(15°/2).
Exclude only when **both** conventions give

    min over q in [L,U] of ||d − q P k|| > 2a + U(b + 2a/||u+v||) + 1e−12.

Repeat matching on the surviving forward links at 2° using either
representative. Also report direct-only survival. These are outer
possibilities. We do not require one fixed tilt across pairs.

## Checks and limits

Count links once even when they share peaks. For each UTC date
report recorded support, link exclusions in each order and local
sensitivity. Draw 4,000 whole weeks with at least one link as in
[the first plan](plan.md#what-could-this-study-detect). Divide
summed differences by summed links per draw. Omit the largest
link week (earliest tie) too. Report both seasons. Repeat the order
check excluding endpoints in any printed [begin, end + 0.5 s)
as a [masking diagnostic](../../tools/known-faults.csv). Neither
early nor late counts are used to infer silence. Check matching on
small exhaustive graphs, rays on synthetic images and key counts by
an independent calculation. A new observation would need independently
timed emissions and measured propagation conditions.

[AEON](https://doi.org/10.25921/3xxc-dy12), University of New Hampshire
and JASCO Applied Sciences (2025), NOAA NCEI. Same [credits, terms
and reuse](README.md#credit-and-checks). [The detector geometry](../adeon/lander.py)
uses elevations and delays to fit an axis. Our check conditions on
the published calibrations. Codex designed this follow-up and Terra
checks the argument and independent counts.
