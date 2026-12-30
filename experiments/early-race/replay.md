# Checking early C wins under the S19A repairs

Performed by: @weals-theater (with OpenAI Codex)

[Scope and disclosure](plan.md) · [Pinned inputs](pins.sha256) · [Results](result.txt)

## Replay

Keep original bytes outside Git. Use Python 3.12 with NumPy and SciPy
(tested with 2.3.5 and 1.16.2). No network calls in the program.

* [S19A CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  by Assayag, Gero, Paradise and Diamant. Save as `retagged.csv`.
* [S01 CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI.
  Both reuse Dominica Sperm Whale Project observations.
  See [S19A](../../SOURCES.md#s19a-retagged-deployment) and
  [S01](../../SOURCES.md#s01-dominica-dialogues) for provenance and rights.
  Only aggregates are distributed.
* Save [mend.py](https://raw.githubusercontent.com/sergey-nechaev/whales2human/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows/mend.py)
  and [rows.csv](https://raw.githubusercontent.com/sergey-nechaev/whales2human/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows/rows.csv)
  by @sergey-nechaev from [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
  side by side. Use an LF checkout of the existing
  [T-3462](../race-ranks/README.md) and [T-1806](../after-overlap/score.py)
  programs. If they change, pass `--experiments` with a directory containing
  those two subdirectories from [the snapshot](https://github.com/sergey-nechaev/whales2human/tree/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments).

```sh
python3 -IB experiments/early-race/reproduce.py /data/retagged.csv \
    /data/sperm-whale-dialogues.csv --mender /data/s19a-rows
```

[reproduce.py](reproduce.py) checks the pinned source files and generates
seven tables in a temporary directory. It supplies each verified digest
to the first reader via a temporary input manifest and to a disposable
copy of the second by replacing its one hard-coded input digest.

* `original` is unchanged. `clicks` uses only the click repair.
  `both` also separates all 24 joined rows, placing 27 new starts at
  accumulated click intervals. `s01-time` uses the mender's S01 onset
  lookup for those extra starts. `adjacent` and `s01adj` repeat the two
  splits with `--by-time`, inserting extra rows directly after the source row.
* `without` follows [replay.py](https://github.com/sergey-nechaev/whales2human/blob/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows/replay.py#L99-L101).
  Discard all 77 original lines whose text changes. There are 53 repeated-click
  rows and 24 merged rows with one overlap, plus line 3608 with a trailing
  interval beyond the listed duration. This deletion changes histories too.

Each table gets new clocks, trained leaving the target date out as in the
[original plan](../race-ranks/plan.md). Reader A uses the corrected
parent and analytic cell integrals. Reader B uses [integer click times
and numerical integration](../race-ranks/check.py). The program checks
anchor identities, outcomes, early flags and 64-bin matrices. It refits the
unrestricted 64-bin pairing on A and checks its two errors on B. The first
two result columns after the version give C wins per resolved arm. The next
gives early C wins after joining. `gap_pp` is the larger absolute arm error
in percentage points. The numerical LP and `old_bound` are diagnostics.

## What the integers certify

As in the [plan](plan.md), write F and G for raw W and C return CDFs,
w and c for their values at 15 s. The [older bound](../race-ranks/README.md#keeping-the-clock)
uses only these marginals. The [rank fit](../race-ranks/plan.md#one-dependence-law-for-all-races)
also fixes who starts and the conditional delay law in each starting set.
That guarantees a C-only contribution even before pairing ranks.
At each rate edge through three seconds the remaining contribution includes
the event that C has already started and W has yet to start. These two events
refer to disjoint starting sets. Taking the strongest edge within each window
does not double count it.

[enclose.py](enclose.py) takes each reader's binary64 partition and rates
as exact inputs. It checks that they are nonnegative integer multiples of
2⁻¹⁹², then integrates hazards by integer arithmetic. To enclose exp(−h)
it halves h until at most 1/8. Alternating Taylor sums through terms
13 and 12 bound the exponential below and above. Every term and each
subsequent squaring round outwards on an integer grid of 10⁻¹⁵.
For lower and upper CDF endpoints denoted by subscripts − and +,
the certified numerator is

    (1−w₊) G₋(3) + max over edges u through 3 of [ w₋ G₋(u) − c₊ F₊(u) ].

The edge at zero keeps the maximum nonnegative. Divide by
w₊ + c₊ − w₊c₊, an upper bound on the return probability, and round
down to 10⁻¹⁰ per window before summing. Divide each reported integer by
10¹⁰ to read a lower bound on the expected count. The reported exclusion
requires **both** readers to clear the observed count. It concerns exact
agreement in expectation under the fitted family. It does not forbid
observing 41 wins by chance or establish that a lower bound is attainable.
The same retrospective marks, censoring assumptions and reused dates
underlie both readers.
