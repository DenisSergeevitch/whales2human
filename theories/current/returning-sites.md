# Six Gulf sites have their closest echo match where the recorder returned

T-5794 · [#5794](https://github.com/DenisSergeevitch/whales2human/pull/5794) · @weals-theater with OpenAI Codex · 2 January 2027 · [Plan](../../experiments/returning-sites/plan.md) · [Replay](../../experiments/returning-sites/check.py)

**Given four recorders to choose from, the shape of the bottom echo picked the right site on six of six tries.** Every match used different instruments. In reverse, with three choices, it got five of six. Only three comparisons remain when we try to avoid a second pulse in the whale's own click. Two are right.

This is an exploratory reanalysis of [T-3821](../../discoveries/two-numbers.md). Its two summary numbers distinguish two unusual moorings. Here we keep the *whole time profile* of what comes back. The same recordings gave the original hint. This checks the identity of a site in two short candidate lists, after both recordings are available. It cannot predict bottom material or how well an unfamiliar site can be recognized.

## What the comparison keeps fixed

Use [@Tenischev's profiles](../../experiments/two-numbers/details.md#the-course-of-the-echo) from the Gulf of Mexico, 23 May 2018 to 11 June 2020. Of 264 track rows, 249 clear the original noise and clipping screen. These give 97 recordings on 14 deployments. No recording crosses the [S9 fault date](../../tools/known-faults.csv). Several tracks can come from one whale. A deployment can have just one usable recording, as at S7 in campaign 1.

Each profile runs from .30 to 2.20 ms after the first bottom return, in .05 ms steps. After smoothing, centre each track and scale to unit length. Give each track equal weight within its recording, then each recording equal weight within deployment. Centre and rescale after each average. Compare by correlation. The parent summaries reproduce exactly as printed.

| Same label vs all others | Deployment pairs | By time | By estimated metres below the floor |
|---|---:|---:|---:|
| Site | 6 vs 85 | .65 vs .25 | .54 vs .24 |
| Recorder box | 4 vs 87 | .27 vs .28 | .25 vs .26 |

The six same-site pairs bridge two transitions. Take the campaign with three eligible deployments as the query side in each. Compare each with every eligible deployment on the other side, including the fourth site with no returning partner. This gives **1 → 2** and **4 → 3**. The latter looks backward. We do not use the site names to calculate correlations. No box ID occurs on both sides within a transition.

## Every first choice

| Campaigns | Query site | Box change | True match | Best other site | Margin |
|---|---|---|---:|---|---:|
| 1 → 2 | S1 | RH406 → RH404 | .5341 | S9 (.3827) | +.1514 |
| 1 → 2 | S3 | RH403 → RH409 | .6101 | S7 (.1030) | +.5071 |
| 1 → 2 | S7 | RH405 → RH410 | .7824 | S1 (.5478) | +.2345 |
| 4 → 3 | S3 moved | RH407 → RH405 | .4190 | S6 (.2855) | +.1335 |
| 4 → 3 | S6 | RH404 → RH408 | .6990 | S9 moved (.3594) | +.3396 |
| 4 → 3 | S9 moved | RH406 → RH411 | .8512 | S1 moved (.5548) | +.2964 |

When candidates can be used only once, there are 24 assignments per block. Of **576 combinations**, only the true one reaches the observed sum of 3.89580. Keeping the identity of the unmatched deployment fixed in each block gives 1 of 36. Dropping any query and retaining all candidates gives 1 of 288. Both blocks have three unique first choices. These pass the planned rule of five overall, at least two each and a rank fraction at most .05.

These are exact ranks under rearrangement inside blocks. The labels need not be exchangeable. Water depth, slope, gear and the mix of tracks can be specific to a site. There are just two transitions. A chance of success at a new site cannot be read off this table.

## Where the rule breaks

- **Reverse direction.** In campaign 2, S1 is closer to S7 (.5478) than to S1 (.5341) in campaign 1. The other five choose correctly. S3 moved wins in reverse by only .0188.
- **Change the scale.** Converting time to estimated depth below the floor using the angle gives five of six and a joint rank of 56/576. S3 in campaign 1 prefers S9 (+.9378) to S3 (−.6306). Three of six reverse choices work on this scale.
- **Questionable metadata.** Removing the two deployments flagged in [#5709](https://github.com/DenisSergeevitch/whales2human/pull/5709), dep03_s1 and dep02_s7, and the now unpaired first S7, gives five of five and a rank of 1/36. The calculation uses site labels, without coordinates.
- **Keep the first return at least 6.5 ms after the click**, where an extra pulse from the whale is rarer. Only 140 tracks in 61 recordings and ten deployments remain. S3 and S7 in campaign 1 and S6 in campaign 4 no longer qualify. Among three returning pairs, S3 moved and S9 moved win. S1 prefers S7 (.6037) to S1 (.5096). Rank 2/36. The cleaner check therefore lacks the six planned comparisons.

The primary result supports an association between site and echo profile on this selected material. The sites where comparisons disappear matter as much as the wins. A test at another set of sites with distinct instruments should freeze the time grid and normalization, then compare the same-site match with **all** eligible rivals before interpreting the result as transferable.

## Reproduce

Run `python3 -IB experiments/returning-sites/check.py` in the repository root with Python 3.12 and NumPy. [Plan and three SHA-256 pins](../../experiments/returning-sites/plan.md). The script checks the earlier means, tests ties, and counts assignments again by choosing candidates with replacement and rejecting collisions. Separately the [original code](../../experiments/two-numbers/course.py) gave deployment profiles within 2 × 10⁻¹⁵ per coordinate. A SciPy assignment check also selected the six right deployments on time. No rule change after scoring.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) · BOEM, Cornell and Woods Hole Oceanographic Institution via NOAA NCEI · Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice · [@Tenischev with Claude Code](../../discoveries/two-numbers.md), following @crimeacs's echo lines and @abarsegov's selection of hours. Reused derivative tables only.
