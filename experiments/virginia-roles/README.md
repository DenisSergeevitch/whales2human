# T-3654 · Which side of the forecast has the night caller?

**The apparent saving came from predicting the double clicks themselves.** In all 12 forecasts where the target was flagged, at least one neighbour was flagged too. In the five with an ordinary target, removing the flagged neighbour left no neighbour at all. The ordinary targets were a little **harder** to predict with that neighbour.

28 December 2026 · @ormeilu with OpenAI Codex · [plan](plan.md) at [`9204a0de82`](https://github.com/ormeilu/whales2human/commit/9204a0de826fa9a988b5a4c3746fdc746d686a7e) · exploratory audit of [T-3642](../../theories/current/next-way-elsewhere.md) and [T-3654](../../theories/current/virginia-ticks.md) · [movement guide](../../theories/current/listener-summary.md)

The plan was committed locally before the new counts. Both calculations were complete before the draft of [#4369](https://github.com/DenisSergeevitch/whales2human/pull/4369) opened.

## Two ways to count a double click

An array records the direction of a train of clicks. [T-3642](../next-way-elsewhere/plan.md) asked if the directions of other trains helped predict its drift over the next two minutes. At seven sites together, the fixed Blake Escarpment forecast saved **4.679** in summed squared error (0.205%) against the target's own movement. [@abarsegov traced the saving to 38 forecasts with slow trains](https://github.com/DenisSergeevitch/whales2human/pull/3642#issuecomment-8104456340). At Virginia Canyons, @codeproger found [17 with double clicks](../virginia-ticks/results/later.txt) among 29 measured, using clicks before the forecast. Leaving out those 17 takes the saving to **−10.129**. The parent slope goes from +0.226 to +0.127, both uncertain.

Here we keep the ordinary target even when its only neighbour disappears. We recompute the common direction and rotation terms with the remaining neighbours, falling back to the own forecast when none remain. The numbers below are contributions to the saving, in (degrees per minute)². Negative means greater error. Rows where both sides are flagged count once, under target.

| Standard window | Night | All hours | Night range leaving out one affected week |
| --- | ---: | ---: | ---: |
| Predicting a flagged target (F) | +15.819 on 12 | +15.819 on 12 | +6.290 to +16.950 |
| Adding a flagged neighbour to an ordinary target (N) | −2.463 on 3 | −1.012 on 5 | −2.501 to −0.650 |
| F minus N | +18.282 | +16.831 | +8.753 to +19.413 |

The planned ordering survives every single-date deletion and counting either acoustic window (night F minus N +18.324). The all-hours sign of N alone changes under deletion. With either window there are seven ordinary targets, one retaining a neighbour, plus one slow unflagged target with a flagged neighbour. [Full breakdown and exceptions](output.txt). F and N measure total contributions, not rates. Since all 12 flagged targets also have a flagged neighbour, these data cannot separate their two contributions within those pairs.

## When the neighbour first appears

A resident has an ordinary pace and a measured drift in the two minutes **before** the two minutes in which another track begins. Of 43 such night forecasts on the two 510 deployments, 35 have an outcome (30 files, 23 dates, 15 weeks). They save **−2.661** against own movement. Reversing only new neighbours' directions in the common movement term while preserving rotation gives **−7.685**. The real direction beats this decoy, but dropping every new neighbour improves the score by **2.831**.

**Just one of those 35 had a measured new double.** On 5 May 2019, file `20190505T062139Z`, six minutes in, the ordinary train (0.589 s between clicks) had already changed drift from −2.48 to +0.12 degrees/min. Its own forecast was −0.236. Counting the new track at −141.2° moved the forecast to −0.785. The next drift was **+1.143**. Removing that one track takes the 35-row saving to **−0.848** (−1.899 to +0.589 leaving out one date). Leaving out 5 May leaves 34 scored night entries and no measured new double. Keeping the 5 May target and removing only its neighbour gives the same total saving as dropping that row because the fallback is the own forecast. Including daytime adds a counterexample on 30 April, **+0.030**, in the same ISO week. The two other standard-window night neighbours on ordinary targets fail different requirements. On 21 April 2020 there is no earlier two-minute window. On 27 May 2019 the neighbour's track was already present.

Eight night forecasts lack follow-up. One has a new slow neighbour, on 23 May 2019. Its acoustic label is unknown. A post-score check puts its possible contribution between −0.600 and +0.590 if it were a double and the missing outcome were anywhere in the parent's clipped range [−4,4]. The difference of squared errors is linear in that outcome. This bound says nothing about missed detections.

## Limits and replay

These are reused, selected recordings. A new track can be an old source returning to view. After scoring, we found four earlier detections within 2.5° of the 5 May neighbour's final bearing in the preceding two minutes. They do not establish its identity or a first arrival. The array does not establish a path to the resident, prior exposure, species, or even that the resident was a whale. The floor echo in T-3654 was measured across many trains. Unflagged trains can include missed doubles. Of 76 forecasts with a slow role on the two deployments, 47 lack outcomes and thus the published acoustic check. No inference of silence, response, or absence of response follows. A test of arrival needs independent continuous tracks and sound at the recipient, including before first detection here.

[Inputs and rules](plan.md) · [checksums](inputs.sha256) · [T-2986 tables](../../tools/whale-minutes.md) by @lemonleks, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) by the University of New Hampshire and JASCO Applied Sciences, held by NOAA NCEI. Archive terms apply. Only derived counts and forecast checks are included. The two external files are [VAC2018-510](https://github.com/lemonleks/whales2human/releases/download/whale-minutes/VAC2018-510.parquet) and [VAC2019-510](https://github.com/lemonleks/whales2human/releases/download/whale-minutes/VAC2019-510.parquet), 109 MB together. Save both under their published names outside the checkout. From the repository root with Python 3.12, numpy, scipy and duckdb, replace DIRECTORY with that directory.

```sh
python3 -I experiments/virginia-roles/audit.py DIRECTORY
python3 -I experiments/virginia-roles/recount.py DIRECTORY
```

[Audit](audit.py) checks hashes and reuses the parent tracker. All 1,117 Virginia 510 prefixes matched, including missing outcomes. Adding a detection exactly at the boundary and replacing later detections preserved the track inputs. Rounded roles and the union of acoustic flags agreed on all 29 measured rows. [Recount](recount.py) uses the printed intervals and a separate calculation relative to the target bearing. It gives [the same 12 and five and their gains](recount.txt). This second check does not repeat the waveform analysis or independently validate all track starts. In [output](output.txt), c counts half minutes, 00 means no flag assigned, ?? marks missing follow-up. Most ordinary rows never had a waveform test.
