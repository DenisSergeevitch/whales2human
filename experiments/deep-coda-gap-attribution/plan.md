# T-4219 · Does closing the depth gap require movement by the other wearer?

2026-12-29 · @SeiOkami with OpenAI Codex · Exploratory diagnostic on previously used encounters

[#4219](https://github.com/DenisSergeevitch/whales2human/pull/4219) had 57 deep, separated cues and zero with eight matched quiet controls. [#4241](https://github.com/DenisSergeevitch/whales2human/pull/4241) bounded quiet support without scoring subsequent movement. We retain the deep, separated coda context and ask whether an observed 10 m closure in the next 60 s actually needs the potential recipient's movement beyond its preceding 60 s. This is a measurement audit. It does not replace matched controls. [#2062](https://github.com/DenisSergeevitch/whales2human/pull/2062) decomposed a surface-floor and timing artifact, and [#2571](https://github.com/DenisSergeevitch/whales2human/pull/2571) checked five-second fast-coda forecast credit on other dates.

## Encounters, versions and exclusions

Both directions on each date form one encounter. No training or independent holdout. These same three dates were used by [#2501](https://github.com/DenisSergeevitch/whales2human/pull/2501), #4219 and #4241. Their eligibility and control-support results were known before this plan. No depth outcome in the selected windows was examined for this audit.

| Date | A | B | A clock minus B (s) | Camera check (s) | Wear A [start, end) (s) | Wear B [start, end) (s) |
| --- | --- | --- | ---: | ---: | --- | --- |
| 2014-04-16 | sw14_106a | sw14_106b | 12898 | ±2 | [9925, 30598) | [0, 32117) |
| 2014-04-24 | sw14_114a | sw14_114b | 4286 | ±2 | [3050, 27988) | [0, 23339) |
| 2015-04-10 | sw15_100a | sw15_100b | 2751 | ±5 | [0, 20510) | [0, 33917) |

Clocks are the camera-checked offsets in [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) as replayed in the [#4219 plan](../companion-depth-other-pairs/plan.md). The one-hour wall-clock error affects both 100 tags equally. Convert A to B by subtraction and B to A by addition. Compare nominal timing with the two camera-limit shifts applied to the offset per date. These three timings are sensitivity evaluations, not a bound between the edges. Wear comes from [deployments.csv](../behaviour-labels/deployments.csv), Git blob `ae798904cb481f66eba65af4ebf4f6c482e9cdde` at base `17a427defdd6b1d084c02b253203027dbef7eb91`.

[S19A](../../SOURCES.md#s19a-retagged-deployment) is from the Dominica Sperm Whale Project via Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Retagged CSV SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Map S19A `sw106a` etc. to the tags in the table by inserting the two-digit year after `sw`. The ISO dates in the table determine grouping. Terms unclear. Link and aggregates only.

[S06](../../SOURCES.md#s06-depth-and-posture) depth and sampling rate (`p`, `fs`) are from the Dominica Sperm Whale Project via Ellen Jacobs and colleagues, prh10 v2, CC BY 4.0. SHA-256 values from [the input ledger](../inputs.sha256):

| File | SHA-256 |
| --- | --- |
| `sw14_106aprh10.mat` | `22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c` |
| `sw14_106bprh10.mat` | `88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae` |
| `sw14_114aprh10.mat` | `f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51` |
| `sw14_114bprh10.mat` | `f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6` |
| `sw15_100aprh10.mat` | `7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792` |
| `sw15_100bprh10.mat` | `4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b` |

Apply the default pressure repair and record-length cuts of [tools/s06.py](../../tools/s06.py), Git blob `0a6fc0e2dd61b680d58764960fd4912506855804` at the base. This repairs known false depths and excludes floating tags. Apply the wear intervals above in addition. Orientation, IPI and role numbers are unused. No missing annotation means silence. Focal is a provisional credit that can reflect loudness. The [duplicate survey](../../tools/coda-pairs.md) shows that the 2 ms rule can miss double credits, even where it finds none. Two depths give vertical separation only. Acoustic arrival, direct path, hearing and evidence identifying the exact source are unavailable here, so the time origin is the listed end and motion is assigned to the two wearers, with the sender label conditional on Focal.

Exclude all CSV records listed by the [open #4592 screen](https://github.com/DenisSergeevitch/whales2human/pull/4592) at [its pinned flag list](https://github.com/sergey-nechaev/whales2human/blob/10adfd0e015aedc4486f2325b11192cbf93173a4/experiments/s19a-rows/rows.csv). Use 1-based row numbering with the original S19A header at 1. The excluded row numbers are 106, 110, 156, 161, 166, 169, 175, 176, 182, 269, 293, 396, 465, 550, 552, 555, 558, 644, 779, 781, 859, 860, 883, 892, 896, 1013, 1038, 1072, 1194, 1198, 1206, 1237, 1238, 1340, 1347, 1376, 1379, 1391, 1432, 1458, 1473, 1637, 1644, 1645, 1650, 1657, 1695, 1699, 1753, 1802, 1843, 1882, 1883, 2197, 2238, 2254, 2420, 2452, 2459, 2555, 2571, 2605, 2708, 2773, 2774, 2838, 2860, 3137, 3165, 3228, 3313, 3367, 3368, 3415, 3462 and 3641. Use no flagged row as a cue or retained corroboration. In a screen-only pass with flags disabled, check whether a flagged matching counterpart would otherwise qualify for the conflict veto. In that case also exclude the unflagged cue as ambiguous. Compare the strict eligibility tallies with flags disabled at nominal timing. Compute no movement outcome in that comparison.

## Which cues enter

The signal is an annotated wearer Focal coda on the companion's tag, distinguished from duplicate wearer credit on both tags. There is no acoustic subtype or quiet-control comparison. The unit is one valid Focal coda and one other wearer. Apply these gates in order for each direction and report the denominator at each gate:

1. On the appropriate six S19A tags, remove the flagged records before reading coda features. Parse numeric `Focal=1`. Require integer `nClicks` in [2, 41], finite `TsTo` and finite positive `ICI1` through `ICI{nClicks-1}`. Start is `TsTo`. Add finite positive `Duration` to start to get the end. Otherwise add the sum of those ICIs. Require finite end strictly after start.
2. Drop a coda if a valid Focal row of the other tag has the same click count and all corresponding intervals differ by at most 0.002 s, and its start is within 2.0 s of the mapped start. Following #4219, verify whether any surviving or flagged valid Focal cross-tag pair even matches the interval criterion with timing ignored. If masking would admit a doubly credited cue, abstain on that cue and report the ambiguity.
3. Require the mapped start and end on the other repaired record, from sample time 0 through `(len(p)−1)/fs` inclusive. Decision time `t` is the end on the caller clock and its mapped time on the other clock.
4. On each clock require the whole `[t−90, t+60]` interval within its repaired record and wear interval, with the wear end excluded. At time `u` read `p[round(u*fs)]` using ties-to-even. Require every sample from the rounded start to rounded end of that interval inclusive to be finite. Wear and finite coverage are deliberately stricter than the point wear and integer-second check in #4219.
5. Require both depths at decision to be at least 5.0 m and their absolute gap at least 10.0 m. Use no spacing or additional filtering. Consecutive cues can share windows, so all counts describe listed cues and never serve as independent trials.

## Motion comparison and decision

Let `C` and `R` be the candidate caller and the other wearer, using their own mapped decision times. Denote a depth by `d_X(h)` for time `t+h` seconds. The observed next endpoint is `O_X=d_X(60)`. The continuation endpoint is `P_X=max(0, 2*d_X(0)−d_X(−60))`. The floor is applied only to continuation endpoints, and a sensitivity uses unclipped continuations. Stored depth measurements remain as read. The detector checks neither a physiological motor change point nor a sound arrival.

Let `G=|d_C(0)−d_R(0)|` and `K(a,b)=G−|a−b|`. Compute closure in metres for the four configurations:

- `B=K(P_C,P_R)` (both continue), `C_only=K(O_C,P_R)`, `R_only=K(P_C,O_R)`, `O=K(O_C,O_R)`.
- Caller share `(C_only−B + O−R_only)/2` and other-wearer share `(R_only−B + O−C_only)/2`. The two shares sum to `O−B` even if depth order changes.
- Pre-cue closure `|d_C(−60)−d_R(−60)|−G`, and count opposite endpoint depth order, defined by `(d_C(0)−d_R(0))*(O_C−O_R)<0`.

A value reaches 10 m if it is `>=10.0`, with no tolerance. The primary denominator is the number of scored coda windows with `O>=10.0`. Count how many reach this mark using `B` and how many using `C_only`; report their union and intersection. Any union case is a counterexample to inferring required recipient deviation just from a 10 m observed closure. If `B<10.0` and `C_only<10.0`, calculate whether `R_only>=10.0`. When it does, the other wearer's endpoint alone is sufficient relative to the continuation pair. Otherwise both measured endpoints are needed for this threshold in the four comparisons. Compare where pre-cue closure also reaches 10 m. A cue can have a large recipient share even when its endpoint is unnecessary at this threshold.

Give total and per-date counts and means of all four closures, two shares and pre-cue closure for all eligible cues and for the observed-closure subset. Report the equal-weight mean of the nonempty date means for both subsets and repeat with each date omitted. Show whether cue membership and primary classes agree at all three camera timings, at nominal timing with unclipped continuation and on their common eligible set. Include counts of the intersection of the 10 m classes across nominal and both camera edges for a fixed cue identifier. No sampling interval or p-value: all three dates are spent, windows overlap and linear continuation is a descriptive baseline rather than an identified no-call trajectory. Differences can arise from other activity or shared circumstances. Proceed only on matching file digests, with at least one eligible nominal cue. If no observed closure reaches 10 m, give zero numerator and zero primary denominator and stop at no discrimination. A threshold witness diagnoses ambiguity in closure, never absence or presence of a response. No changes to cue gates or thresholds after scoring.

## Replay

Keep the original CSV and six MAT files private. Run with Python 3.11+ and NumPy/SciPy, from the repository root. No downloads or manual annotation steps:

```sh
python -I -B experiments/deep-coda-gap-attribution/score.py RETAG_CSV S06_DIR
python -I -B experiments/deep-coda-gap-attribution/check.py RETAG_CSV S06_DIR
```

Both verify digests and independently reconstruct cue counts, endpoint configurations and the closure classifications, using standard S06 repairs. Directly check additivity and a small synthetic crossing case. Report aggregate date and mask sensitivity only. If exposure and behavior are later tested, the independent observing unit must be a new acoustically verified encounter with measured arrival and matched trajectories before the cue.
