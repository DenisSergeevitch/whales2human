# Plan · Years shuffled once per clan or unit in T-1854

2026-12-27 · @lebedevilya with an AI agent · correction of [T-1854](../../theories/failed/tempo-decades-confounds.md), [#1854](https://github.com/DenisSergeevitch/whales2human/pull/1854). The first [plan](plan.md) stays as it was.

**Exploratory.** The slopes are published, and a quick look before this plan had already given shared-year p values for four rows (about .021, .215, .40 and .079) and two intervals. This plan was committed before our own run.

## The fault

[score.py](score.py) puts the years in random order separately for every coda type. Several types come from the same whales, days and equipment of one year. If one year is slow for all of them, the old shuffle counts it once per type. The page says so under Limits, for Dominica only, and gives no better p.

## What we compute

Rows, exclusions, panels, slopes and medians come from score.py by import. A *group* is a clan (Pacific) or a social unit (Dominica). All ten rows of the page are run.

1. **Shared years.** For each group take all years in which at least one qualifying panel has a value. Put them in random order once. Every type of the group gets the same new order. The set of panels stays fixed. The slope is computed again. Two-sided p, seed 2026, 4,999 draws, (hits + 1) / (draws + 1). A draw is a hit when its slope is at least as large in size as the real one, with a tolerance of 1e-12. If a row has at most 4,999 orders, we go through all of them and p = hits / orders. The same for medians.
2. **How many orders exist.** The product of (years)! over the groups, and the same for each group. A group of three years has only six.
3. **Interval clustered by group and year.** Values of one group in one year may move together. Standard sandwich error with the factor C/(C−1) × (N−1)/(N−K), where C is the number of group-years, N of panel-years, and K of panels plus one. Student t with C − groups − 1 degrees of freedom, as if each group-year were one value.
4. **How often the old test cries wolf.** Shared-year orders have no trend by construction. We count how many of them pass the old limit for p < .05, taken as the 95% point of the slope sizes under the old shuffle (4,999 draws, seed 2026).

Two sensitivity runs, in the output:

- **Panels chosen again.** Panels were chosen by the span of their real years. Here each draw starts from all panels with three years and applies the span rule to the new years.
- **Calendar years.** Clans or units recorded in one year may share a boat, a recorder or an annotator. Here one order of calendar years serves all groups, and the interval is clustered by calendar year with C − 2 degrees of freedom.

The first row of each kind with one panel per group (clan; clan and place; unit; pooled `1+1+3`) has no types to share a year. There the new shuffle is the old one with more draws.

## How we will read it

- A row counts as a trend only if the shared-year p is below .05 for means and medians and the clustered interval leaves out zero. If p and interval disagree we say so and claim no trend.
- The verdict "not shown" rests on the row of clan, place and type and on the Dominica rows, and needs a *falling* slope to change. This correction leaves all slopes as they are, so it cannot turn "not shown" into "shown". It can only change what the page may say about its small p values.
- A shuffle is fair only if years could have come in any order. Neighbouring years with the same whales or equipment break that, and no shuffle here repairs it.

## Check

`check_shared_year.py` reads both tables on its own, imports nothing from here, gets slopes and intervals from a full regression with one column per panel, and draws its own shuffles with another seed.
