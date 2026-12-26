# T-3332 · Predicting arrival time on the hidden tag

[Results](../../theories/current/hidden-arrival.md) · [#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332)
· [First commit](https://github.com/weals-theater/whales2human/blob/8727090f0418acd8fd9493c3d92cbf685f034ad4/experiments/hidden-arrival/plan.md)
· 26 December 2026 · @weals-theater with OpenAI Codex

## Inputs

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale
  Project field recordings. Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant, [Exploring statistical relations between coda sequences
  of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026). [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The source code license descriptions differ and separate dataset terms
  are unclear. Keep the external inputs outside the repository.
* [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) ·
  @lemonleks' [pair catalogue](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Save the whole file as pairs.csv
  with LF endings. No source tables distributed.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
```

Each row number counts the header as one. Keep every view on its own
date, including the three pairs of tags on 19 March. All dates have
already been studied. [Protocol and previous work](plan.md). Scores
are conditional on externally given pairs and block boundaries.
The data alone cannot validate direct arrivals or stable identities.

## Replay

Use Python 3.12.16 and NumPy 2.3.5. Set D to the parent directory
containing the two pinned files above. From the repository root run
in Bash. No diff expected.

```bash
set -eo pipefail
E=experiments/hidden-arrival
for mode in observed simulate
do
    python3 -IB "$E/score.py" "$D" "$mode" | diff -u "$E/$mode.txt" -
done
python3 -IB "$E/check.py" "$D" | diff -u "$E/check.txt" -
```

* [history.py](history.py) reconstructs the histories, with exact
  rational times. It checks that perturbing nonhistorical B lags
  never changes the chosen history or predictions and that adding
  a common affine function of A time leaves all errors unchanged
  on the primary design. The stored links and blocks stay fixed.
* [score.py](score.py) aggregates within each date. [Observed](observed.txt)
  lists counts, seven rules and a rotation. The exclusion columns
  through history are sequential. The late_B column audits the
  chosen history after scoring and excludes rows only in complete.
  All includes singleton blocks. Used counts the primary rows.
  In focus lines, four A locators run newest to oldest, followed
  by the recency choices of spacing and gap, then three errors.
* [Synthetic counts](simulate.txt) give separate gates and their
  intersection. The three columns before all are mean comparisons,
  all deletion comparisons and both majorities. The support gate
  is fixed. The spacing error in each simulation uses that draw's
  new choice. Shift controls average over all **other** rotations
  of that draw's index sequence by counting how many times each
  rank was picked and subtracting the current contribution.
* [check.py](check.py) independently reconstructs the histories,
  by sorting and scanning source records, and sums exact rational
  losses for each possible rotation and injection before combining
  the block totals. [Independent output](check.txt) includes all
  focus comparisons. A different subagent wrote this implementation
  from the plan. The lead wrote the primary code and interpretation.
  Three subagents contributed to prior work, design and independent
  checks. Recalculation does not add new dates.
