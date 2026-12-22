# T-80 · Fast opening as a recipient next-start forecast

**Status: retrospective, exploratory and inconclusive; [PR #80](https://github.com/DenisSergeevitch/whales2human/pull/80).** The specific claim that a fast opening provides a reliable forecast beyond the recipient's own history is **not supported**. This is not proof that no acoustic association exists, and it is not a discovery about dive intentions or body movement.

## Question and frozen plan

Does a role-1 whale's first-to-fifth-click span below 0.5 s predict an earlier start by a different role, after accounting for that recipient's recent calling pace and activity? The fifth click is the cue time, not a real-time forecast time: the first observed different-role return within 10 s selects the recipient role, and latest-cue deduplication also uses that return. Missing later annotation is an abstention, not silence. The primary outcome is log latency, with a secondary count of starts within 2 s.

The [plan](../../experiments/recipient-latency-plan.md) was committed before outcome scoring at `10572547bf9a8b6ee7d3d2270db6ada938177a94`; its miss definition was clarified before scoring at `254c920275227cb2033f6623068492156554f3ff`. The original replay is `66d8fc35d1e27239f75a820aa61b2990b87e6cb8`; the post-freeze review update is on this PR branch. All seven development dates were already examined in the launch literature, so this is exploratory reanalysis, not biological replication.

## Sample and exclusions

The pinned [S01 dialogue release](../../SOURCES.md#s01-dominica-dialogues) was checked by SHA-256. One deterministic tag view per date was retained (`sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`), preventing simultaneous views from being counted as independent encounters. Other same-date views are excluded, so this is not a complete encounter sample.

| Step | Count |
| --- | ---: |
| Role-1 five-click cues | 791 |
| Invalid gaps / invalid history | 0 / 0 |
| Different role already active | 395 |
| No different-role return within 10 s | 203 |
| Insufficient recipient history | 46 |
| Candidate cue/recipient pairs | 147 |
| Duplicate recipient starts removed (latest cue retained) | 20 |
| **Scored unique recipient starts** | **127** |

The original scored sample has **24 fast** and **103 slow** cues. A start within 2 s occurred in **14/24 fast** versus **49/103 slow** cases (63/127 overall). Descriptive median latency was **0.792 s fast** versus **2.152 s slow**. These raw differences are not adjusted estimates. The filtered disputed-wearer sensitivity below preserves this original result and reports its own denominator.

## Forecast and comparison

The following results are the preserved original replay. They are a retrospective comparison conditional on the observed return and role, not a real-time forecast at click five.

The baseline uses intercept + log(recipient history) + activity. The acoustic model adds only the fast indicator. Both are fitted on training dates and evaluated with leave-one-date-out prediction. The frozen useful-gain threshold was 0.01 log², with a negative fast coefficient.

| Held-out date | Pairs | Gain (baseline MSE − acoustic MSE) | Fast coefficient |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 4 | +0.503685 | −0.612963 |
| 2014-04-24 | 3 | −0.449059 | −0.721966 |
| 2014-04-29 | 1 | −0.152052 | −0.677504 |
| 2015-03-02 | 61 | −0.098228 | −1.167675 |
| 2015-03-19 | 11 | +0.123733 | −0.622961 |
| 2015-03-26 | 33 | +0.185934 | −0.449234 |
| 2015-03-31 | 14 | +0.209420 | −0.543185 |

The equal-date mean gain is **+0.046205 log²**, and the pooled fast coefficient is **−0.669878**. Thus the average point estimate favors the acoustic model, but it does not survive the guards strongly enough to support a claim:

- Only **44/128** whole-date sign arrangements are as favorable as the observed arrangement; three dates have no fast case in the held-out sample, and the fast group is small.
- Deleting the largest date (2015-03-02, 61 pairs) leaves a **+0.075837** gain, so the average is not solely due to that date.
- In 2,000 within-recording/recipient-role rotations of the fast labels, the pooled coefficient's two-sided **p = 0.4388**; the observed coefficient is not unusual relative to that null.
- As a supplementary check, 500 rotations of the held-out gain gave mean **0.001524**, a 95% interval of **−0.049541 to +0.058758**, and **6.8%** of rotations at least the observed gain. This is borderline, not a decisive confirmation.
- **80/127** acoustic forecasts miss by more than a factor of two in latency. The largest errors include fast-cue rows 139→141 (4.684 s actual) and 3230→3231 (8.240 s actual), while slow-cue rows 283→284 started after only 0.052 s.

Keeping all 147 candidate cues, or choosing the earliest rather than latest cue for a duplicate recipient start, gave equal-date gains of +0.069253 and +0.074734 respectively. The direction is therefore not an artifact of one deduplication choice, but the uncertainty remains.

## Post-freeze disputed-wearer sensitivity

The maintainer review identified a second role-1 copy of retained cue `2261→2262` on `sw090b` row 2549; the four gaps differ by at most **0.0235 ms**. The filtered replay uses the conservative cross-tag rule from `closing.py`: same date, role 1, five clicks, valid gaps, and maximum absolute gap difference **< 2 ms**. It flags **41 selected cues** before pairing, but only `2261→2262` reaches the candidate set.

| Step | Original | Filtered |
| --- | ---: | ---: |
| Already active | 395 | 391 |
| No different-role return within 10 s | 203 | 168 |
| Insufficient recipient history | 46 | 45 |
| Candidate cue/recipient pairs | 147 | 146 |
| Duplicate recipient starts removed | 20 | 20 |
| **Scored unique recipient starts** | **127** | **126** |
| Fast/slow | 24/103 | 23/103 |
| Starts within 2 s | 63/127 | 62/126 |

The filtered raw short-start counts are **13/23 fast** versus **49/103 slow**. The original and filtered per-date gains are:

| Held-out date | Original n | Original gain | Filtered n | Filtered gain |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 4 | +0.503685 | 4 | +0.472060 |
| 2014-04-24 | 3 | −0.449059 | 3 | −0.396085 |
| 2014-04-29 | 1 | −0.152052 | 1 | −0.132538 |
| 2015-03-02 | 61 | −0.098228 | 61 | −0.015943 |
| 2015-03-19 | 11 | +0.123733 | 11 | +0.103502 |
| 2015-03-26 | 33 | +0.185934 | 33 | +0.146612 |
| 2015-03-31 | 14 | +0.209420 | 13 | +0.099163 |

For the filtered replay, the equal-date held-out gain is **+0.039539 log²**, the pooled fast coefficient is **−0.601574**, **43/128** date-sign arrangements are as favorable, deleting the largest date leaves **+0.066161**, and **77/126** acoustic forecasts miss by more than a factor of two. The within-recording/recipient-role rotation gives **p = 0.4418** (null mean −0.578546; 2,000 rotations, seed 0). Thus the assignment correction changes the estimate but does not make it a reliable forecast.

## Verdict and next test

**Do not promote this to a discovery.** The original and filtered results are compatible with a short-latency association, but the samples cannot establish that the opening adds reliable predictive information beyond recipient history, activity and shared recording context. The next decisive test needs new synchronized, independently identified caller and recipient records with continuous coverage, a frozen real-time forecast and an untouched encounter set.

Related PRs #4, #40, #45 and #79 ask broader or different questions. This PR uses a different acoustic cue and a different one-tag S01 sample; it does not replace their results.

## Reproduce

From the repository root, with Python 3.11 or newer and the S01 file outside the checkout:

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/recipient_latency.py "$D/S01/sperm-whale-dialogues.csv" --rows
python3 -I experiments/recipient_latency.py "$D/S01/sperm-whale-dialogues.csv" --rows --exclude-disputed
python3 -I experiments/recipient_latency.py --self-check
```

The script checks the source hash and needs no third-party package. The default preserves the original key lines `scored unique recipient starts: 127`, `Fast/slow among scored pairs: 24/103`, `Starts within 2 s: 63/127`, `Equal-date held-out gain: 0.046205`, and `Pooled acoustic fast coefficient: -0.669878`. The filtered command reports `Disputed wearer cues excluded before pairing: 41; candidate pairs removed: 1`, `scored unique recipient starts: 126`, `Fast/slow among scored pairs: 23/103`, `Starts within 2 s: 62/126`, `Equal-date held-out gain: 0.039539`, and `Pooled acoustic fast coefficient: -0.601574`. A separate direct source-row scan and NumPy 2.4.4 least-squares calculation reproduced both sets of counts, gains, coefficients, sign-flip counts, misses and rotation p-values. The original replay rows and metrics remained byte-identical to the pre-change replay, and both replay outputs were byte-identical under Python 3.15 and 3.12. No source dataset, notebook or sensor file is included in this PR.
