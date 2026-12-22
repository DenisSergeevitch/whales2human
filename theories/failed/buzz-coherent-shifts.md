# T01: coherent donor acoustic-history shifts did not rescue movement forecasting

**Verdict: failed (exploratory).** The latest completed, marked feeding-buzz minute did not improve next-minute vertical displacement toward a second tag's earlier depth when donor acoustic history and the tested cue were kept coherent. Actual timing ranked below 188 of 200 coherent time-displaced controls (count includes ties). This retires the predeclared 5% improvement for this model and cohort, not all acoustic effects. No discovery or translation-progress check changes.

Owner @hey-dmitri; OpenAI Codex designed, implemented and ran the test. [PR #1366](https://github.com/DenisSergeevitch/whales2human/pull/1366) · [Frozen plan](../../experiments/buzz-coherent-shifts-plan.md) ([commit f956d37](https://github.com/hey-dmitri/whales2human/commit/f956d37e9c07594caa80add67e04899e3599f8a0)) · [#1038](buzz-time-direction.md) · [#1296](buzz-issue-gates.md) · [#1337](https://github.com/DenisSergeevitch/whales2human/pull/1337).

## Why a different control?

A cue's label is used not only as the latest cue but in later rows' history. The #1337 budget bound changes only a held-out cue column with predictions fixed; it explicitly cannot settle coherent history changes or refits. Here the null shifts a **complete donor flag sequence**, rederives both donor history columns and the latest flag together, and refits each model on the other three pairs. This deliberately destroys its timing relation to both animals' movement while preserving the flag count and circular temporal structure of the donor's deep valid run. Recipient's own buzz history stays observed. It does not pretend to correct labels, model realistic annotation error, preserve donor movement/flag synchrony or establish exchangeability.

## Eligibility and source limits

Reuse [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) from Paul J. Wensveen et al. (2025) and the [S164F](../../SOURCES.md#s164f-double-deployments) deployment assignment from the 3S-2019-OPS field teams. Thank the teams for tag placement, acoustic annotations and pressure data. See their [paper](https://doi.org/10.1016/j.marpolbul.2025.117742). [Pinned supplement](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata), SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. Article CC BY 4.0; separate archive license not confirmed, link only. No raw tracks or working tables published; inert pinned parser, no supplied R script execution.

Use the same past-only issue gate and held-pair split as #1296: 1,767 issued, one missing outcome, 1,766 scored. For decoy eligibility, require all four A history/cue minutes in one native contiguous valid deep run of at least 20 minutes. Exclude 173 rows whose four marks do not belong to one deep valid run and 51 in short runs: 1,542 scored in 70 runs, 21–50 minutes each. Total flags across used full runs 1,169/2,675, actual eligible cue-positive 778/1,542. Both directions of each pair are evaluated together, not as separate independent encounters.

| Pair | Recipient | Before | Kept | Kept cue positive |
| --- | --- | ---: | ---: | ---: |
| 1 | 241a | 394 | 323 | 159 |
| 1 | 241b | 368 | 323 | 178 |
| 3 | 244a | 140 | 111 | 38 |
| 3 | 245a | 138 | 123 | 35 |
| 8 | 255b | 217 | 207 | 123 |
| 8 | 255c | 219 | 187 | 73 |
| 9 | 259a | 146 | 135 | 88 |
| 9 | 259b | 144 | 133 | 84 |
| Total | | 1766 | 1542 | 778 |

The parent assigns separate physical wearers, excludes double deployments and uses minute aggregation with GMT offsets; the latest donor minute ends at least 60 seconds before issue. Time-resolution, arrival paths, masking and precise onset are not resolved. A zero is a valid recorded absence of a *marked buzz start*, not proof of silence. B may already be moving before the cue; the model includes B's own previous displacement and joint movement and activity. The response is the next 60 s displacement signed toward A's last measured depth, not proof of approach in 3D or causation. All four deployment pairs and outcomes have already been analyzed; leave-pair-out estimates on these reused groups are exploratory, not replication.

## Results

RMSE (m), equal weight to recipients within each pair, then to the four pairs. Standardization, ridge penalty 1 and fitting done on three training pairs only, evaluated on the fourth.

| Cohort | Own history | Persistence | Joint history | Joint + actual latest flag | Relative gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Parent, 1766 | 36.562568 | 39.353338 | 37.112835 | 37.173030 | −0.1622% |
| Restricted, 1542 | 36.350198 | 39.046099 | 36.998080 | 37.072676 | −0.2016% |

All four groups pass the support gate; only two improve, and the gain is negative for every aggregation omitting one pair (range −0.2952% to −0.00026%). The three positive standardized coefficients do not rescue the predictive failure.

| Held pair | n | Flags | Joint | Plus cue | Relative gain | Cue coefficient |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 646 | 337 | 41.506868 | 41.505835 | +0.0025% | −0.140930 |
| 3 | 234 | 73 | 35.030790 | 35.344533 | −0.8956% | +2.350442 |
| 8 | 394 | 196 | 34.729727 | 34.721572 | +0.0235% | +1.236933 |
| 9 | 268 | 172 | 36.322192 | 36.331467 | −0.0255% | +1.339352 |

Each decoy uses one sampled nontrivial circular rotation per used native donor run. Both donor flag history columns (previous flag and mean of three) and latest flag use the same shifted vector; donor/recipient movement, exposure context, recipient acoustic history and outcome unchanged. Both joint and plus-cue models refitted per decoy and fold. The gain distribution (relative RMSE):

| Actual | Decoy min | Decoy median | Decoy 95th (higher) | Decoy max | At least actual |
| ---: | ---: | ---: | ---: | ---: | ---: |
| −0.201621% | −0.510759% | −0.040243% | +0.123237% | +0.381982% | 188/200 |

No decoy reaches 5%. Seam crossings 26,876/308,400 (8.71%) across all controls; cyclic structure preserved, not real uninterrupted ordering at that artificial boundary. Decoy eligible cue positives range 605–730 versus 778 actual because rolling within full runs can change selected-window prevalence. These are descriptive timing controls, not matched draws of the exact eligible cue count or a permutation p-value. Negative actual performance alone fails the prespecified 5% criterion and own-only comparison, independent of how the null is interpreted.

Counterexample: S160W recipient row 32882 (244a), donor cue row 33513 (flag 1), outcome row 32883. Signed displacement −87.673 m; joint forecast +16.248 m; plus cue +20.015 m, adding 797.335 m² squared error. The latest flag increases an already-wrong directional prediction. The script prints the five worst incremental misses and writes all local predictions.

## Reproduce

From repository root, Python 3.12.16 / NumPy 2.3.5 used. Download the pinned RData externally; set DATA to its path and OUT to a separate writable directory.

```sh
OPENBLAS_NUM_THREADS=1 python3 experiments/buzz_coherent_shifts.py "$DATA" \
  --details "$OUT/coherent-details.csv" --decoys "$OUT/coherent-decoys.csv"
python3 experiments/check_buzz_coherent_shifts.py "$OUT/coherent-details.csv" "$OUT/coherent-decoys.csv"
```

The main script asserts source/helper checksums, exact zero-shift feature reconstruction, preservation of each run's circular transition counts, agreement with parent predictor and an augmented least-squares ridge solution (actual and first decoy), and parent equal-pair weighting. The independent standard-library CSV checker recounts the headline gain, per-wearer row/flag totals and decoy rank from the exported predictions. Double checking computation on the same recordings is not independent biological evidence.

**Next decisive test:** use new simultaneous independently attached tags with direct arrival-time/coverage bounds and higher-resolution caller and recipient movement, a held-date forecast and matched shared dive state. No available independent dates in this release; neither stronger model tuning nor another relabeling of these four pairs can establish that a recipient heard a cue.
