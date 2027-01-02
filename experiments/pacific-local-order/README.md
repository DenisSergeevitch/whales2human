# Pacific type repetition: local mixture and directional prediction

T-4503 · [#4503](https://github.com/DenisSergeevitch/whales2human/pull/4503) · @hey-dmitri with OpenAI Codex · 2026-12-28 · exploratory, all reused recordings. Two predeclared tests ([plan](plan.md), [frozen commit](https://github.com/hey-dmitri/whales2human/commit/5ced325b7d5fadbe493e0614d80c0f98f616aaab)) and one separately labelled post-primary [clock guard](clock-guard.md), [its freeze](https://github.com/hey-dmitri/whales2human/commit/2a0e5ff133549960bf00bea78fd5f636301b0d11). Both primary predictions **not supported at frozen thresholds**. A residual local repetition signal remains, and symmetric affinities predict marked types better than a generic copy model on this estimator; directed order does not beat them. No claim about two whales.

We reuse the newly timed Pacific table from @crimeacs [T-4403](https://github.com/DenisSergeevitch/whales2human/pull/4403). Its session-level excess is independently reproduced. The rival is much faster changing type composition, such as a persistent caller or a change in which animal was audible. The results address two distinct questions: retrospective local mixture, then held-year past-context type forecast with asymmetric transition factors. None has a measured listener. No silence assumption.

## Coverage

16,219 mapped S02 rows of 24,237; 2,738 on dates with doubled S20 gaps excluded (whole days), 2,914 coarse-year rows and 1 year mismatch excluded, 10,566 retained across 75 dates and 247 sessions (1,197 tied stamps, 247 untyped rows). Duplicate thinning removed zero rows here. Five click-count mismatch notes are separately screened in sensitivity; some excluded with dates. Missing types never a category. Distinct consecutive timestamp steps only: 1–10s, no skipping untyped stamps. A includes all typed cross-pairs at tied seconds with one step weight, B requires one row at each stamp. No claim of order within a second. 58 dates with at least 20 A steps (7,401 total), 169 additional eligible steps below floor; 1,187 gap and 272 untyped exclusions. B: 51 dates and 5,409 cases after excluding 1,950 tied-endpoint steps, 228 untyped, 1,187 gaps and 255 cases on 24 below-floor dates. 201 cases with no earlier context, 2,148 repeats and 3,261 nonrepeats. Seven held years in B (1985, 1987, 1989, 1991, 1995, 1999, 2000). Each date counts equally; whole-year bootstrap clusters dates but does not establish independence across years or clans.

## Task A — local-mixture null on the same 7,401 steps

The earlier result used shuffling within a whole session (gaps up to 300s). We calculate the exact expected repeat fraction under independent shuffles within short elapsed-time blocks, preserving the local type counts, marked timestamps, untyped slots and sessions; average three block origins.

| Null pool | Actual | Expected | Excess (pp) | Positive days |
| --- | ---: | ---: | ---: | ---: |
| Entire session | 28.298% | 17.994% | +10.304 | 54/58 |
| 120 s | 28.298% | 22.012% | +6.286 | 50/58 |
| 60 s | 28.298% | 24.005% | +4.293 | 46/58 |
| **30 s (primary)** | **28.298%** | **26.126%** | **+2.172** | **40/58** |
| 15 s | 28.298% | 27.613% | +0.685 | 33/58 |

30s local conditioning attenuates the session-null excess by 78.9%. Primary whole-year block resample interval +1.267 to +2.997 pp; 15s −0.184 to +1.416 pp. Each 30s delete-year result is +1.976 to +2.532 pp, omit largest date +2.161 pp. The 30s result fails the planned 3-point and 75% positive-date gates, not a null of no repetition. Largest date contributes 1,505 steps and counts as one date. Strict singleton analysis (5,409 steps, 51 dates) +2.326 pp local30 excess; singleton-only null pool +1.869 pp. No-thinning identical; omit click-count mismatch +2.176 pp. All fail primary thresholds. The comparator conditions on future as well as prior local composition; real copying changes that composition too. Attenuation is not a causal estimate of what mixture "explains". It demonstrates sensitivity to a more demanding structured null.

## Task B — can directional off-diagonal factors improve a type forecast?

Predict next annotated single type conditioned on an eligible next mark. All years held out as whole groups. Past 60s composition + training prior (P), generic copy multiplier (R), symmetric affinity factors (J), directed factors (F) and transposed directed factors (V). Training, smoothing and thresholds frozen. No future target time, clan label or type composition input. Negative log probability in nats, lower is better.

| Model | Held-year mean loss |
| --- | ---: |
| P: past type frequencies | 3.150167 |
| R: P + repeat multiplier | 3.049663 |
| J: R + symmetric off-diagonal affinities | **2.985962** |
| F: R + directed off-diagonal affinities | 2.995335 |
| V: R + transposed directed affinities | 3.017635 |

J improves R by .06370 nats; F improves R by .05433 and V by .02230, but loses to J by .009373 nats (0.314% of J loss), failing the required improvement of .01. J−F year-block resample interval [−.015564, −.003069]; 16/51 days, 1/7 years favor F. All delete-year means negative, −.010693 to −.005804; omit largest date −.009107. The conditional nonrepeat comparison agrees (J=3.281168, F=3.296319, V=3.321438, P/R=3.364466); this subset is defined by a known outcome and does not score a deployable forecast. Anonymous predictive structure relative to local composition/copy in this estimator, but direction-specific enrichment has no demonstrated incremental value over symmetric affinities. J pools more observations than F, so weaker direction recovery may be an estimation/heterogeneity issue rather than absent directional structure.

| Held year | J−F (nats) |
| --- | ---: |
| 1985 | −0.022350 |
| 1987 | −0.009124 |
| 1989 | −0.000366 |
| 1991 | +0.001210 |
| 1995 | −0.006891 |
| 1999 | −0.001077 |
| 2000 | −0.008860 |

Most negative date 1985-03-09 (41 cases, −.07780). Most positive 1987-01-07 (29, +.04725). All planned B sensitivities negative J−F: prior window 30s −.015420; 120s −.007076; no thinning −.009373; omit mismatch −.009480; nonoverlap 2,936 cases on 40 days −.013335. No posthoc tuning.

### Post-primary timing-order guard

A full coda category is not known at its start. The timestamp start convention itself is inferred by T4403. Conditional on it and a common one-second start clock, discard when reported gap is not strictly greater than source duration + 1s; remove prior marks not known to have ended by current start. Separate pre-scored-after-primary diagnostic, not part of frozen primary or confirmation. 1,514 previously eligible steps before day floor have uncertain cue-end/target-start order; 1,002 history marks removed across retained decisions before floor. 3,874 forecasts across 46 dates/7 years after floor, 2,205 nonrepeats. J=2.973050, F=2.987230 (J−F −.014180, interval [−.023224, −.007273]), V=2.996781, R=3.030712, P=3.162458. **Zero of seven years** favor F. No inferred hearing; signal end order depends on clock assumptions, not verified arrivals.

## Reproduce

Place pinned pacific_coda_data.csv ([OSF v2](https://osf.io/download/9hwmj/?version=2), SHA-256 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf) and times.csv ([T4403 join](https://github.com/crimeacs/whales2human/blob/f5ee284b2e15b8ffff9a164c50fe8c492341a2d9/experiments/pacific-clock/times.csv), SHA-256 8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01) in a private input directory. Both hashes verified. Python 3.9.6, NumPy 2.0.2. No external scripts executed; no raw data or location released here.

```sh
python score.py INPUT_DIR --output replay.json
python check.py INPUT_DIR result.json --output check-replay.json
python guard.py INPUT_DIR --output guard-replay.json
cmp result.json replay.json
cmp check.json check-replay.json
cmp guard.json guard-replay.json
```

[Results](result.json) · [independent check](check.json) · [clock guard results](guard.json). Primary replay byte-identical including after adding guard caller to score.py (no primary change); check and guard individually replayed. Independent timestamp grouping, explicit cross-pair enumeration, Counter-based 30s null, direct prior-history scan and alternative per-case fit verify all 247 sessions, 7,401 steps and 5,409 forecasts. Maximum daily A discrepancy 0; maximum daily B loss discrepancy 1.78e−15 nats; repeat multipliers agree. Mutation of a future target leaves its cutoff features unchanged. Numerical agreement is not source/clock or biological validation.

## Scientific decision

The original T4403 result stays valid for its session-wide null. Stronger local conditioning substantially reduces that excess, while directed forecasting fails in this specific model. Reused observational catalogues, clock uncertainty, source duplication not provably resolved, common caller/unknown caller mixture, selection on annotated next marks and changing social context limit interpretation. **No discovery or progress-bar change.** Next: independently assigned caller and recipient plus verified direct arrival and independently timed response in new encounters. Predefine local mixture and compare symmetric versus directional transitions on equal support, with sufficient repeated off-diagonal types per independent group. Anonymous type repetition or even directed transitions cannot establish an answer between whales.

## Credit

[S02](../../SOURCES.md#s02-pacific-codas): Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues, Pacific field and archive teams, *PNAS* (2022), [DOI](https://doi.org/10.1073/pnas.2201692119); separate dataset terms unclear, link-only. [S20](../../SOURCES.md#s20-final-interval-pretraining): Peter C. Bermant, Michael M. Bronstein, Robert J. Wood, Shane Gero, David F. Gruber, *Scientific Reports* (2019), [DOI](https://doi.org/10.1038/s41598-019-48909-4), Supplementary S7 CC BY 4.0, used via @crimeacs T4403 timestamp join and flags (not a new independent recording). Credit T4403 and independent clock audits #4493/#4494/#4488. All comparisons and mistakes ours, no source-author endorsement.
