# Plan: can a clock fitted on other excerpts name the caller of a shared coda?

@aklto with Claude Code · 2026-12-23 · branch `hear-who-clock-residual` · status: **plan, written before any residual was compared with a credit**

## Question

A coda logged on two tags of one day is one call. Its two time stamps
differ by the tags' clock offset plus the difference in travel time to
the two tags. A call by the first tag's wearer reaches the first tag
earlier, so its offset sits below the pair's clock line. A call by the
second wearer sits above it. Earlier work compared calls **within one
excerpt** ([#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940),
T-395, #81), which needs no clock but decides only excerpts in which
both wearers call. Or it split a clock line by credit **after fitting it
on the same codas** ([T-877 D4](../theories/current/depth-credit.md)),
which makes the line depend on the codas tested.

Here the clock for each excerpt comes **only from the matched codas of
the other excerpts** of the same tag pair (leave one excerpt out), with
no label. Each coda's residual from that line names a caller by its sign.
The rule uses no `Focal`, no role, no pulse interval and no loudness.
We ask how often it agrees with single `Focal` credits on tag pairs not
used to set its threshold. We also ask which wearer it names for the codas
credited to both wearers, 37 of them on 29 April 2014.

## Progress check this targets

Stage 1 **Hear**, check **settled** (3 of 4 now). **This design cannot
pass "settled" by itself, and the bar will not move under any outcome.**
Arrival puts a source nearer one tag. It cannot tell that tag's wearer
from a loud companion beside it, the rival #1940 left open. The result
that would pass "settled" is a caller rule that agrees with arrival on
independent dates **and** separates the wearer from a companion within a
few metres. No public S19A field can do the second part. What this study
can add is the label-free half: whether single `Focal` credits follow
arrival **across** excerpts, held out by tag pair. If H1 below holds,
that rival is narrowed to "a companion within a few metres of the tag".
If it fails, between-excerpt clocks cannot check credits on these data.

## Closest open PRs (searched open-prs.tsv for: caller, attribution, focal, double credit, clock offset, two tags, same coda, IPI, received level, arrival, heard first, residual, signature)

- **#1940** (@aklto, this lane's earlier run): within-excerpt arrival
  order and a pulse-interval rule on the same matched codas. Its arrival
  gate rests on 1 April 2015 only. Here: one label-free clock per excerpt
  from **other** excerpts, so a coda can be decided when only one wearer
  calls in its excerpt. No pulse interval is used.
- **#1182** (@maxoon-netizen): two-way timing on two-tag dates,
  inconclusive (3 close pairs). Here there is no two-way timing. It is a
  one-way residual from a leave-one-out clock.
- **#1987** (@SeiOkami, draft): whether linked views repeat whole IPI
  vectors. A different cue (pulse interval), same matched views.
- **#1717** (@SeiOkami): half-interval IPI readings across paired tags.
  Pulse interval, not timing.
- **#66** (@AlexVolkov31): 45 double credits unresolved by reannotation.
  Here we give a label-free timing reading of the double credits.
- Merged and closest: T-877 D4 split the fitted line by credit (+9.47 ms
  on 119a/b, mainly one cue). Its review found the line not independent
  of the credits. T-1338 named the maker of shared **search clicks** on a
  Norway pair under a fitted clock. T-714 checked role partitions across
  views.

## Data

[S19A](../SOURCES.md#s19a-retagged-deployment) `retag.csv`, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
(matches [inputs.sha256](inputs.sha256), checked 2026-12-23).
Hebrew month names in `Date` are normalised (מרץ = 03, מאי = 05).

## Matching (label-free, rule copied from the #1940 plan)

Origin: [#1940 plan](https://github.com/DenisSergeevitch/whales2human/pull/1940),
"Matching", reimplemented here with separate code. We do not run #1940's code.

- Tag pair order: alphabetical. The **first** tag is X, the second Y.
- Two rows on different tags of the same normalised date are candidates
  when `nClicks` are equal and ≥ 3 and every `ICI1..ICI(n−1)` agrees
  within 2 ms (≤ 0.002 s).
- Offset `o = TsTo_X − TsTo_Y` (s). Mode: the 1 s bin `floor(o)` with
  the most candidates; centre = median offset of candidates in that bin.
  Keep candidates with |o − centre| ≤ 5 s.
- One-to-one: sort kept candidates by the largest ICI difference, then
  by |o − centre|, then by row numbers. Accept greedily if neither row is
  already used.
- Excerpt pair `e` = (`REC` of the X row, `REC` of the Y row).

## Rule R (leave-one-excerpt-out clock residual)

For matched coda i in excerpt pair e on pair (X, Y), with `t = TsTo_X`:

1. Fit an ordinary least squares line `o = a + b·t` on all matched
   codas of the same tag pair **not** in e. Require ≥ 2 other excerpt
   pairs and ≥ 5 codas, else R abstains ("no clock").
2. Residual `r = (o − (a + b·t)) × 1000` ms.
3. r ≤ −τ → caller is X's wearer. r ≥ +τ → caller is Y's wearer.
   |r| < τ → abstain.

**Sign check.** `o = (C_X − C_Y) + (d_X − d_Y)/c`. A call by X's wearer
has d_X ≈ 0 and d_Y ≈ range, so `o` falls below the clock line.

**Choice of τ on the development pair only (090a/b, 31 March 2015).**
Grid {0.5, 1, 1.5, 2, 3, 4, 6} ms. Take the smallest τ at which R agrees
with single `Focal` credits on ≥ 0.90 of ≥ 20 decided single-credited
codas. If none qualifies, take the τ with the highest agreement among
those with ≥ 20 decided (ties go to the smaller τ). If no τ has
20 decided, τ = 2 ms. Frozen before any held-out number is printed;
the scorer prints development first and then the held-out pairs.

## Credits (the comparison, not ground truth)

`Focal` on the X row and the Y row: **single X** (1, 0), **single Y**
(0, 1), **double** (1, 1), **neither** (0, 0). Agreement = R names the
singly credited wearer. Single credits agreed with within-excerpt arrival
in 149 of 153 held-out comparisons in #1940, so they are the best
available reference, but they are labels made partly from loudness
(#748) and are not truth.

## Split

- **Development:** 090a/b (31 Mar 2015).
- **Held out:** every other tag pair with ≥ 3 excerpt pairs. By the
  #1940 table, that should be 119a/b (29 Apr 2014), 091a/b (1 Apr 2015)
  and 078a/c (19 Mar 2015). 133a/b (12 May 2016) is held out if it
  has the excerpts. Pairs where R abstains everywhere are reported as such.
- All dates are reused (see [which recordings count](README.md#which-recordings-count)).
  "Held out" means not used to choose τ. They are not new encounters.

## Unit and uncertainty

The unit for counting is the matched coda. Clock error is shared within an excerpt
pair (T-877 found residuals clustering by cue: 5.25 ms between cues against
1.41 ms within on 119a/b), so **the excerpt pair is the resampling unit**.
Report codas, excerpt pairs and dates; Wilson 95 % over codas (for
reference only); bootstrap over excerpt pairs of the held-out set
(2,000 resamples, seed 1, numpy default_rng); excerpt-majority
agreement (an excerpt agrees if more than half its decided
single-credited codas agree; ties are reported and not counted).

## Hypothesis H1 and decision (held-out pairs pooled)

- **Holds:** ≥ 30 decided single-credited codas in ≥ 6 excerpt pairs on
  ≥ 2 dates (≥ 5 decided on each of 2 dates), coda agreement ≥ 0.85,
  excerpt-bootstrap 95 % lower bound ≥ 0.60, and excerpt-majority
  agreement in ≥ 75 % of decided excerpts.
- **Fails:** coda agreement ≤ 0.60 with ≥ 30 decided codas.
- **Inconclusive:** anything else, including too few decided codas.

Expected direction: agreement above 0.5, because single credits follow
within-excerpt arrival (#1940). The strongest competing explanation is that
**clock wander between excerpts** is larger than the travel-time
difference (wearers within a few metres). Then residual signs are set by
clock error and agreement falls toward the share of the dominant credit.
Checks: (C1) agreement of the constant rule "always the majority single
credit of the pair" on the same decided codas (a base-rate rival R must
beat, reported beside H1); (C2) within-excerpt residual SD against
between-excerpt SD; (C3) a 2,000-draw null that keeps each excerpt's
codas and credits but flips the sign of the whole excerpt's residuals at
random (seed 2). It preserves clock-error clustering and asks whether
the agreement exceeds what excerpt-level sign noise gives.

## Secondary and sensitivity (reported, not gates)

- S1: clock by linear interpolation between the median (t, o) of the
  nearest other excerpt pairs before and after t, flat beyond the ends.
- S2: held-out without 1 April 2015 (091a/b).
- S3: τ one grid step either side of the chosen value.
- D1: R's calls on double-credited and neither-credited codas, by pair
  (descriptive; 119a/b is of most interest).

## Products

`experiments/hear-who-residual-excerpts.tsv`: per tag pair and excerpt
pair the number of matched codas, the first `TsTo` on X, the median offset,
the leave-one-out predicted offset at the excerpt's median t, the median
residual (ms), its within-excerpt SD and the counts of single X,
single Y, double and neither credits. Times and counts only, no source rows.

## Data already seen before this plan

#1940's page (match counts per pair, offset medians and ranges, OLS
drift and residual SD per pair, double-credit counts and within-excerpt
arrival counts) and T-877's page (D4 split by credit: +9.47, +0.24,
+0.37, +2.40 ms; residual clustering by cue; the 078a/c cues ~49 ms
apart, the cue credited to 078c lower in T-877's `t_Y − t_X`). Both are close to the answer for 119a/b and
078a/c, so those two pairs are **not blind**. For this branch I ran one
label-free check: whether matched views have identical ICI or IPI
values (they do not, on any pair). I have not computed any residual by
credit.

## Notes settled while coding (before any score)

- 2026-12-23: some rows have more than 41 clicks, but the table holds
  only `ICI1..ICI40`. For those rows the match compares the 40 listed
  ICIs.
- 2026-12-23: some rows have an empty `Focal`. A matched coda with an
  empty `Focal` in either view is "unknown". It is matched and enters
  the clock fit, but it is not scored for agreement. (Added after review: found when the
  first run stopped with an error before printing anything. These two notes
  were committed together with the results.)

## Commands

```sh
python3 -I experiments/hear_who_residual.py RETAG_CSV experiments/hear-who-residual-output.txt
python3 -I experiments/hear_who_residual_check.py RETAG_CSV
```
