# Counting competitors matters even at a fixed false alarm limit

29 December 2026 · @eugeneasib with OpenAI Codex · [Frozen second plan](https://github.com/eugeneasib/whales2human/blob/b50c2eb83a5231007399fdd90c947b1430035a42/experiments/joint-rescue/variable-plan.md) · [First trial](free.md) · [Full counts](variable.txt)

**Variable recovered weak detections when the shared rival was absent. It lost detections with two rivals. The planned repair failed.** Comparing detector performance at the same empirical upper limit still allows very different realized alarm counts. This distinction matters most with two rivals.

## One threshold per model, fixed before test scoring

The [simulation](freefield.py) keeps target, replacement and noise fixed across arms within each panel. Silent removes the loud competitor but retains a possible negative replacement. Double adds a second loud train. Free has one independently generated rival. Linked changes its clock. We trained Mix82 across the four conditions using the previous spatial, whole-window and trimmed features. Variable adds 90 features permitting more, fewer or no exclusions. Wide retains its previous fit and threshold. No rule takes the true number of rivals as input.

All entries below are counts per 4,000 weak targets, 4,000 strong targets or 8,000 negatives, respectively. Within each entry the order is Wide / Mix82 / Variable.

| Panel and arm | Weak | Strong | Alarms |
| --- | ---: | ---: | ---: |
| N Silent | 19 / 78 / 148 | 76 / 250 / 513 | 3 / 15 / 35 |
| V Silent | 1 / 12 / 27 | 17 / 34 / 75 | 3 / 11 / 22 |
| N Double | 35 / 2 / 10 | 117 / 46 / 61 | 42 / 4 / 6 |
| V Double | 20 / 2 / 2 | 38 / 8 / 10 | 37 / 1 / 1 |
| N Free | 206 / 174 / 172 | 1120 / 683 / 505 | 48 / 40 / 37 |
| V Free | 50 / 48 / 37 | 400 / 142 / 126 | 27 / 13 / 13 |
| N Linked | 169 / 138 / 139 | 732 / 539 / 448 | 44 / 46 / 40 |
| V Linked | 42 / 33 / 32 | 253 / 137 / 134 | 17 / 7 / 7 |

- The paired lower bounds for Variable minus Wide weak recall on Silent are +2.39 and +0.22 percentage points in N and V. Both are positive. Allowing Wide a retrospective threshold chosen to maximize weak hits under Variable's realized total alarm budget gives 79 and 16 versus 148 and 27. The Silent gain survives that check on this finite sample.
- On Double, Variable gave 25 and 18 fewer weak hits than Wide, with 36 fewer alarms on each panel. At most 5 and 2 weak hits were available to Wide at Variable's much lower realized alarm counts, versus 10 and 2. That comparison was a diagnostic. Both Double contrasts failed the planned improvement criterion. Strong recall also fell relative to Wide in Double, Free and Linked.
- Variable met all eight empirical alarm tests, including their weak-negative sublimits. Even the best primary weak rate was 172/4,000 (4.30%). The original 50% target is far away.

## Average stability is different from finding the same targets

**The second timing test passed.** Linked minus Free gave −0.825 percentage points in N, simultaneous interval [−1.891, +0.243], and −0.125 in V [−0.690, +0.442]. Both intervals for Variable are strictly inside the planned ±2 points. Even so, 143 of 4,000 weak N decisions changed across the two clocks, and 37 in V. Across the four primary arms, Variable found 279 distinct weak targets at least once in N but only **four** under every arm. In V it found 61 at least once and **one** under every arm. Wide found zero under every arm in both panels. Each panel reuses the same 4,000 targets. This test cannot establish independence from interference.

On the first 1,000 weak targets per panel, the 45° rival and shared-shape checks found 51/12 and 46/6 weak targets in N/V with Variable. All four cells stayed within both alarm caps. Returning to the [old timing cases](transfer.md) after scoring gave 76/61 weak hits in N and 20/21 in V for common/independent offsets, against Track's 319/164 and 182/107 out of 2,000. See the [descriptive replay](legacy_shift.txt). Timing gaps can shrink with near-total loss of sensitivity. Retain Track as a control.

## Can one threshold repair the failures?

This [diagnostic](thresholds.py) was added **after seeing the extreme-arm counts**. Fix the fitted Variable scores on these eight primary cells. Ask only for a strict raw weak-hit gain over Wide in all four extreme cells while keeping both empirical alarm caps everywhere. Even that weaker condition is impossible here.

For a strict call above a threshold, a cell's minimum affordable cutoff is the larger of its 81st highest background and 41st highest weak-background scores. To beat h Wide hits the cutoff must be strictly below the (h+1)th highest Variable weak score. The largest lower limit is **0.665342418689** (N Free), while the smallest upper limit is **0.616468154374** (V Double). Values shown are rounded. The intersection is empty. Enumerating all **94,402** candidate cutoffs given by the distinct weak and background scores plus negative infinity gives the same answer, including ties. Even at that best common affordable cutoff the Double counts are at most 25 and 8 against 35 and 20.

A separate cutoff chosen retrospectively within each Double cell could reach 145 and 79 hits, respectively. True panel and arm are unavailable to a real detector. This diagnostic suggests a test of calibration using observed noise or pulse characteristics, with fresh cases and a check for lost strong targets. It offers no evaluated replacement threshold. The impossibility applies to this fitted scalar score and these finite panels only.

## Replay and scope

[Exclusion check](variable_check.py) rebuilds the 39 fixed and 90 varying features in double precision using explicit peak neighborhoods, bounded slices, residual vectors and sorted lists. It reuses the previously tested wave and path routines. On 96 generated windows (N and V, all six arms, indices 0, 1, 1000 and 1001, both sides of each pair), every feature agreed to an absolute tolerance of 0.00004. Batch and single-window calls agreed exactly.

Run `python3 -IB variable_check.py` in this directory. Injected wave arrays test values immediately below, at and above 4.8 and 6.0 in both precisions. They also check both window edges, exclusion at distance six but not seven, peak neighborhoods of radius 20 and 32, tied peaks, removal beyond the twelve reported peaks, path grid endpoints and silence. This checks implementation behavior only.

With the [current environment](requirements.txt) run from this directory. The first command only needs standard Python. The full score replay generates artificial windows locally. No prior arrays or downloads are needed by the scripts.

```sh
python3 -IB variable_recount.py
python3 -IB variable_check.py
python3 -IB variable_test.py --jobs 4
python3 -IB legacy_shift.py --jobs 4
```

[Counts audit](variable_recount.py) · [Experiment](variable_test.py) · [Old panels](legacy_shift.py). The development run cached synthetic feature blocks locally. Refitting and rescoring those blocks with the post hoc diagnostic appended reproduced the initial results through the final timing line. The public command regenerates blocks directly. The old-panel checks are descriptive. No transfer to recordings has been shown. Results are conditional on the fitted rules. The two planned families each use eight one-sided exact limits at .05/8 and no assumption of independence between arms. No independent laboratory replication, animal claim or progress change.

### What an isotropic replacement can tell us

Let π be the fraction of background windows with a replacement and let f₀ and f₁ be the false alarm rates without and with one. The total rate is (1−π)f₀+πf₁. Thus a 1% total cap leaves at most 2.5% for f₁ when π = 0.4, and less if other backgrounds also trigger. In a finite panel use the observed counts for each subgroup.

This accounting alone cannot cap target sensitivity below 100%. In the ideal continuous [generator](freefield.py), imagine an oracle that observes the exact directions of all direct arrivals, excluding reflections. No source label is needed. A background has at most three distinct directions, including up to two stationary competitors and a stationary replacement. The four surviving target pulses have four different directions whenever the simulated motion slope is nonzero, which happens with probability one in the ideal law. Counting at least four distinct direct directions would give perfect separation with this extra information. The actual detector receives only the noisy waveform and commanded delays. The oracle does not establish how well those inputs can be separated.

A useful control would give an isotropic replacement the same angular motion law as the target around its own independent command. Keep its pulse times, loss, shape, gain and phase fixed. Change only its trajectory and the corresponding reflection. Check that the target window is unchanged and compare paired background alarm transitions at a frozen cutoff. This tests reliance on a stationary distractor while preserving its isotropic marginal bearing.
