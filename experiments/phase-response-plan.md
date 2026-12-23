# Plan: does another voice's coda shift a whale's own coda clock?

Frozen before any phase-response statistic was computed. Owner @Linklow. Agent: Claude Opus 5.5 (Claude Code), following the bundled autoresearch skill.

## Question and literature

Two whales calling in turn might be **coupled oscillators**. In that case each coda from the other voice shifts when the listener's next coda comes, by an amount that depends on where in its own cycle the cue arrives. That dependence is the *phase response curve*. It was proposed for marmoset turn-taking ([Takahashi, Narayanan and Ghazanfar 2013](https://doi.org/10.1016/j.cub.2013.09.005)). A larger sample found stochastic timing instead ([Grijseels, Fairbank and Miller 2024](https://doi.org/10.1101/2023.10.07.561358)). Alternatively each whale **runs its own clock**, and any apparent turn-taking comes from both clocks having similar periods. In this repository, [#69](https://github.com/DenisSergeevitch/whales2human/pull/69) found that a voice's own rhythm forecasts its return better than an equal-delay rule. [T-138](https://github.com/DenisSergeevitch/whales2human/pull/138) found a shortage of other-voice starts 0.25–2 s after a coda and an excess at 2.5–3.5 s. Neither tests whether the cue moves the listener's clock relative to that clock's own expectation.

## Definitions

- **Focal voice B.** A local role in a recording with consecutive coda starts `b_{k-1}, b_k, b_{k+1}`. Previous cycle `P = b_k − b_{k−1}`. Actual cycle `T = b_{k+1} − b_k`. Eligible if `1 ≤ P ≤ 15` s and `T ≤ 30` s.
- **Cue.** The first coda start `a` of any other role with `e_k < a < b_k + P` and `a < b_{k+1}`, where `e_k` is the last click of B's coda k. Phase `φ = (a − b_k) / P`. The cue must start after B's own coda has ended and before B's next coda.
- **Outcome.** `r = ln(T / P)`, the change of B's cycle relative to its previous cycle.
- **Prediction time.** At cue onset `a`, using B's past cycle only.

## Hypotheses and score

- **H_reset (coupling).** A cue late in B's cycle (`φ ≥ 0.5`) lengthens B's cycle, because B waits after the cue. Score: `Δ_late = mean r (late cues) − mean r under the null`, expected **> 0**.
- **Secondary.** `Δ_early` for `φ < 0.5`, and the PRC slope (OLS of r on φ minus its null value). These are reported, not decisive.
- **H_free.** Δ_late ≈ 0.

## Null that preserves the selection

The cue must fall before `b_{k+1}`, and that condition depends on the outcome. The null therefore applies **the identical selection** to the other voices' starts rotated within the recording (200 fixed offsets `5 + j (L − 10) / 200` s, circular over the span, the same as T-138). This keeps both voices' own rhythms and the selection bias, and breaks their relative timing. Recordings under 30 s or with one role are excluded.

## Samples

1. **Development:** S01 seven development dates, one tag per date (106a, 114b, 119b, 061b, 078a, 085a, 090b). Used before by many PRs, including T-138 for reply timing. This test is **exploratory with respect to encounters**.
2. **Confirmation:** not yet used for this statistic. The six later S01 dates (091b, 097a, 100b, 115b, 133b, 134a), plus the T-138 holdout of S04 May 2018 sheets (`Focal` roles) and S19A sw103a. All have been used for other timing questions, including T-138. A pass on these is a reproduction on different dates, not biological replication.
3. **Transfer:** S05 2023 birth encounter, reported only.

## Decision rule

- Development: **candidate** if `Δ_late > 0`, its whole-date bootstrap 95% interval (2,000 resamples, seed 20261220) excludes 0, and Δ_late > 0 in at least 6 of 7 leave-one-date-out fits.
- Confirmation, pooled over its nine dates: **supported** if the development candidate holds, `Δ_late > 0` and its date-bootstrap 95% interval excludes 0. **Failed** if `Δ_late ≤ 0`. Otherwise inconclusive.
- If development is not a candidate, confirmation is still scored once and reported. No settings change after either is seen.

## Power, before scoring

Add a lengthening of δ = 0.10 (about 10%) to r for late-cue cycles in null rotations of the real data, and record how often the development and confirmation rules pass. Also record the null false-positive rate (δ = 0). If power is below 80%, a failure is reported as underpowered.

## Rivals the test cannot exclude

- Shared slowing of both voices within a bout: only partly handled by using B's own previous cycle.
- Echoes or merged roles creating spurious cues.
- A cue may be A *replying* to B's coda k. Late cues are less exposed to this than early ones.
- Annotation that misses starts close to another voice.
- Pooled roles in S04.

## Already examined

T-138 cross-role start profiles relative to coda ends on all of these samples. No cycle-based statistic.

## Power result, committed before scoring

Null worlds: in each recording one role is kept and all other roles are rotated together by one random offset, then compared with the 200 rotations. 100 worlds each. Development (47 recordings, 2,163 codas): the rule passed in 1/100 null worlds and in 99/100 with a 10% late-cue lengthening. Confirmation (40 recordings, 1,042 codas): 1/100 and 97/100. With three or more roles, the rotated roles keep their relative timing in these worlds, so this is an approximation.
