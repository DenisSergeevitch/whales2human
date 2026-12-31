# Do the first two gaps change together or in opposite directions?

@lwroo with Hermes Agent · 29 December 2026 · exploratory reconstruction

**The scores were known before this branch.** This is an English rendering of the local plan fixed before computing these scores, not a pre-score Git commit. Earlier results and plans, table layouts, role, clock and section metadata in S01 and S19A, and the size of the flagged-row list were already known at design time. A preliminary check on start times suggested repeated opportunities on the seven development dates even with 600 ms between starts. That was not the inclusion rule. The tables were not blinded. No settings were selected on the later dates.

## Prediction

On the seven dates shared with [T-1887](../../theories/current/uneven-return.md), distinguish copying the **size** of unevenness from following **how the gaps change**: given B's next listed start, A's latest change should beat its earlier change and a model that already knows the direction from B towards A. If A lengthens both gaps and B shortens both, they still change along the same axis. Local persistence, reversion and drift of the whole exchange could explain the forecast without this rule.

The original comparison included [tempo drift](https://github.com/DenisSergeevitch/whales2human/pull/950), [gap order](https://github.com/DenisSergeevitch/whales2human/pull/4632), [convergence](https://github.com/DenisSergeevitch/whales2human/pull/4414), [within-coda slope](../../theories/current/coda-contour-contagion.md), [type switches](../../theories/failed/switch-contagion.md), [joint class changes](../../theories/current/joint-switch.md) and [count changes](https://github.com/DenisSergeevitch/whales2human/pull/4916). **Comparison added after scoring:** [T-850](../../theories/failed/two-opening-changes.md) also uses the Dominica S19A dates. It compares two changes from a shared opening, including whether both gaps shorten. Here each role has its own reference and reversing both changes preserves the score. This replay can settle whether the specified update reduced error on reused records, not whether a listener responded.

## Sample and clock

Use Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Use the following fixed list, one recorder per [date](../../tools/encounters.csv), not the raw `Date` strings. The selection used row count (largest, first on ties), excluding 106a for suspected tag loss and 133b for missing Focal. No stitching, partial dates or extra views from [S01](../../SOURCES.md#s01-dominica-dialogues) or other sources. Keep all sections of a date together. Animals may recur.

| Split | Date and recorder (prefix `sw`) |
| --- | --- |
| Main: hold out each entire date, train on the other six | 2014-04-16 106b, 2014-04-24 114b, 2014-04-29 119a, 2015-03-02 061b, 2015-03-19 078a, 2015-03-26 085a, 2015-03-31 090a |
| Secondary: apply one fit on all seven main dates, never train on these | 2015-04-01 091b, 2015-04-07 097a, 2015-04-10 100b, 2016-04-12 103a, 2016-04-24 115b, 2016-05-12 133a, 2016-05-13 134a |

All secondary dates are [spent](../README.md#which-recordings-count), including 12 April 2016, which is not in the S01 dialogues. See [known faults](../../tools/known-faults.md). Use `Whale` only within exact `Tag × REC × Bout`, not as animal identity. Round `TsTo`, `ICI1` and `ICI2` separately from decimal seconds to nearest integer microseconds, ties to even. An opening needs both gaps in [0.020, 1] s. A blank is invalid. Third click = start + both rounded gaps.

1. Visit each listed start once. At time t the start and role B are given, neither gap is. Within the section and bout, take starts in [t−20 s, t). Take the last two B (b0,b1) and the last non-B (a2); a2 must start after b1 and at most 5 s before t. Take the two preceding starts of a2's role A (a0,a1) in that window. Never substitute.
2. Abstain on missing history, a tie at any of the six starts anywhere in the section and bout, or an invalid prior opening. Each of the five third clicks must precede t−0.100 s strictly and precede the next selected start of that role. Do not require the entire coda to finish. Use no final count, duration, type, sequence number, animal ID or supplied pairing.
3. An opening may enter later histories regardless of its status as a target. If B's two gaps turn out invalid, drop the target without replacement and report losses by sign of the latest A cue. Unlisted calls are unknown.

## Target and forecasts

For gaps g,h in seconds let `v = (ln(g/0.2), ln(h/0.2))`, `m = (v1+v2)/2`, `r = (v1−v2)/2`. Write `shape = (m,r,|r|)`. For transition i→j use `d = vj−vi` and `X = tanh(d1/0.08) tanh(d2/0.08)`. Its sign is that of `Δm²−Δr²`; small movements in either gap have little weight. Write `step = (Δm,Δr,|Δm|,|Δr|,X)`.

Predict `y = (1+X(b1,B))/2`, a continuous score, not a class probability. Use `x = X(a1,a2)` and `z = X(a0,a1)`. A conflict means `xz < 0` and both absolute values ≥0.15. Before computing targets require ≥150 main forecasts, ≥4 dates with ≥10 forecasts each, and ≥30 conflicts spanning ≥3 dates. Stop without scoring if short. Repeat after target losses; on failure report feasibility only.

Fit ridge regressions on training rows only. Center each column and divide by its population SD in training (zero SD gives a zero column), then clip to ±4. Minimize summed squared errors plus 30 times the sum of squared slopes, with a free intercept. Clip each y prediction to [0,1].

- **H.** Shapes of b0 and b1, step b0→b1, five lags in seconds (t−b1, b1−b0, t−a2, a2−a1, a1−a0), counts of starts, B starts and distinct roles in the window, indicators B=1 and A=1. Add mean shape over all valid B openings in the window with third click strictly before t−0.100 s and mean X across adjacent entries of that filtered list.
- **R.** H plus shapes of a0,a1,a2; Δm, Δr and their Euclidean length for a1→a2; steps b1→a2 and a0→a1. R can already model movement towards A and uses the ingredients of x. This tests a particular nonlinear rule, not new independent information.
- **C.** Regress x on R's columns on the same training rows and clip its prediction x̂ to [−1,1]. Add `0.08(x−x̂)` to the clipped R forecast and clip again. For the mirror subtract it instead. For L add `0.08(z−x̂)` instead, again clipping. L substitutes the earlier cue without recalibrating it.

## Decision before scoring

Score mean squared error within date, then average nonempty dates equally. Gain = comparator MSE minus C MSE. Continue only if **all** hold:

- Main gains ≥0.001 against each of H and R, positive against each of mirror and L, and positive against R and L on conflicts alone.
- Positive gain against R after omitting each main date in turn and repeating cross-validation with refitting.
- Positive gain against R in each of the secondary and strict checks, each with ≥30 scores on ≥3 dates.

For the strict check retain main predictions without refitting. Exclude a six-opening set if any row appears in [the #4592 list](https://github.com/sergey-nechaev/whales2human/blob/10adfd0e015aedc4486f2325b11192cbf93173a4/experiments/s19a-rows/rows.csv) (header line 1, SHA-256 `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494`), if any two different openings have clicks ≤2 ms apart among their first three, if two starts are ≤1 s apart and both corresponding gaps differ by ≤2 ms each, or if any prior third click is not strictly before t−0.300 s. Count reasons separately. This diagnostic can use the target; it does not certify assignments.

Check train/test separation and that hiding current and future gaps leaves eligibility and features unchanged. Also report pooled scores, date variation and the upper bound against R with these predictions by choosing y=0 or 1 separately for each case to maximize gain. The threshold is a decision about further work, not a power calculation. Stop on any failure without searching for another coefficient. Post-score checks are separate from this decision.
