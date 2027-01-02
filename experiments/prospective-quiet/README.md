# Keeping the earlier opportunity fixes one bias, not the shared-state bias

**Synthetic result, T-5499 / T-2695.** Suppose we want to know whether a quiet recipient restarts after a particular outside coda. Keeping an earlier no-cue opportunity *only if the same recipient later qualifies at a cue* can make the earlier outcome look unusual. In this experiment we instead enrolled each opportunity at its own start. That removed the false difference when cue assignment was randomized. When the caller and recipient instead shared a hidden activity state, a proxy correct 80% of the time and the entire observable past still produced **680–725 false positive decisions in 2,000 studies** (34.0–36.25%). No response was present. Timing eligibility and controlling shared state are two separate problems.

## What was compared

Two fixed opportunities on the same simulated recipient, at 240 and 480 seconds, 15 seconds of observation each. The first is eligible. A listener marker 105 seconds before the second can make it eligible; its probability depends on whether the first opportunity ended in a restart. No other candidate search. A binary activity state persists from the first to the second opportunity with probability 0.8. In the randomized comparison each slot has a 50% chance of receiving the cue; in the shared-state comparison it is 25% in one state, 75% in the other. The two states also affect restart risk. In the planted alternative, the cue doubles the discrete cumulative hazard, **not** the probability. No outside arrivals compete during follow-up, and data, clocks and identity are perfect by construction.

The live estimand is the mean immediate difference in 15-second restart risk per *currently eligible* slot if its cue alone were switched on versus off, keeping its prior history fixed. It is not the total effect on future eligibility. R compares a different selected population. See the [frozen plan](plan.md) for all constants, conditional laws, timing and decision cutoffs.

| Rule | When the opportunity is kept | Exposure probability used |
|---|---|---|
| R, retrospective pair | Earlier no cue and later cue, both eligible; otherwise discard both | None; compare the two risks within kept pairs |
| P, fixed half | Every eligible opportunity irrevocably at its own start | 1/2 for all; **not necessarily the cue prevalence among eligible slots** |
| X, full observable history | Same live opportunities as P | Exact chance of a cue given available proxy and full observable past; not fitted on the study |
| Z, oracle | Same live opportunities as P | True cue probability given the actual hidden state; unavailable to a field observer |

