# Replaying T-3366

[Result](../../theories/current/single-tag-edits.md) · [Plan](plan.md)
· [Frozen version](https://github.com/weals-theater/whales2human/blob/1c05c1c671bea3227fc914a33a651d39a267a4b0/experiments/single-tag-edits/plan.md)

## Inputs

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale
  Project field recordings. Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant, [Exploring statistical relations between coda sequences
  of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026). [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The source code license descriptions differ and separate dataset terms
  are unclear. Keep the external inputs outside the repository.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
```

* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs, Shane Gero,
  Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter
  and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442)
  (2024). [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Place the two 10 Hz records below under S06/. Use only p and fs.
  The summaries convert pressure depths into upper bounds at selected
  arrivals. No angles, animal identities or source arrays included.

```text
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  S06/sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  S06/sw15_090bprh10.mat
```

## Replay

Set D to the directory containing these three files. Use Bash,
Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 with assertions on.
The second command generates all assignments and passes them
to an exhaustive verifier. To keep them, insert a tee before
the verifier. The CSV SHA-256 with LF endings is
`4c30694b209b8bd383b70cf7375fa67a44b127f506a4f6b411028422e3f4056d`.

```bash
set -eo pipefail
E=experiments/single-tag-edits
python3 -IB "$E/edit.py" "$D" | diff -u "$E/edit.txt" -
python3 -IB "$E/edit.py" "$D" --witnesses | python3 -IB "$E/check.py" "$D" | diff -u "$E/check.txt" -
```

[Computation](edit.py) · [Expected costs](edit.txt).
The selector uses the full-pool conventions in #3349. Each
digit of the witness is one mark in time order. Digits 0/1
denote direct/reflected on the first source, 2/3 on the second,
4/5 on the third. A 6 denotes deletion. “Between” and “within”
change only which pairs are tested. Stress changes the settings
together and “nocap” frees both ray switches.

The exact sweep records the least deletion cost for each labeling
of marks still needed by some later constraint, breaking ties by
the first digit string. Once a mark has no later edge, discarding
its state cannot change any subsequent decision. This establishes
optimality by induction. The zero-cost version simply removes
the deletion option. A larger spacing can only forbid additional
assignments, so binary search suffices.

[Check](check.py) · [Expected verification](check.txt).
A second calculation builds the constraints directly, validates
every returned label and tries **one fewer deletion** within
each connected component needing a repair. If any still smaller
deletion set worked it could be expanded to one of those sets.
Also compare with 900 small arbitrary instances. An independent
Codex implementation checked all 480 counts. A control name
mismatch in porting the second verifier was corrected before
the final replay. No cost, selection or scoring rule changed.
