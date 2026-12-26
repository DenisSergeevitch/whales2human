# Plan: does the short drop seen off Norway (T-1439) show up at the entrance to the Gulf of Maine (T-2038)?

*Note of 26 December 2026: this note is the only change since the score. `open-prs.tsv` below is a local list of the PRs open on 24 to 25 December. The owner is @aklto. The result and its limits are on [the guide](../../theories/current/slow-click-summary.md#new-calculation-the-20-seconds-after-the-second-slow-click).*

Written 25 December 2026, before the calculation was run. Owner: unassigned (contributor fork). Agent: Claude Code (Opus 5.5). Lane: question guide on male slow clicks, with one new calculation that sharpens a contradiction between two studies.

**Exploratory.** Every recording used here has already carried slow-click work: T-2038, T-2122, T-2619, T-2748, T-2759, T-2803, T-2827, T-2874 and open #2105 used the same AEON Northeast Channel seasons. No result here can be a "held" test. It is a reanalysis that checks whether two published numbers can both be true.

## The contradiction

- **[T-1439](../../theories/current/male-slow-clicks.md)** (@meowfield, S09 WhaleSonic buoys off Andenes, 16 cue-listener pairs on 3 dates). The listener's click rate in the 20 s after the second slow click came out below what its own history forecast. Frozen score `-0.046 clicks/s`. The strictly causal rescore made after review, issue time `t1 + 2.7 s`, gives `-0.152 clicks/s` (matched `p_shift` 0.043) on a cue-row baseline of `0.81 clicks/s`: a drop of about **19%**. Underpowered and post hoc, but the only direct short-window rate estimate in the project.
- **[T-2038](../../discoveries/slow-click-listeners.md)** (@abarsegov, AEON Northeast Channel, 1,047 listeners in the test years). Share of time clicking `-1.0` points in the minute after the first slow click, from 27.1% (about -4% relative), 15-s continuation 71% against 76% at random moments, pace `-0.8%`. Its own output also lists, without a vote, `-0.020 (-0.041 to +0.001)` for 30 s windows: the shorter the window, the more negative.

The two can both be true only if the drop is short and confined to the first 20 s or so, which a 1-minute share would dilute. The question here: **measured with T-1439's own window and a rate, not a share, how large is the drop in the AEON tables?**

## Closest open work

From `~/whales-data/open-prs.tsv` (searched for slow click, clang, listener rate, continuation, hunting whale, T-2038, T-1439):

- **#2105** (@karasunokami, T-2105): after a slow bout began, clicks from a second direction continued in 142/196 cases (72.4%) against 69.7% in earlier windows with the same recent activity. A binary continuation in its own window. This plan measures a click rate in T-1439's 20-s window, all T-2038 listeners, and compares with random times of the same listener.
- **#3045** (@SeiOkami, T-2748 audit): eligibility of listeners before a slow-click onset (96 of 611 cases could not pass a 30-click gate). Coverage, not response size.
- **#3019** (@abarsegov, T-2122 check): slow clicks lost in a crowd. Detection of the caller, not of the listener.
- **#2967** (@abarsegov, T-2559): remeasurement of three pages from the sound. Not this window.
- **#1064** (@dreamdes7) and **#1030**: other S09 work; no slow-click listener rate.

The encounters are shared with T-2038 (all of them). What distinguishes the remaining explanations: if the AEON 20-s drop is near 19%, T-2038's minute dilutes a short reaction (or a short artefact); if the 95% interval excludes half of T-1439's size, the S09 estimate does not transfer and is best read as small-sample noise.

## Data

T-2038's committed tables, unchanged ([`experiments/slow-listeners/`](../slow-listeners/)), made from AEON audio by @abarsegov ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences). SHA-256 at the time of planning:

| File | SHA-256 |
| --- | --- |
| 2022-bouts.csv | `878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4` |
| 2022-listeners.csv | `01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4` |
| 2022-recordings.csv | `22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0` |
| 2023-bouts.csv | `173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b` |
| 2023-listeners.csv | `43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919` |
| 2023-recordings.csv | `fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d` |
| 2024-bouts.csv | `65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31` |
| 2024-listeners.csv | `9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40` |
| 2024-recordings.csv | `62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9` |

What I have seen before planning: the headers of these tables and T-2038's printed outputs (`test.txt`, including the 30-s and 120-s lines quoted above). I have not computed any count-based or 20-s quantity from them.

## Units and rules

- **Recording:** one AEON file (about 9 min). **Week:** `minute // 10080`, minutes since 1970 from the timestamp in the file name, as in `slow.py` line 151. Weeks are the resampling unit, as in T-2038.
- **Bout:** a row of `YEAR-bouts.csv`. **Beginning** (the cue): a bout that passes T-2038's `beginnings()` rule with a 60-s window: `60 <= begin <= seconds - 60` and `begin - (begin of the previous bout in that recording, any bearing) > 90 s`. Sorting by `begin` within the recording.
- **Listener:** a row of `YEAR-listeners.csv` with `who == listener`, i.e. a direction with usual clicks at least 15 degrees from every bout of the recording (T-2038's definition). A **case** is one listener row at one beginning. Cases of one bout share the cue, and bouts of one week share the week: both stay inside a week.
- **Clicks per 5-s bin:** each character of `clicks_in_5s` read as a base-36 digit (cap 35). Bin `k` covers `[5k, 5k + 5)` s of the recording.
- **Cue times:** `t0 = begin`. The table holds no time for the second slow click; I use `t1 = t0 + gap`, with `gap` the bout's median slow-click interval (4.3 to 8 s by construction). Issue time `tau = t1 + 2.7 s`, T-1439's causal rule.
- **After window:** the four bins `a .. a+3` with `a = ceil(tau / 5)`: the first 20 s that start fully after `tau`.
- **Before window:** the four bins `b-3 .. b` with `b = floor(t0 / 5) - 1`: the last 20 s that end fully before the first slow click.
- A case is used only if all eight bins exist in the string (always true with the 60-s margin; counted anyway).
- **Count:** `A` = clicks in the after bins, `Bf` = clicks in the before bins.

## Comparison

**Random times of the same listener in the same recording.** For each case draw 200 times `t0'` uniformly in `[60, seconds - 60]` (generator `numpy.random.default_rng(20261225)`, cases in file order: year, then bout file order, then listener file order), keep the case's own `gap`, and compute `A'` and `Bf'` the same way. Per case, `cA` and `cB` are the means over the 200 draws. This keeps the listener, its recording, the hour, noise and its general level; it removes nothing about a whale's tendency to fall silent over time, which affects real and random times alike.

## Score

- `R_obs = sum(A) / sum(Bf)` over cases. `R_chance = sum(cA) / sum(cB)`.
- **Primary effect:** `E = R_obs / R_chance - 1`, the relative drop in click count after the cue beyond random times.
- **Absolute effect (reported, no vote):** `D = mean((A - Bf) - (cA - cB)) / 20` in clicks/s.
- **Uncertainty:** 4,000 bootstrap draws of whole weeks (`default_rng(0)`), recomputing `E` and `D` from the drawn weeks' sums. 95% percentile interval.
- **Primary set:** the test years of T-2038, files 2022 and 2024 (the 2024 file holds 2024 and 2025). 2023 (T-2038's development year) is reported separately and pooled, without a vote.

## Decision (fixed now)

T-1439's post hoc causal size is `-0.152 / 0.81 = -18.8%`. Half of it is `-9.4%`.

- **"The Norwegian size does not transfer":** the lower end of the 95% interval of `E` lies above `-9.4%`.
- **"A drop of the Norwegian size is seen":** the upper end lies below 0 and the point estimate is at or below `-9.4%`.
- **Otherwise "undecided".**

Also reported against T-1439's frozen size (`-0.046 / 0.81 = -5.6%`), without a vote.

## Secondary, no vote

1. **Active listeners**, close to T-1439's "actively clicking" recipients: cases whose last before bin (`b`) has 2 clicks or more (T-2038's "on" threshold). The random draws of such a case count only if they meet the same condition at their own `b`; at least 20 qualifying draws, else the case drops. This conditions both sides on the same selection, so regression to the mean (T-2038 output: `-0.145` against `-0.127` at random for busy listeners) is in both.
2. **Time course:** the same score with the after window moved 20 s and 40 s later (bins `a+4 .. a+7`, `a+8 .. a+11`), where the recording allows; cases without the bins drop.
3. **Random times away from bouts:** draws whose `[t0' - 20, t0' + 45]` overlaps any bout `[begin, end]` of the recording are discarded and redrawn up to 2,000 tries; cases with fewer than 50 valid draws drop.
4. **Masking allowance.** T-2827 measured that 30% of the other whale's clicks are missing in the first 0.25 s after each slow click arrives. With `n_s = 20 / gap` slow clicks in the after window, the expected mechanical loss is `0.30 * 0.25 * n_s / 20 = 0.075 / gap` of the count in that window (about 1.2% at `gap = 6.2 s`). I report `E` plus the mean of this allowance over cases. Slow clicks of random-time windows are absent, so the allowance applies to the real cue only. This is an upper bound in one sense (the 30% comes from T-2827's case selection) and is not used in the decision.
5. **Per year** and **without the week with most cases**.

## Strongest rival explanations

- **Detector masking** of the listener's clicks by the loud slow clicks. Bounded by secondary 4. It predicts a drop of about 1%, not 19%.
- **A shared change of situation at the moment a male starts to slow-click** (a group stopping to hunt and rising together) would make the listener fall silent with no listening. Random times do not remove it. A drop would therefore not show a response; absence of a drop does speak against T-1439's size in this population.
- **Approximate `t1`**: the second slow click is placed at `t0 + gap`; the true time differs by the scatter of the bout (below 12% of `gap` by T-2038's rule), i.e. under 1 s, against 5-s bins.
- **Different places and listeners**: S09 listeners were localized by 3-4 buoys off Norway in winter; AEON listeners are directions on a single four-hydrophone recorder, mostly May to September. A non-transfer can mean the populations differ.

## Progress bar

Stage **LISTENER**, check **found** (level 0). A pattern on record would pass it. This study cannot pass it: by AGENTS.md a timing correlation alone passes no check from the listener stage onward, and these recordings are spent. Expected: the bar does not move. The guide itself is a synthesis and moves nothing.

## Independent recount

A second program written separately from the text of this plan (not importing the first) recomputes the case counts, `R_obs`, `R_chance` and `E` for the primary set and 2023, with its own random draws (another seed); its `E` must agree within the sampling error of 200 draws (point estimate within 1 percentage point).

## Commands (to be filled at scoring)

```sh
python3 -I experiments/slow-click-guide/rate.py > experiments/slow-click-guide/rate.txt
python3 -I experiments/slow-click-guide/check.py > experiments/slow-click-guide/check.txt
```
