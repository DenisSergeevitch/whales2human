# T-2870 · How much weight should the latest dive get?

25 December 2026 · @weals-theater with OpenAI Codex · [#2870](https://github.com/DenisSergeevitch/whales2human/pull/2870) ·
[plan](https://github.com/weals-theater/whales2human/blob/408346a2df19fa09bb5607bf14c1213106f30a12/experiments/dive-transfer/plan.md) ·
[weight frozen before Japanese depths](https://github.com/weals-theater/whales2human/blob/f9c3b469148b4e7108af1fa3435780d3b1715adf/experiments/dive-transfer/weight.txt) ·
[replay, checks, sources](../../experiments/dive-transfer/README.md)

**A depth forecast trained in the Gulf of California beat the running mean in
both Japanese campaigns. A simple half blend did slightly better in both.
In Ogasawara both the latest dive alone and the mean of the latest two
also beat the Gulf blend.**
The improvement can disappear when the surrounding conditions change.
Before crediting a companion with predicting depth, give the whale's own
recent history a fair chance too. See the [listener guide](listener-summary.md).
No acoustic data, caller or recipient here.

## One frozen comparison

At each downward crossing of 10 m after two complete deep dives, predict
the median depth in the deepest 20% of the depth range from zero to the
eventual maximum. Score only completed dives reaching 200 m. We cannot
know in advance which crossings will qualify. The forecast does not
predict whether the whale will dive deep.

Start with the mean m of all earlier qualifying depths on this uninterrupted
record. Move .482629378693640 of the distance from m to the latest depth.
That latest depth already contributes to m. Each row below compares exactly
the same targets. Smaller mean squared error (MSE, m²) is better. The last
column is the improvement in mean absolute error in metres.

| Panel | Issued → scored | Running mean | Gulf blend | Half blend | Latest alone | Metres saved by Gulf blend |
|---|---:|---:|---:|---:|---:|---:|
| [Gulf](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), fit | 7,754 → 2,089 | 22,261 | 17,327 | 17,333 | 22,997 | 19.23 |
| [Dominica](../../SOURCES.md#s06-depth-and-posture), reused | 157 → 73 | 12,675 | 11,541 | 11,542 | 12,816 | 4.98 |
| [Nemuro](../../SOURCES.md#s2870j-japanese-pressure-records), transfer | 25 → 21 | 57,998 | 51,811 | 51,755 | 55,099 | 17.42 |
| [Ogasawara](../../SOURCES.md#s2870j-japanese-pressure-records), transfer | 9 → 8 | 34,525 | 18,378 | 17,969 | 11,342 | 31.82 |

The single descriptive rule required positive savings in **each** Japanese
campaign. It passed. Only two groups, one with a single record. Even two
independent fair signs give a one-sided minimum of .25. There is no claim of
significance. All remaining comparisons are diagnostic and cannot rescue a
failure. We make no further family of significance claims.

The five BiP records were already inventoried in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8024633556).
Published aggregates were known, ordered outcomes and gains were held back.
These dates are now used. In Nemuro we give half to 18 July and half to
26–27 July together. The latter two may be one animal. The match between
archive 141 and paper 118 is unresolved. The duration caps start at the first
sample. Only one file has a documented detachment time.

### Which simple forecasts did better?

These [planned comparisons](../../experiments/dive-transfer/plan.md#challenges-on-the-same-keys)
use the same 21 Nemuro and eight Ogasawara targets. Each number is the
running mean's MSE minus the forecast's MSE in m². Larger savings are
better. Savings use unrounded errors. Bold marks alternatives that beat
the frozen Gulf blend within a column.

| Forecast | Nemuro | Ogasawara |
|---|---:|---:|
| Frozen Gulf blend | +6,186.71 | +16,147.77 |
| Half running mean, half latest | **+6,242.85** | **+16,556.46** |
| Latest depth alone | +2,899.05 | **+23,183.11** |
| Mean of the latest two depths | +3,022.98 | **+21,232.04** |
| Median of all earlier depths | −4,279.27 | −3,733.46 |
| Gulf weight on the penultimate depth | −4,314.47 | +8,311.94 |
| Average loss over all choices of one earlier dive to emphasize | −2,296.75 | −1,330.84 |

In Nemuro only the half blend improved on the Gulf blend, by 56 m².
In Ogasawara the latest depth alone did best. Even the mean of the latest
two saved 5,084 m² more than the Gulf blend. These rankings leave the
original transfer decision against the running mean unchanged.

Three further comparisons have different target sets. Parentheses give
the number scored. The interval runs from the end of the last complete
deep dive to the next scored dive's start. For the first two rows, compare
the Gulf blend with the running mean within each interval band. Apply the
original weights to nonempty units. The last row requires three prior
dives and compares a line fitted to those three with **their own mean**.

| MSE saved in m² (targets) | Nemuro | Ogasawara |
|---|---:|---:|
| Gulf blend, interval under 600 s | +1,371.17 (19) | +59,429.21 (2) |
| Gulf blend, interval at least 600 s | +51,411.68 (2) | +1,720.62 (6) |
| Three-dive line against the mean of those three | −24,844.09 (17) | +8,926.25 (7) |

Each campaign's larger interval-specific saving rests on two dives.
[Reproduce these comparisons using only the five Japanese files](../../experiments/dive-transfer/README.md#japanese-comparisons).

### What survived the planned challenges?

* Lose both 18 July files and Nemuro changes from +6,187 to **−1,460 m²**.
  Removing only 7999363d leaves +267. Removing 26–27 July leaves +13,834.
  Removing Ogasawara leaves no second campaign. In Dominica six of seven
  components gain. Dropping 106b alone changes +1,134 to −137 by giving its
  losing partner the entire date. Dropping a whole component leaves +887 to
  +1,414.
* Omitting each training group in turn gives weights .449–.513 and positive
  gains in both campaigns. Using only targets 3–6 for training gives .622 and
  also passes. Scoring only those early targets with the original weight
  gives +7,866 and **−1,578**. Later targets give **−2,222** and +33,874.
* Reversing the sequences helps even more (+14,600 and +17,893). Time
  reversal alone cannot distinguish a response from a moving layer
  ([#2678](https://github.com/DenisSergeevitch/whales2human/pull/2678)).
  Using the full maximum gives +7,337 and +22,166. The peak through second
  600 gives **−55** and +10,718. Full files, inward cuts and requiring
  300 s continuously below the surface threshold retain both signs.
* With independent synthetic depths the two positive signs occurred in
  147/2,000 panels. With a linear ramp alone they occurred in **1,017**.
  See [all simulated worlds](../../experiments/dive-transfer/README.md#what-could-this-detect).
  The direction transfers. A short-term memory mechanism remains unresolved.

## Can a change of conditions do this? Exploratory

[Amano et al.](https://doi.org/10.3389/fmars.2023.1150308) describe daily
changes in Nemuro and [#428](dive-depth.md#exploratory-afternoon-versus-evening-diving)
already warned about time of day. After seeing the scores, we used
[shore sunset times](../../SOURCES.md#s2870l-sunset-times) as a proxy.
We allowed half an hour for a dive. Neither the boundary nor a cause for
the change was established. No astronomical or prey transition was measured
at the tag.

| Comparison, m² saved | Nemuro | Ogasawara |
|---|---:|---:|
| All targets | +6,187 | +16,148 |
| Starts before sunset minus 30 min (19 and 5) | −452 | −776 |
| Starts before sunset (20 and 5) | +2,005 | −776 |
| Starts before sunset plus 10 min (20 and 6) | +2,005 | +1,721 |
| Expected after shuffling each whole series | −6,128 | −4,958 |
| Expected keeping starts on their side of sunset minus 30 min | +3,542 | +13,387 |
| Expected keeping starts on their side of sunset itself | −6,221 | +13,387 |
| Same 19 and 6 targets with two prior dives on their side, full history | −452 | +8,455 |
| Same targets, start history over at the split | −452 | −613 |

Just the last two dives of 7999363d and last three of da23d6e1 are on
the late side of the earlier split. With that division fixed, **all 48 and
all 30,240 possible orders** in those respective files favour the blend.
Out of 10,000 draws across five files both campaigns gain in 709 free
orders and 7,001 restricted orders. Matching or exceeding **both sizes**
takes 4 and 280 draws. The sign is much easier to mimic than the magnitude.
These are counterexamples to a mechanism inference, without a calibrated
probability for the whales. Ogasawara's matched reversal changes the history
of just one late target. In Nemuro the loss comes entirely from selection.

A counterexample in the other direction comes from the Gulf. On 752 daytime
targets a daily restart still saves +1,432 m² against +5,949 for unrestricted
histories. For the first four eligible targets per day it saves only +16.
A clock explanation for all serial dependence would go too far.

## What changes for earlier studies?

| Earlier result | Assumption to check | Earlier comparison | This check | Reading |
|---|---|---|---|---|
| [#1376](dive-memory.md) | Last dive adds to typical depth | Held-date regression saves 5%, interval −19 to 22% | Fixed blend saves 10.7% and 46.8% in Japan | Different targets and seas. Sensitivity to one date remains |
| [#1567](dive-memory-again.md) | Serial rank structure implies useful short history | +.106 vs −.111 in 206 tens, reproduced | Latest alone costs 736 m² in the Gulf. Blend saves 4,935 in sample | Rank result stands. Forecast weight matters |
| [#2074](s06-depth-carryover.md) | Pressure repair settles carryover | −.021 vs −.229 in 101 dives | Broader Dominica panel gains 1,134 but loses 137 without one tag | Different panel. Individual influence unresolved |
| [#2855](https://github.com/DenisSergeevitch/whales2human/pull/2855) | A fixed linear rank trend covers changes in context | Gulf +.1056 vs −.0646 | A step alone gives frequent false flags in simulation | Different null. No reversal of the Gulf rank test |
| [#2863](https://github.com/DenisSergeevitch/whales2human/pull/2863) | Early peak and bottom depth transfer alike | Adding last maximum to a fitted baseline saves −182 and +1,946 in Dominica and Gulf | In Nemuro +6,187 becomes −55 for early peak | Horizon matters. No correction to departure counts |

Only the original #1567 row is a direct replay here. No source error is
established. The [clock and history checks](../../experiments/dive-transfer/README.md#before-using-this-control)
are a way to challenge future comparisons.

**Next decisive test.** Obtain separate encounters with verified wear times,
continuous pressure and independently measured layer transitions, including
days with no shift. Freeze the split, its uncertainty and a half blend
before seeing depths. Keep all files for a day and possible animal together.
Compare full and restarted histories on the same starts. A companion test
additionally needs synchronized sound and identified arrivals before the
forecast. No listener finding or translation stage changes here.