[Pinned sources and provenance](plan.md#source-pins): T-2695 by @weals-theater and T-5499 by @eugeneasib with Codex supply prior designs, not data. [T-2695](../quiet-listener-restart/past.md) had already given a shared-cause model indistinguishable from a plant. This is a new **within-recipient** design test with separately varied selection and common cause, **not** a new proof of nonidentifiability, a replay of the four-arm diagnostic, or an observation of an animal.

## What changed when selection became prospective?

**Exact population risk differences (percentage points), no planted effect.** The true immediate contrast is zero in every row. Negative serial coupling means a first-slot restart makes later eligibility *less* likely; positive coupling does the opposite.

| Cue assignment | Serial coupling | R | P | X | Z |
|---|---:|---:|---:|---:|---:|
| Random | −0.5 | +20.00 | 0 | 0 | 0 |
| Random | 0 | 0 | 0 | 0 | 0 |
| Random | +0.5 | −25.71 | 0 | 0 | 0 |
| Shared state | −0.5 | +24.84 | +11.60 | +8.36 | 0 |
| Shared state | 0 | +5.88 | +12.50 | +8.39 | 0 |
| Shared state | +0.5 | −20.00 | +13.48 | +8.42 | 0 |

R used 8.98–14.06% of the two scheduled slots under the six nulls (2.70–4.22 observation seconds per candidate encounter). Live enrollment used 71.88–78.13% (21.56–23.44 seconds). With randomized cues all live contrasts equalled the target in all six null/planted worlds. With shared-state cues, inaccurate state measurements let a predictable cue stand in for latent activity. P also uses fixed-half weights rather than conditioning those weights on eligibility. These are not four interchangeable estimates of one paired effect.

**Finite studies.** For each law and each size, 2,000 studies of independent *candidate encounters*. No selection on a fixed number of qualifying pairs. The denominator for decisions includes neutral results and all abstentions. Signed tests use encounter clusters; no click or second counts as an independent trial. At 384 encounters:

| Rule | Worst null directional count /2,000 | Upper 99% bound | Weakest positive detection of plant /2,000 | Lower 99% bound | Frozen gate |
|---|---:|---:|---:|---:|---|
| R | 1,606 | 82.49% | 21 | 0.60% | Fails both |
| P | 1,448 | 74.90% | 1,926 | 95.05% | Fails false-direction gate |
| X | 725 | 39.06% | 1,926 | 95.05% | Fails false-direction gate |
| Z | 66 | 4.49% | 1,803 | 88.30% | Meets both in this finite grid |

Thresholds: the upper 99% Wilson limit must be at most 5% for **each direction** separately under each of six nulls, and lower positive limit at least 80% under each plant; these are marginal intervals, not a simultaneous familywise guarantee. All 384-encounter simulation cells had zero abstentions. When only 96 candidate encounters were available, even the oracle's weakest plant was detected in **757/2,000 (37.85%)**: knowing the true state is not a substitute for enough observations. A dramatic counterexample for R at 384, randomized cue and positive serial dependence: under a genuine plant the test found 21 positive directions but 119 negative ones. Full [population](population.csv) and [study](studies.csv) tables include all 12 laws and both sizes; smaller-size abstentions are retained.

## Verification and limits

From repository root, offline with Python 3.10+ standard library:

```sh
python3 -I -B experiments/prospective-quiet/score.py
python3 -I -B experiments/prospective-quiet/check.py
```

The scorer verifies the three original project document SHA-256 pins, enumerates all 512 binary histories per law exactly, checks probability mass and prospective invariance, and samples the integer history weights. Two full executions produced byte-identical [48 population rows](population.csv) (SHA-256 `263679d17b1c5769f3c3a9e5b04b6f3188ffc6b29e9756a94466484ee90369f0`) and [96 study rows](studies.csv) (`7e0c4c304c38f47683b5872a6cc56d90b74305c9b503ea4801372bb8528d116e`). The separate `check.py` integrates out outcomes analytically using forward state filtering and recomputes 384 table cells, counts, intervals and decisions; it does not rerun the sampled cohorts.

A separate native OpenAI Dot agent, from the frozen plan alone and before opening producer code or tables, wrote [a second implementation](independent/independent.py). It forward-filtered 64 coarser histories and analytically integrated later selection, cue and outcome; its independent finite-cohort simulation used the fixed seeds and NumPy vectorized floating-point decisions instead of integer-scaled cluster sums. The [comparison](independent/compare.py) matched **all 384 population fields, 384 direction/neutral/abstention counts and 384 Wilson endpoints** (decimal fields to the printed precision). This is computational reproduction, not biological replication. No human scorer. Primary and independent replay verified with Python 3.12.16; NumPy 2.3.5 used for this independent simulation.

Optional independent replay from repository root (JSON written in a new scratch directory, no change to the checked-in CSVs):

```sh
exp="$(pwd)/experiments/prospective-quiet"
out="$(mktemp -d)"
(cd "$out" && python3 -I -B "$exp/independent/independent.py" --mc)
python3 -I -B "$exp/independent/compare.py" "$exp" "$out"
```

**Not a field protocol approval.** The proxy's accuracy and persistence, cue assignment, correlation and perfect coverage were stipulated, not measured in whales. The true-state oracle knows the process and two slots are not an encounter-length behavioural record. It does not show that realistic observers can recover the state or that a coda has a causal effect. Even X is given true conditional assignment probabilities, not estimated weights. Do not select or unseal animal outcomes on the basis of this result. The next test needs independently validated pre-cue state, detection/coverage and attribution, varied stopping times and a practical model evaluated on untouched encounters. No external records, dates, callers, animal locations or identifiable data were used. No discovery/translation-progress change.
