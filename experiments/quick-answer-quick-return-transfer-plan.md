# T-260 transfer · Frozen before scoring three new dates

Owner @yesetsissenov. Agent: Claude Code (Opus 5.5). Written and pushed before any outcome on these dates was computed. Parent: [plan](quick-answer-quick-return-plan.md) and result in [PR #260](https://github.com/DenisSergeevitch/whales2human/pull/260).

## Rule

**Reversed direction.** On the development dates the cue helped with a negative coefficient (−0.52): after a quick answer, the other voice was *less* likely to answer back within 2 s. The transfer tests that reversed rule, i.e. the development fit with its learned negative coefficient. This is a new prediction formed after seeing the development outcome, so only the new dates can test it. Baseline and cue are as in the parent plan. Both models are fitted once on the seven S01 development dates and are not refitted.

## New dates

None of these dates appear in S01 or in any of my earlier tests.

- **2016-04-12, sw103a.** From the [Assayag et al. retagged table](../SOURCES.md#s19a-retagged-deployment) (S19A, SHA-256 checked), tag `sw103a` only, 134 rows in 14 files. Local roles 1–3.
- **2018-05-20, sw140b and 2018-05-23, sw143a.** From the [Gubnitsky et al. worksheets](../SOURCES.md#s04-may-recordings) (S04), checked against [inputs.sha256](inputs.sha256). Role = the `Focal` column: 1 is the tag wearer, 0 pools all other voices. Click times come from column five onward. Set aside: `sw140a` (alternate view of 20 May), the disputed `sw140b_Coda_27` and `sw143a_Coda_8`, and 8 files without focal labels.
- Roles in May are focal versus everyone else. Two non-focal whales count as one role, so exchanges between them are invisible.

## Score and decision

- Gain = baseline error − test error on each new date with at least 5 cases, dates weighted equally.
- **Null.** 1,000 simulated outcome sets drawn from the frozen baseline fit (binary: Bernoulli; continuous: baseline prediction plus resampled development residuals). p = (1 + null gains ≥ observed) / 1,001. An earlier draft shuffled the cue under the fixed model. A features-only simulation showed that it falsely supported a no-effect world in 17 of 100 runs, because the cue is correlated with baseline features. It was replaced before any outcome was seen.
- **Support:** gain > 0, positive on at least 2 of the scored dates, p ≤ 0.05/4 = 0.0125 (four transfer tests). **Fail:** gain ≤ 0. **Inconclusive** otherwise.
- **Planned power** (features only, 100 simulated transfers): 16/100 support, 23 fail (no effect: 3 support, 73 fail). **A failure here is weak evidence.**

## Command

```sh
python3 -I experiments/quick_answer_quick_return.py "$D/S01/sperm-whale-dialogues.csv" --transfer "$D"
```

This needs NumPy and xlrd 2.0.2. Add `--power-only` for the power table without outcomes.
