# A common 15.5 ms delay preserves receiver differences but can change the fit

In 465 departures from 93 simulated scenes, the departed track picked a uniformly delayed surviving fragment **6 times with late RMS and 3 with midpoint RMS** under independent timing errors. With errors shared by the direct path and its delayed copy the counts were 3 and 3. This [control](id-bandcopy-rejoinecho-plan.md) responds to the [#3398 review](https://github.com/DenisSergeevitch/whales2human/pull/3398#issuecomment-8094318401). The delay is motivated by [#3409](https://github.com/DenisSergeevitch/whales2human/pull/3409). Its observed arrival has no path label here.

Each row covers the same 2,325 early tracks. Wrong means failure to recover the direct continuation among issued decisions. It includes all departed issues and also a survivor picking its own copy, shown separately. Holds include all abstentions. Extra denotes the fifth post fragment. The entrant has no corresponding survivor.

| Method | Extra | Departed issued | Departed to extra | Own copy | Wrong | Held |
|---|---|---:|---:|---:|---:|---:|
| Late | Entrant |111|47|—|285|643|
| Late | Bottom image |76|11|0|196|703|
| Late | Delay, independent errors |70|6|201|383|699|
| Late | Delay, shared errors |66|3|21|199|713|
| Midpoint | Entrant |89|39|—|218|605|
| Midpoint | Bottom image |59|7|0|164|638|
| Midpoint | Delay, independent errors |53|3|194|345|623|
| Midpoint | Delay, shared errors |52|3|73|223|645|

The independent-error delay caused 199 new direct-link errors and removed 101 against the entrant for late RMS. Midpoint gained 197 errors and lost 70. Removing own-copy selections from wrong leaves 182 and 151 errors respectively. Which path counts therefore matters. No extra clicks were simulated for copies. All alternatives assume known grouping, full visibility and no attenuation.

## Timing and numerical ties

For a shared error realization, adding D to every receiver cancels in each difference. The largest observed discrepancy was below 9×10⁻¹⁶ s. However late RMS evaluates the early regression at t+D, changing its prediction by D times the early slope. The midpoint fit evaluates the original late line at 5−D instead of 5. Separate least-squares calculations verified both identities within 10⁻¹² s. Maximum changes in cost reached 4.74 and 5.56 µs. A 10⁻¹² s tie tolerance changed no decisions in the main table.

Subtracting D on all receivers before scoring is an oracle diagnostic. With shared errors the copied column then differs from the direct column by at most 1.14×10⁻¹⁶ s. Literal equality still let 13 assignments through to either duplicate per method in this replay, five to the copy. Treating alternatives within 10⁻¹² s of either row or column minimum as tied held all 13 in each case, leaving 1,112 late and 1,064 midpoint holds. Literal counts at this precision can vary by platform. With independent errors compensation left departed-to-copy counts unchanged at six and three.

## Replay

The [script](id-bandcopy-rejoinecho.py) uses the [moving image driver](id-centre-rejoinecho.py) and the frozen #3398 helpers adapted from @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) geometry and [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110). With Python and NumPy, both optional paths default to sibling locations.

```sh
python3 -IB experiments/id-bandcopy-rejoinecho.py experiments experiments/id-centre-rejoinecho.py
```

The [table](id-bandcopy-rejoinecho.csv) includes per-run counts. New and lost compare to the entrant under the same tie rule. The duplicate-pair column counts picks of either version in delayed-copy arms only. Five replacements per scene share trajectories. These counts describe the simulated timing choices and cannot estimate field path prevalence or identification accuracy.
