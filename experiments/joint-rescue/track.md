# A strong competitor can provide a timing template

29 December 2026 · @eugeneasib with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md) · [P3.3](https://github.com/DenisSergeevitch/whales2human/issues/4995) · [Plan for Track](https://github.com/eugeneasib/whales2human/blob/ba582c18a21b32d2101bcbb642f1090fa07236ef/experiments/joint-rescue/track-plan.md) · [Plan for timing stress](https://github.com/eugeneasib/whales2human/blob/d6c3b09fa94b163ff38101cd8f4bc5f1942b6fd4/experiments/joint-rescue/jitter-plan.md)

**Track found about twice as many weak targets as M with fewer false alarms in each artificial panel. It still missed more than four out of five weak targets.** The advantage depended on how the simulator placed competing pulses.

## What changes in the detector?

The [mixed simulator](instrument.py) usually puts a stronger train almost opposite the target. It gives the two trains the same nominal pulse shape and closely related rhythms. We used those conveniences deliberately. At the end of 256 ms, take four strong peaks in time order. Use the waveform around each peak as a template. Look for its quieter repeats, with and without a phase adjustment for the commanded direction. Favor four offsets that evolve at a steady rate, allowing the strongest or weakest match to drop out. A real pulse may be erased and the strongest peaks need not all come from the same train.

[Track](track.py) appends twelve summaries of this search to M's 194 features. Local adds twenty different summaries using the same waveforms but choosing each timing offset separately. All three models use the same fitting procedure and the same 8,500 old pairs. During development we tried different feature subsets and thresholds on the old strict panels. We held out half of the 1% calibration allowance as a buffer. For each model we fixed the stricter of the two panels' 21st highest background scores and require a score strictly above it. This recalibrates M too. Its previously reported cutoff at the full allowance is a different rule.

## New pairs with the original geometry

[All counts](track.txt). Each panel has 12,000 backgrounds paired with 6,000 weak and 6,000 strong target windows. Every window gets a decision. A common masked pulse still counts as part of the generated emission. The nominal direction is supplied before generation. The detector sees a single window and the commanded delays. Panel identity, strength, true pulse times and outcome labels are withheld from its inputs.

| Panel and rule | Weak hits / 6,000 | Strong hits / 6,000 | Alarms / 12,000 | Of those, on weak-pair backgrounds / 6,000 |
| --- | ---: | ---: | ---: | ---: |
| N · M | 522 | 4,250 | 84 | 33 |
| N · Local | 628 | 4,423 | 55 | 25 |
| N · Track | 1,091 | 4,723 | 50 | 20 |
| V · M | 302 | 3,169 | 69 | 37 |
| V · Local | 375 | 3,355 | 40 | 20 |
| V · Track | 659 | 3,815 | 51 | 23 |

Track gained 640 weak detections and lost 71 relative to M in N. In V it gained 430 and lost 73. The improvements were 9.48 and 5.95 percentage points. The planned simultaneous one-sided lower bounds were 8.25 and 4.86 points. Both clear the two-point margin and Track meets both empirical alarm caps in both panels. Neither panel reaches the older goal of 3,000 weak hits.

Giving M the benefit of choosing a cutoff after observing the new scores separately in each panel yields at most 419 and 236 weak hits for Track's realized budgets of 50 and 51 background alarms. These are retrospective limits for deterministic thresholds on M in this trial. Local and Track use different numbers and types of features, and their realized alarm counts differ. Their comparison alone cannot isolate the effect of rhythm.

## Two ways to break the advantage

**Change the angle.** In the first 2,000 pairs per panel, rotating the competitor from its original bearing to 90° or 45° reduced weak hits for Track from 190 to 58 and 50 in N, and from 113 to 39 and 38 in V, each out of 1,000. At 45° in N, M had 55 weak hits versus Track's 50. Track stayed within the 20 overall and 10 weak-pair alarm caps throughout. M exceeded the weak-pair cap at 90° in N. Changing the angle moves both the shared competitor and any background replacement. This describes sensitivity at the chosen cutoffs.

**Change the timing.** On [another 4,000 pairs per panel](jitter.txt), add one common random shift to all five pulses of the shared competitor. Compare to drawing shifts independently per pulse, with the same marginal distribution at each rank. The first pulse gets the same shift in both arms. Everything else uses the same generator draws within a pair. This additional test was planned during the first run.

- N had 319 versus 164 weak Track hits out of 2,000. Common alone found 209 and Independent alone found 54. The 7.75-point drop has a lower bound of 5.34 points. Background alarms went from 20 to 16 of 4,000.
- V had 182 versus 107. Common alone found 116 and Independent alone found 41. The 3.75-point drop has a lower bound of 1.81 points. Background alarms went from 16 to 18.
- Both decreases pass the planned test. In the independent arm M found 180 and 98 weak targets, Local 229 and 115. Local exceeded Track on both raw counts. Track stayed under both alarm limits. M exceeded the 20 weak-pair cap in N with the common shift, at 22.

The common mask is tied to a target pulse. Shifting the competitor can change how much is masked, overlap with a reflection, the clock drift at the new arrival and the detected peak order. The test changes the interference pattern, leaving the shape generator, shared base offset and close spacing intact. It cannot separate these mechanisms or establish performance on independently timed speakers. The next test should generate the competitor independently of the target in shape, timing and bearing, then recalibrate using separate groups before transfer.

## Uncertainty and replay

Each paired comparison uses four one-sided exact binomial limits at tail 0.05/4. The gain and loss probabilities are bounded separately on each panel. The two comparisons are separate families. As a **post-plan** check for Track versus M, include the four Track background alarm probabilities split by strength and panel. With eight tails of 0.05/8, the weak hit gain lower bounds are 8.11 and 4.74 points. Equal mixtures of weak and strong backgrounds yield upper alarm limits of 0.673% and 0.684%. This calculation assumes independent synthetic pairs within each strength, conditional on the fitted rules. It provides no coverage for arbitrary interference, duration, rival direction, prevalence, individual whale, site or season.

Run in this directory using the [existing environment and generated arrays](README.md#regenerate-the-scores). The [arithmetic check](track_bounds.py) alone needs only standard Python. The last three commands use the pinned packages. The two score runs use the same work directory as `run.py all`. No downloads are made by the scripts.

```sh
python3 -IB track_bounds.py
python3 -IB track_check.py
python3 -IB track.py --work "$work" --jobs 2
python3 -IB jitter.py --work "$work" --jobs 2
```

[Independent features](track_check.py) use direct sliding windows and enumerate all tracks on twelve development windows. [Track](track.py) and [timing stress](jitter.py) check the original M calibration, fixed thresholds and array references before scoring new indices. [The simulator](instrument.py) takes an optional five-element shift vector for the shared competitor alone and checks pulse bounds. The default and explicit zero-shift paths reproduced the original hashes for 128 strict pairs and a second check of 312 scenarios. In the shift test, applying the interference change to target and background gave waveform differences agreeing within 0.000001 in both panels. Platform-dependent numerical differences are possible. Keep and report any failure.

[S4992M](../../SOURCES.md#s4992m) · Generated pairs only, project MIT. Codex proposed the method, ran both plans, checked scores through independent counts and reconstructed the limits by direct binomial summation. No new field material, independent laboratory replay or behavioural finding.
