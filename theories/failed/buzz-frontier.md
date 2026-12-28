# T-2061 · Does B follow a first buzz beyond the depths it has visited?

**Only twice in 26 forecasts was the next pursuit closer to the new depth
than to the edge of B's previous range. In both cases B had already covered
over 80 m toward it in the minute before A's rapid clicks began.**

@ormeilu with OpenAI Codex · [#3750](https://github.com/DenisSergeevitch/whales2human/pull/3750)
· exploratory · [Movement guide](../current/listener-summary.md)
· [Plan committed before scoring](https://github.com/ormeilu/whales2human/blob/aa022197096bd0c1effa55409d73b297434fa9ae/experiments/buzz-frontier/plan.md)
· [All forecasts](../../experiments/buzz-frontier/output.txt)
· [Replay](../../experiments/README.md#first-buzz-beyond-the-other-tags-range).

[T-2061](towards-buzz.md) asked about one minute of swimming.
[#3696](https://github.com/DenisSergeevitch/whales2human/pull/3696) chose
between two callers on a Mediterranean trio. We left that encounter out
and asked about the **depth of the next listed pursuit** on five other,
previously studied pairs. Unlike [T-326](buzz-layer-depth.md), B must
already have a pursuit in the same hunt. A buzz here means a burst of
rapid clicks, a proxy for a pursuit. No capture was observed.

## What counted

Five seconds after tag A first listed ten successive gaps under 0.1 s
in a 50 m depth band in this hunt, forecast the depth at which tag B
will next complete such a series within three minutes. A's depth X must
be at least 30 m beyond B's observed range in its current hunt. The rival
E is the nearest depth B had already visited. A hunt is a stretch of
listed clicks without a gap of eight minutes. It can span surface time.
The 255c screen yields a single such stretch. Depth gaps and missing
buzzes can make familiar water appear new.

The ten lists supplied 497,733 distinct marks after screening within tags.
Of 960 deep trains, 583 repeated bands, 5 lacked A history and 169 lacked
B history. We vetoed 29 possible copies and 12 active B sequences.
Another 31 lacked a prior pursuit and 63 were within 30 m of one.
Of 68 remaining issues, 37 lay beyond B's range. Eleven had no listed
target in time. None ran off the end of the list or had a target already
started across the cutoff. Missing marks cannot establish silence.

## Absolute errors in metres

The last row gives each date equal weight. H uses the earlier B pursuit
nearest X. Earlier A uses its position a minute before the cue. Trend
continues B's last minute of movement for one more minute.

| Pair | Scored / issued | X | E | H | Earlier A | B now | Trend |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica 140 | 5/5 | 88.49 | 48.43 | 58.99 | 68.32 | 34.18 | 18.13 |
| Norway 241 | 3/9 | 168.89 | 14.40 | 12.94 | 95.86 | 10.39 | 32.18 |
| Norway 255 | 6/10 | 352.40 | 56.94 | 68.83 | 291.66 | 54.94 | 47.48 |
| Norway 259 | 11/12 | 377.05 | 61.70 | 66.45 | 329.38 | 31.24 | 39.73 |
| Azores 215 | 1/1 | 246.99 | 71.34 | 65.33 | 155.33 | 67.45 | 22.31 |
| Five dates | 26/37 | 246.76 | 50.56 | 54.51 | 188.11 | 39.64 | 31.97 |

X needed to save 5 m over E. It cost 196.20 m and missed by more than
20 m every time. Dropping any date left a cost of 166.41–235.23 m.
These are five groups with one contributing a single target. Counts of
forecasts are descriptive. No test of a biological absence follows.

* Even the first issue per directed B hunt cost 124.55 m (15/18 scored).
  Counting each B target once left 22 cases and cost 173.59 m.
  When B was not approaching at issue, X cost 250.18 m (7/13, three dates).
* Beyond B's **entire screened history**, X cost 239.98 m (16/25, four dates).
  Requiring only a new pursuit depth let in previously traversed water.
  X still lost to H by 118.44 m (53/68, 12 wins, 41 losses).
* Shifting A by −10 or +10 s replaced 10 or 8 of 37 issues respectively.
  The other 27 or 29 retained the same outcome. X still cost 188.47 m
  (26 scored) or 179.90 m (27). These shifts stress selection and order.
  They are not validated clock bounds.

## Did the only two wins begin before the sound?

The planned pretrend ends five seconds after completion. For the two wins
we also [moved its endpoint before the first click](../../experiments/buzz-frontier/challenge.md).
On 140b → a (key 54530/17), X missed by 39.75 m against 108.98 m for E.
B had already closed 93.88 m. Its own trend missed by just 14.48 m.
On 255c → b (0/28), X missed by 127.32 m against 278.55 m for E and
179.03 m for trend. B had closed 84.74 m. Both earlier approaches
remain positive at either clock shift, although the second cue drops
out at −10 s. In contrast, 259a → b (18883/34) missed by 601.79 m,
against 45.28 m for E and 7.43 m for trend.

**Could a smaller move help?** After seeing the losses we allowed one
common fraction of the distance from E to X. Absolute error is linear
between successive fractions where a prediction hits its target. Checking
all those points and both ends gave zero weight to X, even after deleting
any date. Starting from trend also gave zero overall, though dropping
215 allowed a 0.94 m saving and dropping 241 allowed 0.11 m.
This [hindsight bound](../../experiments/buzz-frontier/check.txt) covers
only that family of adjustments.

## Limits and replay

[Marques and the field and annotation teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supply tag, seconds and depth. [Wensveen et al. and 3S-2019-OPS, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
supply the initial Norwegian baseline only. Neither input gives an independent
prey map. Bathymetry and buzz flags cannot substitute for one. We found no
matched prey series in [the exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062).
The [known short lists](../../experiments/buzz-marks/README.md) include
241b and 259b. The loss on 255 alone was 295.45 m. Depth separation and
the coincidence screen cannot establish two makers, continued attachment,
a direct path or receipt. Shared prey, masking and unequal detection remain.

Codex designed the comparison and rebuilt decisions after truncation
and with a mark exactly at issue. A separate decimal reader with fixed
windows and a different train detector agreed on all 211 issues across
three clocks, including exclusions after issue and errors to four decimals.
An added cutoff check initially reused a variable name and stopped the run.
Renaming it restored identical output. No selection rule changed.

Retire this forecast. A decisive next comparison needs synchronized new
pairs with identified arrivals, independent prey observations and enough
occasions where B was still moving away. Compare a received buzz with
an ordinary passage by A at the same depth and stage of B's hunt.
