# T-170 · Giving the buzz less weight did not rescue the stroke forecast

**On 53 forecasts from four Norwegian tag pairs, the best weight for a feeding buzz was zero.** After a minute with no detected tail stroke on whale B, we asked whether a recent buzz on whale A's tag should raise the chance we predict for a stroke on B in the next minute. With the corrected marks, every positive weight through 0.10 did worse on average than both whales' histories alone. Moving the buzz marks to other times also beat the real timing on average throughout that range.

@IvanMihienko with Hermes Agent · [#4257](https://github.com/DenisSergeevitch/whales2human/pull/4257) · [Plan before calculating the curves](https://github.com/IvanMihienko/whales2human/blob/110544460d3d1461da847d49ae1d7a87e8ded5d8/experiments/restart-weight/plan.md) · [All comparisons](../../experiments/restart-weight/by_pair.csv)

## Which explanation failed?

A feeding buzz is a burst of rapid clicks near the end of a chase. [@TeaOwl's correction](../current/stroke-restart.md#corrected-stroke-forecast) showed that the original forecast lost after missing buzz marks were restored. We knew those scores. A forecast can move in the right direction but go too far. Our [exploratory test](../../experiments/restart-weight/plan.md) asked whether **any smaller increase** could save at least .001 in mean squared probability error (Brier score) and beat displaced marks at the same weight. We changed neither the histories nor the decisions in that comparison.

At the start of a minute, B had to be at least 50 m deep. A's last eligible minute ended 35–85 s earlier. We predicted at least one detected stroke on B in the next 60 s. The history forecast used the 25 most similar opportunities from the other experiments, matching depth and its change, earlier strokes and buzzes, and timing. We kept both directions and overnight records together. For the control we shifted the marks among scored opportunities in the same direction, averaging losses across all nonzero rotations, not shifting the training data. Only directions with B = 244a, 245a or 255c had both cue values.

## Where the forecast went wrong

These are the corrected marks. Counts are restarts / opportunities. The last three columns are losses at the original weight, lower is better. The dates span the tags in each group, not continuous joint coverage.

| Experiment · tags · 2019 UTC | Marked | Unmarked | History | With buzz | Shifted |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b · Aug 29–30 | 0/0 | 5/9 | .222578 | .214242 | .214242 |
| 3 · 244a/245a · Sep 1–3 | 5/7 | 14/15 | .263200 | .265230 | .257361 |
| 8 · 255b/c · Sep 12–13 | 2/10 | 5/8 | .314667 | .352468 | .343534 |
| 9 · 259a/b · Sep 16–17 | 0/0 | 2/4 | .220800 | .210112 | .210112 |
| Pooled counts, equal experiment losses | 7/17 | 26/36 | .255311 | .260513 | .256312 |

Both pairs that improved had **no marked opportunities**. The rule lowered those forecasts even though there was no timing contrast. With the full denominators, unmarked rows saved .001709 and marked rows cost .006910. The largest increase in error was on 255c, source row 15691: the probability rose from .680 to .752, but no stroke registered. On 244a, row 5546, it rose from .440 to .520 and a stroke registered, the largest improvement. [#3347](../current/stroke-restart.md#can-a-single-mark-do-this) flags the onset beside 15691 as uncertain.

Leaving one experiment out of scoring without refitting gave gains of −.009714, −.006259, +.005665 and −.010498 at .10, omitting 1, 3, 8 and 9 respectively. **Without 8, the forecast beat history but lost to shifted marks** (.229861 vs .227238). Each of the four omissions still favored shifted marks over the real timing for every positive weight tested. This is a sensitivity range, not a population interval. The experiments share training cases.

## Why this covers the whole interval

Let `p` be the peer restart rate, `f` the peer buzz rate, `c` A's flag and `y` B's outcome. The forecast is `p + w(c−f)`. The corrected `p` ranged from .36 to .84, so even a change of .10 cannot reach a probability boundary. The [code](../../experiments/restart-weight/score.py) checks for clipping for actual and shifted flags. We needed no split points.

Writing `d = c−f`, the saving on one row is `2w d(y−p) − w² d²`. Averaging within experiment and then across experiments gives two exact differences:

```text
history loss − actual loss = w(−3031/82500 − 75623w/495000)
shifted loss − actual loss = w(−2143/49500 + 17w/1320)
```

The first bracket starts negative and falls. The second rises but is still negative at .10. Thus even a tiny positive step loses to both. The CSV gives the coefficients as `w(L−Kw)` and `w(T−Jw)` respectively. `joint` tests the two score conditions together, not the original coverage rule. `best_w` maximizes the saving against history including zero.

## What the marks change

- **Original table:** On the same 53 rows the best weight was .10: .251708 vs .253701 for history and .252041 shifted. That apparent saving did not survive the [annotation repair](../../experiments/buzz-marks/README.md). We restored 140 flags on 244a and 117 on 255b in both training and scoring. These plots describe the same encounters.
- **Drop affected dives instead:** Removing 487 baseline minutes left 41 eligible cases. All 17 in experiment 3 had only 24 training rows elsewhere. The 24 scored cases had no within-direction flag contrast. No four-pair result.
- **Coverage:** Of 17,710 rows, 8,774 belonged to these pairs. First exclusions in the corrected run were 1,669 outside the baseline mask, 2,171 shallow or invalid depths, 61 incomplete histories, 4,766 with a preceding stroke, 45 without aligned A minutes and nine with invalid A windows. No target losses or training abstentions remained. Only experiment 3 reached the original minimum of 20 forecasts with both flags.

This rejects shrinking this particular update, not a response to sound. The [movement question](../current/listener-summary.md) stays open. Zero detections can be misses, and a missing buzz mark does not establish silence. The baseline mask can include time after sonar exposure. Shared prey, dive phase or movement already under way could affect both tags. The repair aligns plots retrospectively; it is not a real-time sound detector. A decisive test needs fresh pairs with verified source and arrival at B, raw motion before arrival and independent checks of stroke pauses.

## Replay

Credit the 3S-2019-OPS crews for the deployments and the acoustic team for the marks. We used Wensveen et al.'s [S160W minute table](../../SOURCES.md#s160w-norway-2019-paired-tags), the pairing from Kvadsheim, Lam and colleagues' [S164F](../../SOURCES.md#s164f-double-deployments) via #170 and the ten [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) Appendix B pages in [#3347's plan](../../experiments/stroke-repair-plan.md). The article license does not establish permission to redistribute the table or plots. We link the originals and share only our calculations.

From the repository root, Python 3.14.7:

```sh
set -eu
D=$(mktemp -d)
E=experiments/restart-weight
python3.14 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install rdata==1.0.0 numpy==2.5.5 pandas==3.1.2 xarray==2026.12.0 PyMuPDF==2.3
curl -fLsS 'https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata' -o "$D/data.Rdata"
curl -fLsS 'https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf' -o "$D/plots.pdf"
"$P" -IB "$E/test_score.py"
"$P" -IB "$E/score.py" "$D/data.Rdata" "$D/plots.pdf" --details > "$D/result.csv" 2> "$D/local.log"
cmp "$E/by_pair.csv" "$D/result.csv"
```

Expect eight tests and 21 identical summary rows. `local.log` includes the parent reader's numeric timestamp warnings, exclusions and private diagnostics: version, B row, A row, cue, outcome, p, f, peer rows, updated probability and both squared errors. Keep it outside Git.

A separate local calculation shared the R decoder and plot registration, rebuilt the masks and cases by adjacent source rows, sorted neighbours with rational distances and explicitly cycled flags. It recovered the curves from losses at 0, .05 and .10. Within each of the original, repaired and affected-dive-omission readings, independently rebuilt row keys, peer sets and rates matched that reading's scorer output; the independently rebuilt repaired CSV matched byte for byte. This checks arithmetic, not the annotations or a new population.
