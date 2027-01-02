# Hide one mark, keep its label

T-4506 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Two reviewers can recover the true switching sign without reviewing any
interval together.** Randomly suppress a recorded mark before some
reviews. The reviewer should be blind to assignment. Keep the suppressed
label linked to the answer for the analyst. If reviewers detect planted
starts more or less easily than natural misses the model can fit
perfectly with the **wrong sign**.

[Plan](plan.md) · [Proof](proof.md) · [Independent check](independent.md)
· [The hidden label](middle.md) · [Question](../../theories/current/planted-gaps.md)

## Four groups

Start at a stationary retained event. Assign reviewer A or B and one
of these two intervals independently of the primary process. Never
reuse the same interior. Show the recording without its interior
annotations. The reviewer reports whether anything was found inside.

| For each reviewer | End at | Keep with the answer |
|---|---|---|
| Ordinary | Next primary mark | Both endpoints |
| Plant | Second next primary mark | Both endpoints and the middle label |

Preserve all assignments including negatives. Save primary pairs and
triples. Use the full denominator for each group. A positive answer
need not mean the reviewer found the specific plant. Other misses can
coexist. As in [#4474](https://github.com/DenisSergeevitch/whales2human/pull/4474),
allow two roles and two marks, transition-specific primary misses,
label errors and search sensitivities, and one independent false
alarm opportunity per reviewed interval.

**Transport assumption.** Within each true transition require the
same sensitivity for deliberately hidden and naturally missed starts.
Quiet, distant or masked calls may be missed preferentially. Reviewers
might infer assignment from duration. Test transport with independent
timing and source evidence. Duration effects, extra primary rows,
reordering and a third role are outside this model. See the
[assumptions](proof.md) on independence and stationarity.

## Results

1. The planted label comparisons locate both true directions using
   polynomial minors. Two lines then fix the false alarm probabilities.
   [fit.py](fit.py) recovered the parameters up to role exchange on 12
   primary and 12 double settings from #4474 and 18 settings around
   zero excess in [#4496](https://github.com/DenisSergeevitch/whales2human/pull/4496).
   These include reviewer permutations. Identical or constant
   sensitivities failed the sufficient test. Abstain in those cases.
2. **One reviewer** can fail even with arbitrarily many known plants.
   All answer laws agree at det P = ±81/28000. The expected excess
   over shuffling has opposite signs at every true block size ≥ 3.
   This connects the gaps in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
   to the changes in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
   Thinning after ordinary review also preserves ambiguity.
3. **Dropping the label link** can lose the sign even with transport.
   [Two further examples](middle.md) at determinants 1/50 and
   −35603/2680565 agree with the count of plants and ordinary
   triples retained but the middle label unlinked from the answer.
   With the label linked, both are recovered.
4. **A false sign despite full data.** In the first pair, the
   difference in B's probability of planted silence is −0.018522
   under transport. Allow B's planted sensitivity to differ on just
   two transitions. All four groups agree again. A fit assuming
   transport returns the positive determinant where the negative
   one generated the data.

The equations use exact population tables. Near singularity requires
separate uncertainty analysis. No recordings, finite-sample guarantee,
listener claim or discovery change.

## Reproduce

Python 3.12 with NumPy. Run from here with assertions enabled.

```sh
python -B fit.py
python -B test.py
python -B independent.py
python -B middle.py
```

[Expected output](results.txt). The first two programs check the fit,
first-step equations, hidden labels through length three and true paths
at lengths 3–6. A second Codex agent used a [separate derivation](independent.md)
and a [lost-label test](middle.md). Compare [independent.txt](independent.txt)
and [middle.txt](middle.txt). All inputs are synthetic and in the code.
